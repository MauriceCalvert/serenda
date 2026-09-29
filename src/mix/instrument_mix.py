"""InstrumentMix: how one instrument *articulates* (render_mix spec section 1).

One ``data/humanisation/mix/<instrument>.yaml`` per instrument-in-a-library. The
played length of a note as a fraction of the gap to the next onset in the same
voice (`fill`): ``< 1`` leaves a re-attack gap, ``1`` releases exactly on the next
onset. This is the portable articulation character -- every number the BFO
consort tuned by hand on 2026-06-26 lives here as data (A003), not as a constant
in the writer. Since 2026-09-29 (the Philharmonia cello landing, phase A) a fill at or
below 1 is the label's length at the note's REFERENCE weight -- the mean over its own
grid in the bar -- and each note plays ``min(1, fill x shaping)``, the performance's
shaping lifting the weak beats, breathing at a phrase end and detaching a leap
(``exordium_played_length``); so over a bar the fill keeps the mean the ear tuned.

A fill above 1 CONNECTS into the next note: it holds the note past the next onset
in its own voice, and is released when the voice takes THIS PITCH again, however many
notes later (``exordium_played_length._connection_fill``) -- one key, one string, one finger. A
bowed instrument's ``string_ring`` is such a fill, applied where the bow crosses to
another string (``mix.mix_string_ring``). A fill above ``MAX_FILL`` (2) is
refused (``assert_fill``) on every fill the render reads -- an instrument's per-label
and default fill, and a consort duck's -- so a faulty descriptor fails at load, not
inside a render. (From 2026-09-15 to 2026-09-17 the ceiling was 1, finding #0382:
the render's per-channel temperament bend could not tune two sounding notes. The
temperament is tuned into the patch since #0469, and the operator lifted the cap.)

The loader is defensive against faulty external YAML (CLAUDE.md Coding): a
missing label simply takes ``default_fill``; a bad value throws with a message
that makes the fix obvious, and so does a key the schema does not name (``_MIX_KEYS``).
``rest_threshold`` is such a key since 2026-09-29: whether a written rest follows a
note is a fact of the score, carried by the performance (``NoteArticulation.rest_follows``),
not a fraction of the performed gap (the ported #0487). The validation invariants live on the dataclasses'
``__post_init__`` so EVERY construction path is checked, not only the YAML loader
(L017). `fill` values are parsed as EXACT ``Fraction``s via ``Fraction(str(x))``
so ``0.60`` is 3/5 (not the binary-float approximation) -- the byte-identity the
move out of the writer's ``Fraction(60, 100)`` constants turns on (spec row 5).

The mix is 1:1 with the fx_source that loads its PATCH (reaper.yaml), so it is where the patch's
MIDI DIALECT is declared (2026-09-29, the Philharmonia cello landing's phase B): a required
``target:`` names the ``data/humanisation/targets/`` descriptor the patch speaks (loudness by
velocity or on a CC; articulation by length or keyswitch), and ``keyswitch:`` carries the
patch's own switch keys. Every edge takes a voice's dialect from here -- nobody passes a target
-- and ``publisher.render_dialect`` checks the declaration against the patch at render.

See docs/Tier3_Design/render_mix_model.md section 3 and
docs/Tier4_Specs/render_mix.md section 1.
"""
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

from common.constants import ARTICULATION_LABELS, MAX_FILL, MIDI_DATA_MAX, MIDI_DATA_MIN, _ROOT
from humanisation.target import RenderTarget
from humanisation.target_loader import load_target
from mix.balance_house import assert_duck_depth
from mix.mix_open_strings import build_open_strings
from mix.mix_string_ring import StringRing, build_string_ring

_MIX_DIR: Path = _ROOT / "data" / "humanisation" / "mix"
# Every key an instrument mix may carry; any other is refused at load, naming it.
_MIX_KEYS: frozenset[str] = frozenset({
    "target", "articulation", "default_fill", "keyswitch", "string_ring", "open_strings",
    "accompanying_registration", "duck_depth_db"})


def fraction_field(value: Any, where: str) -> Fraction:
    """Coerce a fill field to an EXACT Fraction. ``Fraction(str(x))``
    reads ``0.60`` as 3/5 and the int ``1`` as 1 and the string ``"3/5"`` as 3/5
    -- the authored decimal, never the binary-float approximation a raw
    ``Fraction(0.60)`` would give (which would break the byte-identity move out of
    the writer's ``Fraction(60, 100)`` constants)."""
    assert isinstance(value, (int, float, str)) and not isinstance(value, bool), (
        f"{where} must be a number or a 'p/q' string, got {value!r}"
    )
    return Fraction(str(value))


