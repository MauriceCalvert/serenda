"""RenderTarget: the data-driven render-engine descriptor (perf-render spec 2).

One `data/humanisation/targets/<name>.yaml` per render engine (Pianoteq, SINE,
a GM soundfont). The adapter is generic; the engine's quirks are data (A003).
`dynamic.mode` (`velocity` vs `cc`) encodes the whole plucked/sustained split:
a plucked target samples the dynamic curve at onset to one velocity and emits no
CC; a sustained target emits the curve as its dynamic CC stream.

The loader is defensive against faulty external YAML (CLAUDE.md Coding): a
missing field takes its documented default; a contradictory descriptor throws
with a message that makes the fix obvious. The validation invariants live on the
dataclass (`__post_init__`) so EVERY construction path is checked, not only the
YAML loader (L017: one source of truth for what a valid target is).

See docs/Tier3_Design/performance_render_model.md and
docs/Tier4_Specs/performance_render.md.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import yaml

from common.constants import MIDI_DATA_MAX, _ROOT
from humanisation.curve import ControlCurve

DynamicMode = Literal["velocity", "cc"]
ArticMode = Literal["duration", "keyswitch"]

_TARGETS_DIR: Path = _ROOT / "data" / "humanisation" / "targets"

# MIDI CC / note numbers occupy 0..MIDI_DATA_MAX. Defaults are the obvious ones
# (spec 2.1): no chord roll, articulation by duration, a 16th-note CC grid.
_MIDI_CC_MIN: int = 0
_DEFAULT_DYNAMIC_MODE: str = "velocity"
_DEFAULT_ARTIC_MODE: str = "duration"
_DEFAULT_CHORD_ROLL_MS: float = 0.0
_DEFAULT_CHORD_ROLL_DIRECTION: str = "up"
_DEFAULT_CC_RESOLUTION_PER_WHOLE: int = 16
_VALID_DYNAMIC_MODES: frozenset[str] = frozenset({"velocity", "cc"})
_VALID_ARTIC_MODES: frozenset[str] = frozenset({"duration", "keyswitch"})
_VALID_ROLL_DIRECTIONS: frozenset[str] = frozenset({"up", "down"})


@dataclass(frozen=True)
class RenderTarget:
    """A render engine's dialect, loaded from data (spec 2). All MIDI-specific
    realisation lives here; the performance domain stays target-agnostic."""

    name: str
    dynamic_mode: str
    dynamic_cc: int | None
    expression_cc: int | None
    artic_mode: str
    keyswitch: dict[str, int]
    vibrato_cc: int | None
    pedal_cc: int | None
    chord_roll_ms: float
    chord_roll_up: bool
    cc_resolution_per_whole: int

    def __post_init__(self) -> None:
        n: str = self.name
        assert self.dynamic_mode in _VALID_DYNAMIC_MODES, (
            f"render target {n!r}: dynamic_mode {self.dynamic_mode!r} is not "
            f"one of {sorted(_VALID_DYNAMIC_MODES)}; fix the descriptor"
        )
        for label, cc in (
            ("dynamic_cc", self.dynamic_cc),
            ("expression_cc", self.expression_cc),
            ("vibrato_cc", self.vibrato_cc),
            ("pedal_cc", self.pedal_cc),
        ):
            assert cc is None or _MIDI_CC_MIN <= cc <= MIDI_DATA_MAX, (
                f"render target {n!r}: {label} {cc} is outside "
                f"{_MIDI_CC_MIN}..{MIDI_DATA_MAX}"
            )
        if self.dynamic_mode == "cc":
            assert self.dynamic_cc is not None, (
                f"render target {n!r}: dynamic_mode 'cc' requires dynamic_cc; a "
                f"cc target with no dynamic CC is an authoring error, not a "
                f"silent fallback (set dynamic_cc, e.g. 1 for SINE / 11 for a "
                f"GM soundfont)"
            )
        else:
            assert self.dynamic_cc is None and self.expression_cc is None, (
                f"render target {n!r}: dynamic_mode 'velocity' forbids "
                f"dynamic_cc/expression_cc (velocity IS the dynamic); remove "
                f"them or switch to mode 'cc'"
            )
        assert self.artic_mode in _VALID_ARTIC_MODES, (
            f"render target {n!r}: artic_mode {self.artic_mode!r} is not one "
            f"of {sorted(_VALID_ARTIC_MODES)}"
        )
        for label, note in self.keyswitch.items():
            assert _MIDI_CC_MIN <= note <= MIDI_DATA_MAX, (
                f"render target {n!r}: keyswitch {label!r} -> note {note} is "
                f"outside {_MIDI_CC_MIN}..{MIDI_DATA_MAX}"
            )
        if self.artic_mode == "duration":
            assert not self.keyswitch, (
                f"render target {n!r}: a keyswitch map is set but artic_mode is "
                f"'duration'; duration already carries articulation -- switch "
                f"to mode 'keyswitch' or drop the map"
            )
        assert self.chord_roll_ms >= 0.0, (
            f"render target {n!r}: chord_roll_ms {self.chord_roll_ms} must be "
            f">= 0 (0 disables the roll)"
        )
        assert self.cc_resolution_per_whole >= 1, (
            f"render target {n!r}: cc_resolution_per_whole "
            f"{self.cc_resolution_per_whole} must be >= 1"
        )


@dataclass(frozen=True)
class VoiceCurves:
    """The per-voice performance curves handed to the writer (spec 3): a
    `dynamic` intensity curve, an optional `vibrato` curve, and per-note
    articulation labels keyed by the note's onset tick."""

    dynamic: ControlCurve | None = None
    vibrato: ControlCurve | None = None
    articulation: dict[int, str] = field(default_factory=dict)


def _section(data: dict, key: str) -> dict:
    """A descriptor sub-section as a mapping. `none` / null / a missing key all
    mean "feature absent" and collapse to an empty mapping (so its fields take
    their defaults)."""
    raw: Any = data.get(key)
    if raw is None or raw == "none":
        return {}
    assert isinstance(raw, dict), (
        f"render target section {key!r} must be a mapping (or 'none'/null), "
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
    dyn: dict = _section(data, "dynamic")
    artic: dict = _section(data, "articulation")
    vib: dict = _section(data, "vibrato")
    pedal: dict = _section(data, "pedal")
    roll: dict = _section(data, "chord_roll")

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
