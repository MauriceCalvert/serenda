"""Audible pitch-and-hold admission for the walk under an ornamented tune."""

from collections.abc import Callable
from fractions import Fraction

from checker.repetition_scan import hard_loop_bars, literal_runs
from common.domain import HarmonicGrid
from theory.grid_harmony import spell_line
from theory.metre import bar_length
from weave.weave_note import Placed

_SPELL_LOOKAHEAD = 2


def ornament_repeat_gate(*, history: list[Placed], onsets: tuple[Fraction, ...], sounds: tuple[bool, ...],
                         midi: Callable[[int], int], grid: HarmonicGrid,
                         metre: tuple[int, int]) -> Callable[[list[int]], bool]:
    """Drop silent positions, use the resulting held durations, and check the sounded history."""
    bars = bar_length(metre=metre)
    audible = tuple(i for i, sounds_here in enumerate(sounds) if sounds_here)
    earlier, later = [note.onset for note in history], [onsets[i] for i in audible]
    starts = earlier + later
    holds = [end - start for start, end in zip(starts, starts[1:] + [onsets[-1]])]
    bar_indices = [int(start // bars) for start in starts]

    def admits(positions: list[int]) -> bool:
        # A slot's incidental raise can read its next raw note. Melodic minor can
        # then read that next note's raise, so only judge pitches that have both.
        complete = len(positions) == len(onsets)
        settled = len(positions) if complete else len(positions) - _SPELL_LOOKAHEAD
        attacks = [i for i in audible if i < settled]
        if not attacks:
            return True
        spelled = spell_line(midis=[midi(level) for level in positions], onsets=list(onsets[:len(positions)]), grid=grid)
        pitches = [note.pitch for note in history] + [spelled[i] for i in attacks]
        for start, end, period in literal_runs(symbols=list(zip(pitches, holds)), bl=bars, hard=True):
            if end <= len(history):
                continue
            distinct = len(set(pitches[start:start + period]))
            if bar_indices[end - 1] - bar_indices[start] + 1 >= hard_loop_bars(distinct_pitches=distinct):
                return False
        return True

    return admits
