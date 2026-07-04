"""Per-form prelude recipes (A003: the prelude's front-door recipe is DATA in
``forms.yaml``, not Python constants in full_prelude.py).

A ``PreludeForm`` names the engine (the default harmonic motor), the register
profile, the major/minor grand tours (the key journey the piece travels,
ending on the dominant), and the per-leg texture map -- everything
``compose_full_prelude`` used to hardcode. The ``grand`` form reproduces the
operator-approved #0120 Tier-1 map byte-for-byte; the data file is the seam
new genres and within-genre variety hang off (prelude_refactor_plan.md S6).

Defensive throughout (external data): every field is type-checked and every
name resolved at load time, so a typo throws at source with a fix-obvious
message rather than degrading silently (the no-fallback law). ``parse_form``
takes a raw mapping directly, so a malformed recipe is falsifiable without a
file (fortspinnung_forms_test).
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from figuration.fortspinnung.engine import load_engine, load_register
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure
from figuration.fortspinnung.textures import LegTexture

_FORMS_PATH: Path = Path(__file__).resolve().parent / "forms.yaml"
_CACHE: dict[str, dict] = {}

Station = tuple[int, str]   # (scale degree 1-7, mode) -- one grand-tour station

_GRAIN_NAMES: dict[str, Fraction] = {"1/16": Fraction(1, 16), "1/8": Fraction(1, 8)}
_FIGURE_KEYS: frozenset[str] = frozenset({"slots", "notes", "grain", "moves", "gain"})
_TEXTURE_KEYS: frozenset[str] = frozenset(
    {"intensity", "chords_per_lead", "solo_tail", "settle_to", "suspend",
     "engine", "figure", "accel_to"})
_REQUIRED_FORM_KEYS: frozenset[str] = frozenset(
    {"register", "engine", "major_tour", "minor_tour", "textures"})
_OPTIONAL_FORM_KEYS: frozenset[str] = frozenset({"pedal"})


@dataclass(frozen=True)
class PreludeForm:
    """One complete prelude recipe (forms.yaml ``forms.<name>``): the default
    engine, the register, the major/minor grand tours, and the per-leg texture
    map. ``leg_engines`` are the per-leg engine overrides (the form ``engine``
    where a texture leg names none, that leg's own ``engine:`` where it does),
    one per texture entry -- the lock included; the compiler reads the journey
    legs' entries and ignores the lock's."""

    name: str
    register: str
    engine: str
    major_tour: tuple[Station, ...]
    minor_tour: tuple[Station, ...]
    textures: tuple[LegTexture, ...]
    leg_engines: tuple[str, ...]
    pedal: int | None = None   # V7<->I6/4 swings of the doorstep dominant pedal (846 climax); None = the base lock

    def tour(self, mode: str) -> tuple[Station, ...]:
        """The grand-tour stations for a home of ``mode`` (major_tour /
        minor_tour); both are the same length so one texture map serves both."""
        assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
        return self.major_tour if mode == "major" else self.minor_tour

    def head_riders(self) -> tuple[StepFigure, ...]:
        """The distinct riders the legs render the HEAD under -- every rider the
        head-gate must judge a candidate through, so score = render per leg
        (finding #0125). A DIALOGUE leg renders the classic surface (the
        carrier-swap answer machinery rides it by construction); a STATIC leg
        renders its own figure (and its ``accel_to``) when that figure rides the
        head -- a contour-family override (``moves`` set) replaces the head, so
        it does not constrain the head. Slot riders are keyed by ``(slots, gain)``
        (grain/notes change length, not contour); the returned figure is the
        canonical full-head rider for that key. The gate draws its SPACE from the
        widest of these (leaping iff any is a slot rider) and requires a candidate
        to SING under that widest rider and at least MOVE under the narrower
        ones -- the reason a mixed form (wide static legs + narrow dialogue legs)
        cannot pick a head that collapses to a one-pitch tremolo on the classic
        surface."""
        riders: list[StepFigure] = []
        seen: set[tuple[bool, int]] = set()

        def add(slots: bool, gain: int) -> None:
            if (slots, gain) not in seen:
                seen.add((slots, gain))
                riders.append(StepFigure(slots=True, gain=gain) if slots else CLASSIC)

        for tx in self.textures:
            if tx.chords_per_lead is not None:
                add(False, 1)   # a dialogue leg renders the classic surface
                continue
            for f in (tx.figure, tx.accel_to):
                if f is not None and f.moves is None:
                    add(f.slots, f.gain)
        assert riders, f"form {self.name!r}: no leg renders the head -- the gate has nothing to judge"
        return tuple(riders)


def parse_figure(form: str, raw: object) -> StepFigure:
    """One leg's figure realisation from YAML (defensive). A mapping
    ``{slots, notes, grain, moves}``; ``StepFigure.__post_init__`` enforces the
    rider/grain/notes consistency, so this layer only checks types."""
    assert isinstance(raw, dict), f"form {form!r}: a figure must be a mapping, got {raw!r}"
    assert set(raw) <= _FIGURE_KEYS, (
        f"form {form!r}: a figure takes only {sorted(_FIGURE_KEYS)}, got {sorted(raw)}"
    )
    slots = raw.get("slots", False)
    assert isinstance(slots, bool), f"form {form!r}: figure 'slots' must be a bool, got {slots!r}"
    notes = raw.get("notes")
    assert notes is None or isinstance(notes, int), (
        f"form {form!r}: figure 'notes' must be an int, got {notes!r}"
    )
    grain = raw.get("grain", "1/16")
    assert grain in _GRAIN_NAMES, (
        f"form {form!r}: figure 'grain' must be one of {sorted(_GRAIN_NAMES)}, got {grain!r}"
    )
    moves_raw = raw.get("moves")
    moves: tuple[int, ...] | None = None
    if moves_raw is not None:
        assert isinstance(moves_raw, list) and all(isinstance(m, int) for m in moves_raw), (
            f"form {form!r}: figure 'moves' must be a list of ints, got {moves_raw!r}"
        )
        moves = tuple(moves_raw)
    gain = raw.get("gain", 1)
    assert isinstance(gain, int), f"form {form!r}: figure 'gain' must be an int, got {gain!r}"
    return StepFigure(grain=_GRAIN_NAMES[grain], notes=notes, slots=slots, moves=moves, gain=gain)


def parse_texture(form: str, raw: object) -> tuple[LegTexture, str | None]:
    """One leg's ``(LegTexture, engine-override)`` from YAML (defensive). The
    engine override is the leg's own ``engine:`` key or None (falls back to the
    form engine); ``LegTexture.__post_init__`` enforces the intensity/suspend/
    figure vocabulary, so this layer only checks types."""
    assert isinstance(raw, dict) and "intensity" in raw, (
        f"form {form!r}: each texture must be a mapping with at least 'intensity', got {raw!r}"
    )
    assert set(raw) <= _TEXTURE_KEYS, (
        f"form {form!r}: a texture takes only {sorted(_TEXTURE_KEYS)}, got {sorted(raw)}"
    )
    intensity = raw["intensity"]
    assert isinstance(intensity, str), (
        f"form {form!r}: texture 'intensity' must be a string, got {intensity!r}"
    )
    cpl = raw.get("chords_per_lead")
    assert cpl is None or isinstance(cpl, int), (
        f"form {form!r}: 'chords_per_lead' must be an int, got {cpl!r}"
    )
    solo_tail = raw.get("solo_tail", 0)
    assert isinstance(solo_tail, int), f"form {form!r}: 'solo_tail' must be an int, got {solo_tail!r}"
    settle_to = raw.get("settle_to")
    assert settle_to is None or isinstance(settle_to, str), (
        f"form {form!r}: 'settle_to' must be a string, got {settle_to!r}"
    )
    suspend = raw.get("suspend", False)
    assert isinstance(suspend, bool), f"form {form!r}: 'suspend' must be a bool, got {suspend!r}"
    engine = raw.get("engine")
    assert engine is None or isinstance(engine, str), (
        f"form {form!r}: texture 'engine' must be a string, got {engine!r}"
    )
    if engine is not None:
        load_engine(engine)   # fail fast if the per-leg engine is undefined
    figure = CLASSIC if "figure" not in raw else parse_figure(form, raw["figure"])
    accel_to = None if "accel_to" not in raw else parse_figure(form, raw["accel_to"])
    texture = LegTexture(intensity=intensity, chords_per_lead=cpl, solo_tail=solo_tail,
                         figure=figure, accel_to=accel_to, settle_to=settle_to,
                         suspend=suspend)
    return texture, engine


def parse_station(form: str, raw: object) -> Station:
    """One grand-tour station ``[degree, mode]`` from YAML (defensive)."""
    assert isinstance(raw, (list, tuple)) and len(raw) == 2, (
        f"form {form!r}: a tour station must be a [degree, mode] pair, got {raw!r}"
    )
    degree, mode = raw
    assert isinstance(degree, int) and 1 <= degree <= 7, (
        f"form {form!r}: station degree must be an int in 1-7, got {degree!r}"
    )
    assert mode in ("major", "minor"), (
        f"form {form!r}: station mode must be major|minor, got {mode!r}"
    )
    return (degree, mode)


def parse_form(name: str, raw: object) -> PreludeForm:
    """Build a ``PreludeForm`` from a raw mapping (defensive; the falsifiable
    seam -- a malformed recipe throws here without a file). Resolves the
    register and every engine name at parse time so an undefined name fails at
    source. Enforces the leg/texture arithmetic: one texture per journey leg
    (home + each station) plus the lock, and equal-length tours."""
    assert isinstance(raw, dict), f"form {name!r}: must be a mapping, got {raw!r}"
    missing = _REQUIRED_FORM_KEYS - set(raw)
    assert not missing, f"form {name!r}: missing keys {sorted(missing)}"
    unknown = set(raw) - _REQUIRED_FORM_KEYS - _OPTIONAL_FORM_KEYS
    assert not unknown, f"form {name!r}: unknown keys {sorted(unknown)}"
    pedal = raw.get("pedal")
    assert pedal is None or (isinstance(pedal, int) and pedal >= 1), (
        f"form {name!r}: 'pedal' must be an int >= 1 (V7<->I6/4 swings), got {pedal!r}"
    )
    register, engine = raw["register"], raw["engine"]
    assert isinstance(register, str), f"form {name!r}: 'register' must be a string, got {register!r}"
    assert isinstance(engine, str), f"form {name!r}: 'engine' must be a string, got {engine!r}"
    load_register(register)   # fail fast if the register profile is undefined
    load_engine(engine)       # fail fast if the default engine is undefined
    major_tour, minor_tour, textures = raw["major_tour"], raw["minor_tour"], raw["textures"]
    for label, tour in (("major_tour", major_tour), ("minor_tour", minor_tour)):
        assert isinstance(tour, list) and tour, (
            f"form {name!r}: {label!r} must be a non-empty list of stations, got {tour!r}"
        )
    assert len(major_tour) == len(minor_tour), (
        f"form {name!r}: major_tour and minor_tour must have the same number of "
        f"stations (one texture map serves both), got {len(major_tour)} vs {len(minor_tour)}"
    )
    assert isinstance(textures, list) and textures, (
        f"form {name!r}: 'textures' must be a non-empty list, got {textures!r}"
    )
    assert len(textures) == len(major_tour) + 2, (
        f"form {name!r}: need one texture per leg (home + {len(major_tour)} stations) "
        f"plus the lock = {len(major_tour) + 2}, got {len(textures)}"
    )
    parsed = tuple(parse_texture(name, t) for t in textures)
    return PreludeForm(
        name=name, register=register, engine=engine,
        major_tour=tuple(parse_station(name, s) for s in major_tour),
        minor_tour=tuple(parse_station(name, s) for s in minor_tour),
        textures=tuple(tx for tx, _ in parsed),
        leg_engines=tuple(eng if eng is not None else engine for _, eng in parsed),
        pedal=pedal)


def _forms_data() -> dict:
    if "forms" not in _CACHE:
        assert _FORMS_PATH.exists(), f"fortspinnung forms missing: {_FORMS_PATH}"
        raw = yaml.safe_load(_FORMS_PATH.read_text(encoding="ascii"))
        assert isinstance(raw, dict) and "forms" in raw, (
            f"{_FORMS_PATH}: top level must be a mapping with a 'forms' key"
        )
        forms = raw["forms"]
        assert isinstance(forms, dict) and forms, (
            f"{_FORMS_PATH}: 'forms' must be a non-empty mapping, got {forms!r}"
        )
        _CACHE["forms"] = forms
    return _CACHE["forms"]


def load_form(name: str) -> PreludeForm:
    """The named prelude form from ``forms.yaml`` (defensive: external data)."""
    forms = _forms_data()
    assert name in forms, f"{_FORMS_PATH}: form {name!r} not defined (have {sorted(forms)})"
    return parse_form(name, forms[name])


def form_names() -> tuple[str, ...]:
    """All forms defined in ``forms.yaml``, sorted (for CLI choices)."""
    return tuple(sorted(_forms_data()))