def assert_fill(fill: Fraction, where: str) -> None:
    """Refuse a played-length fill outside ``(0, MAX_FILL]``. Shared by every fill the
    render reads (an articulation entry, an instrument's default, a consort duck's
    default), so each construction path refuses with the same fix-obvious message."""
    assert isinstance(fill, Fraction), (
        f"{where} must be a Fraction, got {type(fill).__name__}"
    )
    assert fill > 0, (
        f"{where} {fill} must be > 0; a zero-length note is never intended (a written "
        f"rest is the performance's rest_follows, not fill 0)"
    )
    assert fill <= MAX_FILL, (
        f"{where} {fill} exceeds {MAX_FILL}: a fill that large is an authoring slip, "
        f"not an overlap (1.0 releases exactly on the next onset's tick; a connection "
        f"into the next note sits just above 1, e.g. 1.02)."
    )


def fill_field(value: Any, where: str) -> Fraction:
    """Parse a YAML fill (``fraction_field``) and refuse it outside ``(0, MAX_FILL]``,
    naming the file and key it came from."""
    fill: Fraction = fraction_field(value, where)
    assert_fill(fill, where)
    return fill


@dataclass(frozen=True)
class ArticFill:
    """One articulation label's playing character: the played-length `fill`
    (fraction of the inter-onset gap) and an optional `velocity_boost` added to
    the note_on velocity (the LEAD applies it on a staccato bite; a ducked voice
    never does -- spec section 5.1)."""

    fill: Fraction
    velocity_boost: int = 0

    def __post_init__(self) -> None:
        assert_fill(self.fill, "ArticFill.fill")
        assert isinstance(self.velocity_boost, int) and not isinstance(
            self.velocity_boost, bool
        ), (
            f"ArticFill.velocity_boost must be an int, got "
            f"{type(self.velocity_boost).__name__}"
        )
        assert MIDI_DATA_MIN <= self.velocity_boost <= MIDI_DATA_MAX, (
            f"ArticFill.velocity_boost {self.velocity_boost} is outside "
            f"{MIDI_DATA_MIN}..{MIDI_DATA_MAX}"
        )


