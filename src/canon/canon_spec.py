# Duration convention: whole-note units.

"""The canon v2 loader (spec section 2): a genre's `canon:` block (or a named preset it
overlays) into a fully-resolved `CanonSpec`, refusing at load with a message naming the
fix (L021). The shipped v1 block `{distance_bars, interval_semitones}` is translated,
not refused (`canon_spec_v1`), so every current genre keeps resolving.

Pure but for reading a preset file. Split across `canon_spec_{v1,parse,time,refuse}`
and the map algebra `canon_map` (M008: the package is deliberately many small modules).
"""

from fractions import Fraction
from pathlib import Path

import yaml

from common.domain_canon import CanonSpec
from canon.canon_spec_parse import parse_v2
from canon.canon_spec_refuse import refuse_context
from canon.canon_spec_v1 import translate_v1

_V1_KEYS = frozenset({"distance_bars", "interval_semitones"})
_V2_KEYS = frozenset({
    "preset", "generators", "voices", "time_structure", "key_plan", "harmonic_grid",
    "inferred_unit", "close", "coda_bars", "sections", "exchange", "presentation", "solver",
    "crossing_exempt", "cell_families",
})


def _load_preset(*, name: str, presets_dir: Path) -> dict:
    assert "/" not in name and "\\" not in name and name not in (".", ".."), (
        f"canon preset name {name!r} must be a bare stem (no path separators)"
    )
    path = presets_dir / f"{name}.yaml"
    assert path.exists(), (
        f"canon preset {name!r} names {path}, which does not exist; add the preset file"
    )
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"canon preset {path} must be a mapping, got {data!r}"
    return data


def _overlay_preset(*, block: dict, presets_dir: Path) -> dict:
    preset = block.get("preset")
    base = {} if preset is None else _load_preset(name=str(preset), presets_dir=presets_dir)
    merged = {**base, **{k: v for k, v in block.items() if k != "preset"}}
    unknown = set(merged) - _V2_KEYS
    assert not unknown, (
        f"unknown canon key(s) {sorted(unknown)}; the v2 keys are {sorted(_V2_KEYS)}"
    )
    return merged


def spec_from_block(
    *, block: object, presets_dir: Path, voice_count: int, bar_length: Fraction,
    voice_bodies: dict[int, str], ground: tuple[int, ...] | None,
) -> CanonSpec:
    """Resolve a genre's `canon:` value (v1 or v2, preset or inline) to a CanonSpec."""
    assert isinstance(block, dict) and block, (
        f"a genre's `canon:` block must be a non-empty mapping, got {block!r}"
    )
    if set(block) == _V1_KEYS:
        spec = translate_v1(block=block, bar_length=bar_length)
        refuse_context(spec=spec, mapping={}, voice_count=voice_count, ground=ground,
                       voice_bodies=voice_bodies)
        return spec
    mapping = _overlay_preset(block=block, presets_dir=presets_dir)
    spec = parse_v2(mapping=mapping)
    refuse_context(spec=spec, mapping=mapping, voice_count=voice_count, ground=ground,
                   voice_bodies=voice_bodies)
    return spec
