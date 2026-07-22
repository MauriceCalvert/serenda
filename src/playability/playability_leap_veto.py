"""Per-actuator leap veto (#0075 residual): the physical per-instrument leap
ceiling (actuators[].max_leap) and the stylistic affect ceiling
(IntervalVocabulary.max_leap_semitones) BOTH bind. Neither subsumes the other, so
the effective ceiling is the stricter (min) of the two (playability.md section
10). This is the generator-side seam that takes both as parameters; the live
pipeline binds them at different stages -- the stylistic at generation (the
subject solver clamps to it), the physical at checking (piece_checker's
physical_leap fault, keyed to VoiceCapability.max_leap).
"""
from __future__ import annotations

from playability.playability_reach_model import ActuatorReach


def effective_leap_ceiling(physical_max_leap: int, stylistic_max_leap: int) -> int:
    """The leap ceiling a note must not exceed, given the two independent
    sources (playability.md section 10): the per-instrument PHYSICAL ceiling
    (`actuators[].max_leap`) and the affect STYLISTIC ceiling
    (`IntervalVocabulary.max_leap_semitones`). Neither subsumes the other -- a leap may
    exceed neither -- so the effective ceiling is the stricter (min). This is
    voice-agnostic (D011): it depends on the carrying actuator and the affect,
    not on which voice sounds the leap."""
    assert physical_max_leap > 0, (
        f"physical_max_leap must be a positive semitone count, got "
        f"{physical_max_leap}; fix the instrument file's actuators[].max_leap"
    )
    assert stylistic_max_leap > 0, (
        f"stylistic_max_leap must be a positive semitone count, got "
        f"{stylistic_max_leap}; fix the affect's interval_vocabulary.max_leap_semitones"
    )
    return min(physical_max_leap, stylistic_max_leap)


def leap_veto(
    prev_pitch: int,
    pitch: int,
    actuator: ActuatorReach,
    stylistic_max_leap: int,
) -> str | None:
    """Return None if the melodic move `prev_pitch -> pitch` is within the
    effective leap ceiling for `actuator`; else a reason string naming the
    breach. The effective ceiling is `min(actuator.max_leap,
    stylistic_max_leap)` (playability.md section 10): the PHYSICAL per-instrument
    ceiling and the STYLISTIC brief/affect ceiling both bind. Voice-agnostic
    (D011); this is the guard side (D010) of the per-actuator leap rule the
    generators prevent."""
    ceiling: int = effective_leap_ceiling(
        physical_max_leap=actuator.max_leap,
        stylistic_max_leap=stylistic_max_leap,
    )
    leap: int = abs(pitch - prev_pitch)
    if leap <= ceiling:
        return None
    which: str = (
        "physical" if actuator.max_leap <= stylistic_max_leap else "stylistic"
    )
    return (
        f"leap {prev_pitch}->{pitch} = {leap} semitones exceeds the effective "
        f"ceiling {ceiling} on actuator {actuator.name!r} (the stricter of "
        f"physical {actuator.max_leap} and stylistic {stylistic_max_leap}; "
        f"{which} binds)"
    )
