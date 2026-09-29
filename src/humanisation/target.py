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
YAML loader (L017: one source of truth for what a valid target is). The defensive
YAML parsing (`build_target`/`load_target`) lives in `humanisation.target_loader`
and is re-imported below so the public API resolves unchanged (M008 size split).

See docs/Tier3_Design/performance_render_model.md and
docs/Tier4_Specs/performance_render.md.
"""
from dataclasses import dataclass, field
from typing import Literal

from common.constants import (
    KEYSWITCH_VELOCITY, MIDI_DATA_MAX, MIDI_DATA_MIN, MIN_PLAYED_VELOCITY)
from humanisation.curve import ControlCurve

DynamicMode = Literal["velocity", "cc"]
ArticMode = Literal["duration", "keyswitch"]

_VALID_DYNAMIC_MODES: frozenset[str] = frozenset({"velocity", "cc"})
_VALID_ARTIC_MODES: frozenset[str] = frozenset({"duration", "keyswitch"})


@dataclass(frozen=True)
class RenderTarget:
    """A render engine's dialect, loaded from data (spec 2). All MIDI-specific
    realisation lives here; the performance domain stays target-agnostic."""

    name: str
    dynamic_mode: DynamicMode
    dynamic_cc: int | None
    expression_cc: int | None
    artic_mode: ArticMode
    keyswitch: dict[str, int]
    vibrato_cc: int | None
    pedal_cc: int | None
    chord_roll_ms: float
    chord_roll_up: bool
    cc_resolution_per_whole: int
    # For a cc-mode target whose loudness rides the dynamic CC, the note-on
    # velocity is NOT the dynamic -- it only sets the sample's attack/layer. When
    # set, EVERY played note is emitted at this fixed velocity so the CC owns
    # loudness and the humanised phrase-dynamic does not double-count through the
    # engine's amp_veltrack (operator ear 2026-07-12: a VPO string with both a CC1
    # ride and a varying note velocity swings loudness twice). `None` keeps the
    # humanised/lead-duck velocity (today's behaviour). Forbidden in velocity mode,
    # where velocity IS the dynamic.
    attack_velocity: int | None = None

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
            assert cc is None or MIDI_DATA_MIN <= cc <= MIDI_DATA_MAX, (
                f"render target {n!r}: {label} {cc} is outside "
                f"{MIDI_DATA_MIN}..{MIDI_DATA_MAX}"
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
            assert self.attack_velocity is None, (
                f"render target {n!r}: dynamic_mode 'velocity' forbids "
                f"attack_velocity (velocity IS the dynamic, so it cannot also be "
                f"pinned); remove it or switch to mode 'cc'"
            )
        assert self.attack_velocity is None or (
            MIN_PLAYED_VELOCITY <= self.attack_velocity <= MIDI_DATA_MAX), (
            f"render target {n!r}: attack_velocity {self.attack_velocity} must be "
            f"in {MIN_PLAYED_VELOCITY}..{MIDI_DATA_MAX} (a played note-on velocity; "
            f"{KEYSWITCH_VELOCITY} is reserved for the keyswitch arm) or null"
        )
        assert self.artic_mode in _VALID_ARTIC_MODES, (
            f"render target {n!r}: artic_mode {self.artic_mode!r} is not one "
            f"of {sorted(_VALID_ARTIC_MODES)}"
        )
        for label, note in self.keyswitch.items():
            assert MIDI_DATA_MIN <= note <= MIDI_DATA_MAX, (
                f"render target {n!r}: keyswitch {label!r} -> note {note} is "
                f"outside {MIDI_DATA_MIN}..{MIDI_DATA_MAX}"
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


def flat_dynamics_allowed(target: RenderTarget | None) -> bool:
    """Whether a render of this target's ``.human.mid`` may skip the REAPER interface's
    moving-CC dynamics guard (``--allow-flat-dynamics``). The single authority (L017) for a
    rule two edges need: ``tools/compose_flac.py`` (--render) and ``publisher.publish``
    (--publish).

    With NO target, or a velocity-mode one, the performance carries its dynamic in note
    velocity and writes no CC stream -- the plucked/keyboard path, which the guard would
    wrongly refuse. A cc-mode target (VPO, SINE) puts the dynamic curve on a CC, so the
    guard stays ON and refuses a render whose curve never reached the MIDI."""
    return target is None or target.dynamic_mode == "velocity"


@dataclass(frozen=True)
class VoiceCurves:
    """The per-voice performance curves handed to the writer (spec 3): a
    `dynamic` intensity curve, an optional `vibrato` curve, and per-note
    articulation labels keyed by the note's onset tick."""

    dynamic: ControlCurve | None = None
    vibrato: ControlCurve | None = None
    articulation: dict[int, str] = field(default_factory=dict)


# The defensive YAML parser lives in the sibling module (M008 size split). It is
# imported AFTER RenderTarget is defined -- target_loader imports RenderTarget
# from here, so the class must exist first. Re-imported so the public API
# (build_target / load_target) still resolves from humanisation.target.
from humanisation.target_loader import build_target, load_target  # noqa: E402
