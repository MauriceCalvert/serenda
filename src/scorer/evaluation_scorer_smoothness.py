"""Voice-leading smoothness (Huron pitch proximity) for the evaluation scorer.

Split out of evaluation_scorer for M008; the public scorer re-imports these
private helpers so the module path is unchanged for callers.
"""

from common.constants import SMOOTHNESS_STEP_SEMITONES
from common.domain import Note


def _melodic_intervals(notes: list[Note]) -> list[int]:
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    intervals: list[int] = []
    for vnotes in by_voice.values():
        vnotes.sort(key=lambda n: n.onset)
        for a, b in zip(vnotes, vnotes[1:]):
            if a.onset + a.duration == b.onset:  # contiguous only
                intervals.append(abs(b.pitch - a.pitch))
    return intervals


def _smoothness(notes: list[Note]) -> float:
    intervals: list[int] = _melodic_intervals(notes=notes)
    if not intervals:
        return 1.0
    steps: int = sum(1 for i in intervals if i <= SMOOTHNESS_STEP_SEMITONES)
    return steps / len(intervals)


def _smoothness_by_voice(notes: list[Note]) -> tuple[float, ...]:
    """The stepwise census per voice (v1_4 OD-2: the leap-diet
    dashboard target is per voice, not pooled)."""
    voices: list[int] = sorted({n.voice for n in notes})
    return tuple(
        _smoothness(notes=[n for n in notes if n.voice == v])
        for v in voices
    )


def _mean_interval(notes: list[Note]) -> float:
    intervals: list[int] = _melodic_intervals(notes=notes)
    if not intervals:
        return 0.0
    return sum(intervals) / len(intervals)
