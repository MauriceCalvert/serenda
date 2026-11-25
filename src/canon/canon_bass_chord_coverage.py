"""Index chord coverage for the bass against fixed canon voices."""

from bisect import bisect_left, bisect_right
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker_harmony import required_chord_pcs
from common.domain import HarmonicGrid, Note
from common.ticks import time_ticks

_PITCH_CLASSES = 12


@dataclass(frozen=True)
class _ChordWindow:
    end: int
    first_bass: int
    last_bass: int
    missing: frozenset[int]
    upper_voices: int


def _coverage_windows(
    *, grid: HarmonicGrid, fixed: list[Note], starts: tuple[int, ...], releases: tuple[int, ...],
) -> tuple[_ChordWindow, ...]:
    """Fixed voicing and bass attack indices for each incomplete harmonic window."""
    upper = [(n.onset.ticks, n.onset.ticks + n.duration.ticks, n.voice, n.pitch % _PITCH_CLASSES)
             for n in fixed]
    windows: list[_ChordWindow] = []
    for slot, start, end in zip(grid.slots, grid.start_ticks, grid.end_ticks, strict=True):
        if end <= starts[0] or start >= releases[-1]:
            continue
        sounding = [(voice, pc) for lo, hi, voice, pc in upper if lo < end and start < hi]
        missing = required_chord_pcs(slot) - {pc for _, pc in sounding}
        if not missing or not sounding:
            continue
        windows.append(_ChordWindow(
            end=end, first_bass=bisect_right(releases, start), last_bass=bisect_left(starts, end),
            missing=missing, upper_voices=len({voice for voice, _ in sounding}),
        ))
    return tuple(windows)


def chord_coverage_checker(
    *, grid: HarmonicGrid, fixed: list[Note], onsets: list[Fraction], durations: list[Fraction],
) -> Callable[[int, int, list[int]], bool]:
    """Check finished slots using the same required tones and mono exemption as the checker."""
    starts = tuple(map(time_ticks, onsets))
    releases = tuple(start + time_ticks(duration)
                     for start, duration in zip(starts, durations, strict=True))
    windows = _coverage_windows(grid=grid, fixed=fixed, starts=starts, releases=releases)
    ends = tuple(window.end for window in windows)

    def complete(first: int, stop: int, pitches: list[int]) -> bool:
        start = starts[0 if stop == len(starts) else max(0, stop - 3)]
        lo = bisect_right(ends, start)
        hi = bisect_right(ends, releases[stop - 1])
        for window in windows[lo:hi]:
            left = max(first, window.first_bass)
            right = min(stop, window.last_bass)
            if left >= right and window.upper_voices < 2:
                continue
            sounding = {pitch % _PITCH_CLASSES for pitch in pitches[left - first:right - first]} if left < right else set()
            if not window.missing.issubset(sounding):
                return False
        return True

    return complete
