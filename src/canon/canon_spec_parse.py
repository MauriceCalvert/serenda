# Degree convention: 1-based. Duration convention: whole-note units.

"""Parse a v2 canon block (already preset-overlaid) into a CanonSpec (spec section 2,
grammar section 10.1). Defensive: every value is external data. Enum-ish fields are
validated by the domain `__post_init__`; this module validates shape and fills the
declared defaults.
"""

from fractions import Fraction

from common.constants import CANON_CELL_FAMILIES
from common.domain_canon import CanonSpec, GeneratorSpec, TransportMap, VoiceSpec
from canon.canon_spec_phrasing import phrasing_from_block
from canon.canon_spec_time import solver_from_block, time_structure_from_block


def fraction_field(*, raw: object, field: str) -> Fraction:
    """A whole-note quantity: an int (whole notes) or an 'a/b' string (a beat, a half-bar)."""
    assert isinstance(raw, (int, str)) and not isinstance(raw, bool), (
        f"canon {field} must be an int or an 'a/b' fraction string, got {raw!r}"
    )
    return Fraction(raw)


def _generator(*, raw: object) -> GeneratorSpec:
    assert isinstance(raw, dict) and "id" in raw, (
        f"a canon generator must be a mapping with an `id`, got {raw!r}"
    )
    cantus = raw.get("cantus")
    return GeneratorSpec(
        id=str(raw["id"]), material=str(raw.get("material", "subject")),
        cantus=(None if cantus is None else str(cantus)), span=str(raw.get("span", "body")),
    )


def _map(*, raw: dict) -> TransportMap:
    time = raw.get("time") or {}
    pitch = raw.get("pitch") or {}
    assert isinstance(time, dict) and isinstance(pitch, dict), (
        f"voice {raw.get('voice')!r} `time`/`pitch` must be mappings, got {time!r}/{pitch!r}"
    )
    return TransportMap(
        delay=fraction_field(raw=time.get("delay", 0), field="voice time.delay"),
        scale=fraction_field(raw=time.get("scale", 1), field="voice time.scale"),
        reverse=bool(time.get("reverse", False)), level=int(pitch.get("level", 0)),
        inversion=bool(pitch.get("inversion", False)), axis=int(pitch.get("axis", 1)),
        mode=str(raw.get("mode", "tonal")),
    )


def _voice(*, raw: object) -> VoiceSpec:
    assert isinstance(raw, dict) and "voice" in raw, (
        f"a canon voice must be a mapping with a `voice` index, got {raw!r}"
    )
    image = str(raw.get("kind", "image")) == "image"
    return VoiceSpec(
        voice=int(raw["voice"]), kind=str(raw.get("kind", "image")),
        source=(str(raw["from"]) if image else None), map=(_map(raw=raw) if image else None),
    )


def _cell_families(raw: object) -> tuple[str, ...]:
    """The span schedule's family distribution, multiplicity = weight (spec section 7). Absent
    leaves the domain's own default, so a v1 lock and a v2 preset resolve alike."""
    if raw is None:
        return CANON_CELL_FAMILIES
    assert isinstance(raw, list) and raw, (
        f"canon `cell_families` must be a non-empty list of family names, got {raw!r}"
    )
    return tuple(str(f) for f in raw)


def _exchange(raw: object) -> tuple[tuple[int, ...], ...]:
    if raw is None:
        return ()
    assert isinstance(raw, list), f"canon `exchange` must be a list of permutations, got {raw!r}"
    return tuple(tuple(int(x) for x in row) for row in raw)


def parse_v2(*, mapping: dict) -> CanonSpec:
    """Parse the merged v2 mapping into a CanonSpec (defaults filled, invariants asserted)."""
    gens = mapping.get("generators")
    voices = mapping.get("voices")
    assert isinstance(gens, list) and gens and isinstance(voices, list) and voices, (
        f"a v2 canon block needs non-empty `generators` and `voices` lists"
    )
    return CanonSpec(
        generators=tuple(_generator(raw=g) for g in gens),
        voices=tuple(sorted((_voice(raw=v) for v in voices), key=lambda v: v.voice)),
        time_structure=time_structure_from_block(
            raw=mapping.get("time_structure"), sections=int(mapping.get("sections", 1)),
            exchange=_exchange(mapping.get("exchange")),
        ),
        key_plan=str(mapping.get("key_plan", "single")),
        harmonic_grid=str(mapping.get("harmonic_grid", "inferred")),
        inferred_unit=str(mapping.get("inferred_unit", "beat")),
        close=str(mapping.get("close", "appended")), coda_bars=int(mapping.get("coda_bars", 0)),
        presentation=str(mapping.get("presentation", "plain")),
        solver=solver_from_block(raw=mapping.get("solver")),
        cell_families=_cell_families(mapping.get("cell_families")),
        crossing_exempt=bool(mapping.get("crossing_exempt", False)),
        phrasing=phrasing_from_block(mapping.get("phrasing")),
    )
