"""Notes inegales: onset/duration deltas in whole-note units (not seconds).

A pair of equal, consecutive, stepwise short notes is swung long-short by
`notes_inegales_ratio`. The timing facade folds the resulting per-index deltas
into `apply_timing` alongside the second-offset models.
"""
from dataclasses import dataclass

from common.constants import (
    HUMANISATION_CONSECUTIVE_EPSILON_WHOLE,
    HUMANISATION_INEGALES_MAX_RATIO,
    HUMANISATION_INEGALES_MIN_RATIO,
    HUMANISATION_STEP_SEMITONES,
)
from humanisation.analysis import PerfNote
from humanisation.profile import ArticulationProfile


@dataclass(frozen=True)
class _Inegales:
    onset_delta: float
    duration_delta: float


def _is_stepwise(a: int, b: int) -> bool:
    return abs(a - b) <= HUMANISATION_STEP_SEMITONES


def _pair_is_inegalisable(first: PerfNote, second: PerfNote,
                          threshold: float) -> bool:
    """True if the consecutive pair is a candidate for the long-short swing:
    both short (<= threshold), adjacent (no gap), stepwise, and equal in
    duration. Same guard order as the former if/continue chain."""
    if first.duration > threshold or second.duration > threshold:
        return False
    gap: float = abs(first.onset + first.duration - second.onset)
    if gap > HUMANISATION_CONSECUTIVE_EPSILON_WHOLE:
        return False
    if not _is_stepwise(first.pitch, second.pitch):
        return False
    return abs(first.duration - second.duration) <= \
        HUMANISATION_CONSECUTIVE_EPSILON_WHOLE


def _inegales(notes: list[PerfNote],
              profile: ArticulationProfile) -> dict[int, _Inegales]:
    ratio: float = profile.notes_inegales_ratio
    if ratio <= HUMANISATION_INEGALES_MIN_RATIO or \
            ratio > HUMANISATION_INEGALES_MAX_RATIO:
        return {}
    threshold: float = profile.notes_inegales_threshold
    long_fraction: float = ratio / (ratio + 1.0)
    short_fraction: float = 1.0 / (ratio + 1.0)

    by_voice: dict[int, list[PerfNote]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)

    out: dict[int, _Inegales] = {}
    for voice_notes in by_voice.values():
        voice_notes.sort(key=lambda n: n.onset)
        for j in range(len(voice_notes) - 1):
            first: PerfNote = voice_notes[j]
            second: PerfNote = voice_notes[j + 1]
            if not _pair_is_inegalisable(first, second, threshold):
                continue
            total: float = first.duration + second.duration
            new_first: float = total * long_fraction
            new_second: float = total * short_fraction
            out[first.index] = _Inegales(
                onset_delta=0.0, duration_delta=new_first - first.duration)
            out[second.index] = _Inegales(
                onset_delta=new_first - first.duration,
                duration_delta=new_second - second.duration)
    return out
