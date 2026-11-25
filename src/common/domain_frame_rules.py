# Degree convention: 1-based (tonic=1, leading tone=7)

"""The RULES a frame is drawn and placed from (see common.domain facade;
`docs/Tier3_Design/violin_prelude.md` S11.2, S11.4, S11.7; `cello_prelude_passage.md` S5.4, S7.0).

The typed reading of a slice's `frame.yaml` and `passages.yaml` (`solo_line_frame_rules.load_frame_rules`):
every value here came out of a record the loader held to its provenance -- witnesses from two pieces or a door
tagged with its ruling (`solo_line_frame_records`) -- so nothing below is a default. A degree is a numeral in
the key its section sounds in; a mode keys the pools and the labels; a metre keys the head pool (G3). A
section sounds a passage or a gesture, never both; what the surface sounds is `SurfaceRules`
(`common.domain_passage_rules`). The coordinate and voicing records each slice states (G4, G5, G7, G8) are
the loader's to hold to the values the engine implements; here they are carried as read.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field

from common.domain_frame import FIGURES, MODES, SIDES
from common.domain_passage_rules import GESTURES, Metre, SurfaceRules

HOME = "home"                                # the key region a frame opens in; `opens` names a `keys` record
BASSES = ("tonic", "dominant", "free")       # a fall's bass: T, D, or the nearest chord member


@dataclass(frozen=True)
class FramePedal:
    """A pedal record: the degree it re-strikes, whether the harmony changes over it, whether it is the
    dominant BLOCK, and whether the apex sounds over it. Sections naming one pedal in a row share one run."""
    name:            str
    degree:          str
    changes_harmony: bool
    block:           bool
    holds_apex:      bool


@dataclass(frozen=True)
class FrameSection:
    """One section of the frame. `bars` is None where it is the drawn head length. `anchor` fixes its first
    bar's degree -- None where the file states `anchor: none` (every section states one, L031) -- `lands` its
    LAST bar's the same way, and `keeps` every bar's; `opens` starts a key region, named by the frame's `keys`
    record of that name; `bass` is a fall's. It sounds either a `passage` or a `gesture`."""
    role:     str
    arch:     str
    bars:     int | None
    timings:  tuple[str, ...]
    opens:    str | None
    anchor:   str | None
    lands:    str | None
    keeps:    str | None
    pedal:    FramePedal | None
    passage:  str | None
    bass:     str | None
    gesture:  str | None
    applied:  bool
    # The `lengths` record `bars` came from (None for the drawn head), which the lengths POOL is keyed by
    # (violin_prelude.md S13.10): sections naming one record share the length a draw gives it.
    length:   str | None = None

    def __post_init__(self) -> None:
        assert self.bars is None or (type(self.bars) is int and self.bars >= 1), (
            f"section {self.role!r}: bars {self.bars!r} must be a length >= 1 or the drawn head")
        assert self.opens is None or (isinstance(self.opens, str) and self.opens), (
            f"section {self.role!r}: `opens` names a record of the frame's `keys`, got {self.opens!r}")
        assert self.passage in FIGURES + (None,), f"section {self.role!r}: `passage` is one of {FIGURES}"
        assert (self.passage == FIGURES[0]) == (self.bass is not None) and self.bass in BASSES + (None,), (
            f"section {self.role!r}: a {FIGURES[0]} names its bass among {BASSES} and nothing else does, got "
            f"passage {self.passage!r} bass {self.bass!r}")
        assert isinstance(self.applied, bool), f"section {self.role!r}: `applied` is true or false"
        assert (self.passage is None) != (self.gesture is None) and self.gesture in GESTURES + (None,), (
            f"section {self.role!r} sounds a `passage` among {FIGURES} or a `gesture` among {GESTURES}, exactly "
            f"one of them; got passage {self.passage!r} gesture {self.gesture!r}")


@dataclass(frozen=True)
class PassageRules:
    """Where a pin passage's pin and walker go, what a passage bar leaves its free ranks -- the other rank's
    rule (G7) and a fall's voicing by its `fall` rule at least `spacing` semitones above its bass (G5, G12) -- and
    where the departure's free bass enters: the `departure_member` (the member rule, G8) nearest T +
    `departure_near`."""
    pin_degrees:      tuple[int, ...]
    pin_order:        tuple[str, ...]
    pin_near:         int
    walker_step:      int
    walker_sides:     tuple[str, ...]
    other:            str
    fall:             str
    spacing:          int
    departure_near:   int
    departure_member: str

    def __post_init__(self) -> None:
        assert self.walker_sides and set(self.walker_sides) <= set(SIDES) and self.walker_step != 0, (
            f"a walker steps (not 0, got {self.walker_step}) and lies on sides among {SIDES}, got "
            f"{self.walker_sides}")


