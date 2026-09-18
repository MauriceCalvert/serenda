"""Parse and load a `RenderTarget` from its `data/humanisation/targets/<name>.yaml`
descriptor (perf-render spec 2). Split out of `humanisation.target` (M008 size):
the dataclass and its invariants stay in `target`; this sibling owns the defensive
YAML parsing that turns the nested descriptor form (design 5) into a validated
`RenderTarget`. `humanisation.target` re-imports `build_target`/`load_target` so the
public API resolves unchanged.

The loader is defensive against faulty external YAML (CLAUDE.md Coding): a missing
field takes its documented default; a contradictory descriptor throws with a message
that makes the fix obvious. Range/consistency invariants are enforced by
`RenderTarget.__post_init__`, not here (L017: one source of truth).

See docs/Tier3_Design/performance_render_model.md and
docs/Tier4_Specs/performance_render.md.
"""
from pathlib import Path
from typing import Any

import yaml

from common.constants import DEFAULT_CC_RESOLUTION_PER_WHOLE, _ROOT
from humanisation.target import RenderTarget

_TARGETS_DIR: Path = _ROOT / "data" / "humanisation" / "targets"

# Defaults are the obvious ones (spec 2.1): no chord roll, articulation by
# duration, a 16th-note CC grid.
_DEFAULT_DYNAMIC_MODE: str = "velocity"
_DEFAULT_ARTIC_MODE: str = "duration"
_DEFAULT_CHORD_ROLL_MS: float = 0.0
_DEFAULT_CHORD_ROLL_DIRECTION: str = "up"
_DEFAULT_CC_RESOLUTION_PER_WHOLE: int = DEFAULT_CC_RESOLUTION_PER_WHOLE
_VALID_ROLL_DIRECTIONS: frozenset[str] = frozenset({"up", "down"})


def _span(data: dict, key: str) -> dict:
    """A descriptor sub-span as a mapping. `none` / null / a missing key all
    mean "feature absent" and collapse to an empty mapping (so its fields take
    their defaults)."""
    raw: Any = data.get(key)
    if raw is None or raw == "none":
        return {}
    assert isinstance(raw, dict), (
        f"render target span {key!r} must be a mapping (or 'none'/null), "
        f"got {type(raw).__name__}"
    )
    return raw


def _cc_int(value: Any, label: str) -> int | None:
    """Coerce a CC-number field: an int (not bool) or None. Range is checked on
    the dataclass; this guards the TYPE so the range check never compares a
    string against an int."""
    if value is None:
        return None
    assert isinstance(value, int) and not isinstance(value, bool), (
        f"render target field {label} must be an integer CC number or null, "
        f"got {value!r}"
    )
    return value


def build_target(data: dict, name: str) -> RenderTarget:
    """Parse the nested descriptor form (design 5) into a validated
    `RenderTarget`. Defaults are applied here; the validation invariants are
    enforced by `RenderTarget.__post_init__`."""
    assert isinstance(data, dict), (
        f"render target {name!r}: the top level must be a mapping, got "
        f"{type(data).__name__}"
    )
    dyn: dict = _span(data, "dynamic")
    artic: dict = _span(data, "articulation")
    vib: dict = _span(data, "vibrato")
    pedal: dict = _span(data, "pedal")
    roll: dict = _span(data, "chord_roll")

    dynamic_mode: Any = dyn.get("mode", _DEFAULT_DYNAMIC_MODE)
    artic_mode: Any = artic.get("mode", _DEFAULT_ARTIC_MODE)

    keyswitch_raw: Any = artic.get("map", {})
    assert isinstance(keyswitch_raw, dict), (
        f"render target {name!r}: articulation.map must be a mapping of "
        f"label -> MIDI note, got {type(keyswitch_raw).__name__}"
    )
    keyswitch: dict[str, int] = {}
    for label, note in keyswitch_raw.items():
        assert isinstance(note, int) and not isinstance(note, bool), (
            f"render target {name!r}: keyswitch {label!r} note must be an "
            f"integer MIDI note, got {note!r}"
        )
        keyswitch[str(label)] = note

    ms_raw: Any = roll.get("ms_per_note", _DEFAULT_CHORD_ROLL_MS)
    assert isinstance(ms_raw, (int, float)) and not isinstance(ms_raw, bool), (
        f"render target {name!r}: chord_roll.ms_per_note must be a number, got "
        f"{ms_raw!r}"
    )
    direction: Any = roll.get("direction", _DEFAULT_CHORD_ROLL_DIRECTION)
    assert direction in _VALID_ROLL_DIRECTIONS, (
        f"render target {name!r}: chord_roll.direction {direction!r} must be "
        f"one of {sorted(_VALID_ROLL_DIRECTIONS)}"
    )

    res_raw: Any = data.get(
        "cc_resolution_per_whole", _DEFAULT_CC_RESOLUTION_PER_WHOLE)
    assert isinstance(res_raw, int) and not isinstance(res_raw, bool), (
        f"render target {name!r}: cc_resolution_per_whole must be an integer, "
        f"got {res_raw!r}"
    )

    return RenderTarget(
        name=name,
        dynamic_mode=str(dynamic_mode),
        dynamic_cc=_cc_int(dyn.get("dynamic_cc"), f"{name}.dynamic.dynamic_cc"),
        expression_cc=_cc_int(
            dyn.get("expression_cc"), f"{name}.dynamic.expression_cc"),
        attack_velocity=_cc_int(
            dyn.get("attack_velocity"), f"{name}.dynamic.attack_velocity"),
        artic_mode=str(artic_mode),
        keyswitch=keyswitch,
        vibrato_cc=_cc_int(vib.get("cc"), f"{name}.vibrato.cc"),
        pedal_cc=_cc_int(pedal.get("cc"), f"{name}.pedal.cc"),
        chord_roll_ms=float(ms_raw),
        chord_roll_up=direction == "up",
        cc_resolution_per_whole=res_raw,
    )


def load_target(name: str) -> RenderTarget:
    """Load and validate `data/humanisation/targets/<name>.yaml`."""
    path: Path = _TARGETS_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"render target {name!r} not found at {path}; add the descriptor YAML "
        f"or fix the target name"
    )
    with path.open(encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict), (
        f"{path}: expected a YAML mapping at the top level, got "
        f"{type(loaded).__name__}"
    )
    return build_target(data=loaded, name=name)
