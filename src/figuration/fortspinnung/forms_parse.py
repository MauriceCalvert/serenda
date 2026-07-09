"""Defensive YAML->object parsers for prelude recipes (the falsifiable seam).

Every field is type-checked and every name resolved at parse time, so a typo
throws at source with a fix-obvious message rather than degrading silently (the
no-fallback law). ``parse_form`` takes a raw mapping directly, so a malformed
recipe is falsifiable without a file (fortspinnung_forms_test).
"""

from fractions import Fraction

from figuration.fortspinnung.engine_library import load_engine, load_register
from figuration.fortspinnung.fill import FILL_LEVELS
from figuration.fortspinnung.forms_legality import validate_form_engines
from figuration.fortspinnung.forms_recipe import PreludeForm, Station
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure
from figuration.fortspinnung.textures import LegTexture

_GRAIN_NAMES: dict[str, Fraction] = {"1/16": Fraction(1, 16), "1/8": Fraction(1, 8)}
_FIGURE_KEYS: frozenset[str] = frozenset({"slots", "notes", "grain", "moves", "gain"})
_TEXTURE_KEYS: frozenset[str] = frozenset(
    {"intensity", "chords_per_lead", "solo_tail", "settle_to", "suspend",
     "engine", "figure", "accel_to"})
_REQUIRED_FORM_KEYS: frozenset[str] = frozenset(
    {"register", "engine", "major_tour", "minor_tour", "textures"})
_OPTIONAL_FORM_KEYS: frozenset[str] = frozenset(
    {"pedal", "head_top_band", "head_distinct_band", "kopfmotiv_notes", "vordersatz",
     "vordersatz_fill"})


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


def _parse_band(form: str, raw: dict, *, key: str, what: str) -> tuple[int, int] | None:
    """An optional ``[lo, hi]`` int band from YAML (defensive); None when the
    key is absent -- the one shape both gate bands share."""
    band = raw.get(key)
    if band is None:
        return None
    assert (isinstance(band, list) and len(band) == 2
            and all(isinstance(b, int) for b in band) and band[0] <= band[1]), (
        f"form {form!r}: {key!r} must be [lo, hi] ints with lo <= hi "
        f"({what}), got {band!r}"
    )
    return (band[0], band[1])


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
    top_band = _parse_band(name, raw, key="head_top_band",
                           what="the head's bar-1 top offset over soprano_anchor")
    distinct_band = _parse_band(name, raw, key="head_distinct_band",
                                what="the head's per-key distinct-pitch count")
    kopfmotiv_notes = raw.get("kopfmotiv_notes", 5)
    assert isinstance(kopfmotiv_notes, int) and kopfmotiv_notes >= 2, (
        f"form {name!r}: 'kopfmotiv_notes' must be an int >= 2 (a head needs at "
        f"least one move), got {kopfmotiv_notes!r}"
    )
    vordersatz = raw.get("vordersatz")
    assert vordersatz is None or isinstance(vordersatz, str), (
        f"form {name!r}: 'vordersatz' must be an engine name string, got {vordersatz!r}"
    )
    if vordersatz is not None:
        vengine = load_engine(vordersatz)   # fail fast if the engine is undefined
        assert not vengine.spinning, (
            f"form {name!r}: the vordersatz engine {vordersatz!r} must be cadential "
            f"(spinning: false) -- it STATES home before the spin, it does not "
            f"spin onward; a spinning engine would just be another wheel leg"
        )
    vordersatz_fill = raw.get("vordersatz_fill", "none")
    assert vordersatz_fill in FILL_LEVELS, (
        f"form {name!r}: 'vordersatz_fill' must be one of {list(FILL_LEVELS)} "
        f"(the inner-fill knob under the statement), got {vordersatz_fill!r}"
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
    form = PreludeForm(
        name=name, register=register, engine=engine,
        major_tour=tuple(parse_station(name, s) for s in major_tour),
        minor_tour=tuple(parse_station(name, s) for s in minor_tour),
        textures=tuple(tx for tx, _ in parsed),
        leg_engines=tuple(eng if eng is not None else engine for _, eng in parsed),
        pedal=pedal, head_top_band=top_band, head_distinct_band=distinct_band,
        kopfmotiv_notes=kopfmotiv_notes, vordersatz=vordersatz,
        vordersatz_fill=vordersatz_fill)
    validate_form_engines(form)   # 9.1 leg-engine legality: throw at the data seam
    return form