@dataclass(frozen=True)
class InstrumentMix:
    """The articulation character of one instrument (spec section 1): the MIDI dialect
    its patch speaks, a fill per label and a default fill for a label the instrument does
    not distinguish."""

    name: str
    # The MIDI dialect this instrument's PATCH speaks: loudness by velocity or on a CC,
    # articulation by note length or keyswitch. Required -- a patch always speaks one, and a
    # render that guessed it rendered a sustained string dead-flat (#0486, ported).
    target: RenderTarget
    by_label: dict[str, ArticFill] = field(default_factory=dict)
    default_fill: Fraction = Fraction(2, 5)
    # The instrument's OWN keyswitch layout: abstract label -> MIDI switch note,
    # matching the switch keys of the sample patch its fx_source loads. Present exactly
    # when `target` selects articulation by keyswitch, and then naming EVERY label (a
    # label with no key would play whichever switch latched last); empty for a patch
    # with no switch range (a VCSL keyboard, harp or recorder), which articulates by
    # note length (`fill`) only. The map is the PATCH's, not the target's, because the
    # patches place their switch keys to clear each instrument's range (the VPO `-KS`
    # patches: violin/viola/winds at c2/e2 = 36/40, violone at 72/76, bassoon/horn and
    # the viol stand-ins at c6/e6 = 84/88; the generated Philharmonia cello at 24/25,
    # below its compass).
    keyswitch: dict[str, int] = field(default_factory=dict)
    # The mix stem of this instrument's LIGHTER registration, played when it accompanies solo
    # instruments (the harpsichord's lute stop; the balance rule, mix.consort_accompaniment), or
    # None: the instrument keeps this mix everywhere.
    accompanying_registration: str | None = None
    # How far below the leading voice THIS INSTRUMENT sits when it follows, in dB -- the
    # per-instrument duck depth (operator ruling 2026-09-18, "adjustable for each instrument
    # and voice"). None authors none: the house depth applies unless the consort or the voice
    # authors one (mix.balance_house.duck_depth_for). An instrument that speaks through the
    # texture rather than over it wants a shallower depth than one that masks its partners.
    duck_depth_db: float | None = None
    # The ring of the string the bow LEAVES: how long a note the line crosses away from goes
    # on sounding under the next one, with the string set that says which pairs cross
    # (`mix.mix_string_ring`), and the instrument's `open_strings` block -- the ring either way
    # off a string nothing damps, and the sympathetic resonance -- behind its switch
    # (`mix.mix_open_strings`). None on every plucked, struck and blown instrument -- nothing
    # rings behind them -- and every note then plays its own label's fill.
    string_ring: StringRing | None = None

    def __post_init__(self) -> None:
        n: str = self.name
        if self.duck_depth_db is not None:
            assert_duck_depth(self.duck_depth_db, f"instrument mix {n!r}: duck_depth_db")
        assert self.accompanying_registration is None or (
            isinstance(self.accompanying_registration, str)
            and self.accompanying_registration not in ("", n)), (
            f"instrument mix {n!r}: accompanying_registration must name ANOTHER mix stem (its "
            f"lighter registration) or be absent, got {self.accompanying_registration!r}"
        )
        unknown: set[str] = set(self.by_label) - ARTICULATION_LABELS
        assert not unknown, (
            f"instrument mix {n!r}: unknown articulation label(s) "
            f"{sorted(unknown)}; the legal set is {sorted(ARTICULATION_LABELS)} "
            f"(A003 drift guard)"
        )
        ks_unknown: set[str] = set(self.keyswitch) - ARTICULATION_LABELS
        assert not ks_unknown, (
            f"instrument mix {n!r}: keyswitch has unknown label(s) "
            f"{sorted(ks_unknown)}; the legal set is {sorted(ARTICULATION_LABELS)}"
        )
        for label, note in self.keyswitch.items():
            assert isinstance(note, int) and not isinstance(note, bool) and (
                MIDI_DATA_MIN <= note <= MIDI_DATA_MAX), (
                f"instrument mix {n!r}: keyswitch {label!r} -> note {note} must be "
                f"an int in {MIDI_DATA_MIN}..{MIDI_DATA_MAX} (a MIDI switch key)"
            )
        assert isinstance(self.target, RenderTarget), (
            f"instrument mix {n!r}: target must be a RenderTarget, got {type(self.target).__name__}")
        assert bool(self.keyswitch) == (self.target.artic_mode == "keyswitch"), (
            f"instrument mix {n!r}: its target {self.target.name!r} selects articulation by "
            f"{self.target.artic_mode}, but the mix {'carries' if self.keyswitch else 'carries no'} "
            f"`keyswitch:` map. A keyswitch patch needs its switch keys, and a patch with no switch "
            f"range must arm none: fix data/humanisation/mix/{n}.yaml `target:` or `keyswitch:`")
        assert not self.keyswitch or set(self.keyswitch) == ARTICULATION_LABELS, (
            f"instrument mix {n!r}: keyswitch names {sorted(self.keyswitch)} but must name every "
            f"label {sorted(ARTICULATION_LABELS)} -- a note of a missing label would play whichever "
            f"switch latched last; add the missing labels to data/humanisation/mix/{n}.yaml")
        assert_fill(self.default_fill, f"instrument mix {n!r}: default_fill")

    def fill_for(self, label: str) -> Fraction:
        """The authored played-length fill for a note's label: its ``by_label`` entry, else
        ``default_fill`` (the instrument simply does not distinguish that label).
        A missing entry is not an error (spec section 1.1); a label outside the legal set is."""
        assert label in ARTICULATION_LABELS, (
            f"instrument mix {self.name!r}: label {label!r} is not one of {sorted(ARTICULATION_LABELS)}")
        entry: ArticFill | None = self.by_label.get(label)
        return entry.fill if entry is not None else self.default_fill

    def boost_for(self, label: str) -> int:
        """The velocity boost for a note's label (0 when the label is unmapped or
        carries no boost). Applied to a LEAD note only (spec section 5.1)."""
        assert label in ARTICULATION_LABELS, (
            f"instrument mix {self.name!r}: label {label!r} is not one of {sorted(ARTICULATION_LABELS)}")
        entry: ArticFill | None = self.by_label.get(label)
        return entry.velocity_boost if entry is not None else 0


