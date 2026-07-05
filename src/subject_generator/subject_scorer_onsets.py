import logging
from fractions import Fraction


_logger: logging.Logger = logging.getLogger(__name__)


def bar_length(metre: tuple[int, int]) -> Fraction:
    """Return bar duration in whole-note units."""
    return Fraction(metre[0], metre[1])


def strong_beat_onsets(
    total_duration: Fraction,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Return all strong-beat onsets from 0 up to total_duration.

    In 4/4, beats 1 and 3 of each bar -> offsets 0, 1/2, 1, 3/2, ...
    """
    bl: Fraction = bar_length(metre=metre)
    beat_unit: Fraction = Fraction(1, metre[1])
    result: list[Fraction] = []
    onset: Fraction = Fraction(0)
    # Guard: iteration count limited by total duration / beat unit.
    max_iterations: int = int(total_duration / beat_unit) + 2
    iteration: int = 0
    while onset < total_duration:
        assert iteration < max_iterations, (
            f"strong_beat_onsets exceeded max_iterations {max_iterations}"
        )
        iteration += 1
        bar_offset: Fraction = onset % bl
        beat_pos: Fraction = bar_offset / beat_unit
        if beat_pos == int(beat_pos) and int(beat_pos) % 2 == 0:
            result.append(onset)
        onset = onset + beat_unit
    return result


def degree_at_onset(
    durations: list[Fraction],
    degrees: list[int],
    onset: Fraction,
) -> int | None:
    """Return the degree sounding at onset, or None if none covers it."""
    cum: Fraction = Fraction(0)
    for i, dur in enumerate(durations):
        if cum <= onset < cum + dur:
            return degrees[i]
        cum = cum + dur
    return None