@dataclass(frozen=True)
class FrameRules:
    """A slice's frame: the pools (options in file order; the head lengths per metre, G3; the MIDDLE per mode, each
    option the optional sections a draw keeps -- one empty option where the slice states no middle pool, so every
    section sounds, G11), the KEYS -- each key region a section may open, by name (`home` among them), its
    itinerary label per mode -- the apex offset and the dominant coordinate's rule (G4), the span the opening falls
    and the last bar rises through, the sections in the order they sound, the PEDAL HOLDS -- one walk-hold rule per
    pedal record, by name (`cello_prelude_passage.md` S12) -- the passage rules and the surface they sound."""
    slice_name: str
    metres:     tuple[Metre, ...]
    timings:    Mapping[str, tuple[str, ...]]
    heads:      Mapping[Metre, tuple[int, ...]]
    middles:    Mapping[str, tuple[tuple[str, ...], ...]]
    keys:       Mapping[str, Mapping[str, str]]
    apex_above: int
    dominant:   str
    span:       int
    sections:   tuple[FrameSection, ...]
    pedal_holds: Mapping[str, str]
    passages:   PassageRules
    surface:    SurfaceRules
    # The LENGTHS pool (violin_prelude.md S13.10): a length record's name -> every bar count a draw may give the
    # sections naming it, in file order. Empty where the slice pools none: every section keeps its one value.
    lengths:    Mapping[str, tuple[int, ...]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        assert {s.pedal.name for s in self.sections if s.pedal is not None} <= set(self.pedal_holds), (
            f"{self.slice_name}: `pedal_holds` states a rule for {sorted(self.pedal_holds)}, but the sections name the "
            f"pedals {sorted({s.pedal.name for s in self.sections if s.pedal is not None})} -- one rule per pedal")
        for what, pool in (("timing", self.timings), ("middle pool", self.middles),
                           *((f"key {name}", key) for name, key in self.keys.items())):
            assert set(pool) == set(MODES), f"{self.slice_name}: the {what} names modes {sorted(pool)}, not {MODES}"
        opened = {s.opens for s in self.sections} - {None}
        assert HOME in self.keys and set(self.keys) == opened and all(
            isinstance(label, str) and label for key in self.keys.values() for label in key.values()), (
            f"{self.slice_name}: `keys` states {sorted(self.keys)} and the sections open {sorted(opened)} -- every key "
            f"a section opens is stated, every key stated is opened, `{HOME}` among them, each an itinerary label "
            f"per mode")
        assert self.metres and set(self.heads) == set(self.metres) and all(self.heads.values()) and all(
            self.timings.values()), (
            f"{self.slice_name}: a pool is empty, or the head pool does not name each drawn metre (metre "
            f"{self.metres}, head {dict(self.heads)}, timing {self.timings})")
        assert self.sections and self.sections[0].opens == HOME, (
            f"{self.slice_name}: the first section must open the `{HOME}` key region")
        assert set(self.surface.heads) == set(self.metres) and all(
            set(self.surface.heads[m]) == set(self.heads[m]) for m in self.metres) and self.span >= 1 and (
            self.apex_above >= self.span), (
            f"{self.slice_name}: a head figure for every drawn head length of every metre {dict(self.heads)} (got "
            f"{[(m, sorted(h)) for m, h in self.surface.heads.items()]}), and the apex offset {self.apex_above} "
            f"at least the span {self.span}: the apex lies strictly above the opening's first note, so it is the "
            f"piece's unique maximum")
        drawn = {t for options in self.timings.values() for t in options}
        assert all(set(s.timings) <= drawn for s in self.sections), (
            f"{self.slice_name}: a section sounds only in timings the pools draw, {sorted(drawn)}")
        assert all(pool and len({frozenset(o) for o in pool}) == len(pool) and all(
            isinstance(o, tuple) and len(set(o)) == len(o) for o in pool) for pool in self.middles.values()), (
            f"{self.slice_name}: each mode's middle pool lists at least one option and distinct options (as sets of "
            f"roles), none naming a role twice; got {dict(self.middles)}")
        by_role = {s.role: s for s in self.sections}
        stray = sorted({r for pool in self.middles.values() for o in pool for r in o if r not in by_role or (
            by_role[r].opens == HOME or set(by_role[r].timings) != drawn)})
        assert not stray, (
            f"{self.slice_name}: a middle option names only sections of the frame that open no `{HOME}` region and "
            f"sound in every timing the pools draw ({sorted(drawn)}), so dropping one leaves the form whole; "
            f"{stray} are not such sections")
        named = {s.length for s in self.sections} - {None}
        assert set(self.lengths) <= named and all(
            pool and all(type(n) is int and n >= 1 for n in pool) and len(set(pool)) == len(pool)
            for pool in self.lengths.values()), (
            f"{self.slice_name}: the lengths pool names only length records the sections use ({sorted(named)}), "
            f"each with distinct whole bar counts >= 1; got {dict(self.lengths)}")