def parse_artic_fills(raw: Any, where: str) -> dict[str, ArticFill]:
    """Parse a label -> ``{fill, velocity_boost}`` table into ``ArticFill``s,
    validating every label against ``ARTICULATION_LABELS`` (A003 drift guard).
    Shared by the instrument mix's ``articulation`` block and the consort duck's
    ``articulation`` override (one shape for an articulation table, A007)."""
    assert isinstance(raw, dict), (
        f"{where} must be a mapping of label -> {{fill, velocity_boost}}, got "
        f"{type(raw).__name__}"
    )
    by_label: dict[str, ArticFill] = {}
    for label, spec in raw.items():
        key: str = str(label)
        assert key in ARTICULATION_LABELS, (
            f"{where}: unknown articulation label {key!r}; the legal set is "
            f"{sorted(ARTICULATION_LABELS)} (A003 drift guard)"
        )
        assert isinstance(spec, dict) and "fill" in spec, (
            f"{where}: label {key!r} must be a mapping with a 'fill' key, got "
            f"{spec!r}"
        )
        boost_raw: Any = spec.get("velocity_boost", 0)
        assert isinstance(boost_raw, int) and not isinstance(boost_raw, bool), (
            f"{where}: label {key!r} velocity_boost must be an int, got "
            f"{boost_raw!r}"
        )
        by_label[key] = ArticFill(
            fill=fill_field(spec["fill"], f"{where} label {key!r} fill"),
            velocity_boost=boost_raw,
        )
    return by_label


def build_instrument_mix(data: dict, name: str) -> InstrumentMix:
    """Parse the descriptor form (design section 3) into a validated
    ``InstrumentMix``. Defaults are applied here; the invariants are enforced by
    the dataclasses' ``__post_init__``."""
    assert isinstance(data, dict), (
        f"instrument mix {name!r}: the top level must be a mapping, got "
        f"{type(data).__name__}"
    )
    unknown: set[str] = {str(key) for key in data} - _MIX_KEYS
    assert not unknown, (
        f"instrument mix {name!r}: unknown key(s) {sorted(unknown)}; an instrument mix carries "
        f"{sorted(_MIX_KEYS)}. `rest_threshold` was RETIRED 2026-09-29: whether a written rest follows a "
        f"note is the score's fact, carried by the performance (NoteArticulation.rest_follows) -- delete "
        f"the key from data/humanisation/mix/{name}.yaml")
    by_label: dict[str, ArticFill] = parse_artic_fills(
        data.get("articulation", {}), f"instrument mix {name!r} articulation")
    default_raw: Any = data.get("default_fill", "2/5")
    ks_raw: Any = data.get("keyswitch", {})
    assert isinstance(ks_raw, dict), (
        f"instrument mix {name!r}: keyswitch must be a mapping of label -> MIDI "
        f"switch note, got {type(ks_raw).__name__}"
    )
    keyswitch: dict[str, int] = {str(label): note for label, note in ks_raw.items()}
    target_raw: Any = data.get("target")
    assert isinstance(target_raw, str) and target_raw, (
        f"instrument mix {name!r}: `target:` is required -- the MIDI dialect this instrument's "
        f"patch speaks, a data/humanisation/targets/ stem (vpo_ks, philharmonia, vcsl, ...); "
        f"got {target_raw!r}")
    ring_raw: Any = data.get("string_ring")
    return InstrumentMix(
        name=name,
        target=load_target(target_raw),
        by_label=by_label,
        default_fill=fill_field(default_raw, f"instrument mix {name!r} default_fill"),
        keyswitch=keyswitch,
        accompanying_registration=data.get("accompanying_registration"),
        duck_depth_db=_optional_depth(data.get("duck_depth_db"), name),
        string_ring=build_string_ring(
            fill_field(ring_raw, f"instrument mix {name!r} string_ring")
            if ring_raw is not None else None, instrument=name,
            open_strings=build_open_strings(data.get("open_strings"), f"instrument mix {name!r} open_strings")),
    )


def _optional_depth(raw: Any, name: str) -> float | None:
    """An instrument's authored duck depth, or None when the file carries none."""
    if raw is None:
        return None
    assert_duck_depth(raw, f"instrument mix {name!r}: duck_depth_db")
    return float(raw)


def load_instrument_mix(name: str) -> InstrumentMix:
    """Load and validate ``data/humanisation/mix/<name>.yaml``."""
    path: Path = _MIX_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"instrument mix {name!r} not found at {path}; add the descriptor YAML "
        f"or fix the mix name"
    )
    with path.open(encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict), (
        f"{path}: expected a YAML mapping at the top level, got "
        f"{type(loaded).__name__}"
    )
    return build_instrument_mix(data=loaded, name=name)
