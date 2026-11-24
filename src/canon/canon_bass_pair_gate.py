"""Local and complete counterpoint checks for the accompanied canon bass."""

from bisect import bisect_left, bisect_right
from collections.abc import Callable
from fractions import Fraction
from functools import lru_cache

from checker.piece_checker_applicator import verticals_for_pair
from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from checker.piece_checker_chromatic import _check_cross_relations
from checker.piece_checker_parallel_seconds import parallel_seconds
from checker.piece_checker_parallels import find_pair_parallels
from common.constants import CANON_SIMILAR_RUN_LIMIT
from common.domain import HarmonicGrid, Note
from theory.grid_harmony import slot_at
from theory.metre import bar_length as bar_length_for

def _bass_pair_clean(*, line: list[Note], bass: list[Note], voice: int,
                     grid: HarmonicGrid, metre: tuple[int, int]) -> bool:
    if find_pair_parallels(a_notes=line, b_notes=bass):
        return False
    if find_pair_beat_octaves(a_notes=line, b_notes=bass, metre=metre):
        return False
    if find_pair_metric_parallels(a_notes=line, b_notes=bass, metre=metre):
        return False
    if parallel_seconds(line + bass):
        return False
    if _check_cross_relations({line[0].voice: line, voice: bass}, grid, metre):
        return False
    verticals = verticals_for_pair(va=line[0].voice, vb=voice, a_notes=line, b_notes=bass)
    run = 0
    for previous, now in zip(verticals, verticals[1:]):
        if now.nb.pitch > previous.na.pitch or now.na.pitch < previous.nb.pitch:
            return False
        up = now.na.pitch - previous.na.pitch
        down = now.nb.pitch - previous.nb.pitch
        run = run + 1 if up * down > 0 else 0
        if run > CANON_SIMILAR_RUN_LIMIT:
            return False
    if any(item.nb.pitch > item.na.pitch for item in verticals):
        return False
    return True


def bass_pair_checker(
    *, line: list[Note], onsets: list[Fraction], durations: list[Fraction],
    voice: int, grid: HarmonicGrid, metre: tuple[int, int],
) -> Callable[[list[Note], int], bool]:
    """Precompute pitch-independent pair windows and reuse identical realised seams."""
    attacks = {note.onset for note in line}
    common = sorted(attacks.intersection(onsets))
    releases = [onset + duration for onset, duration in zip(onsets, durations, strict=True)]
    lookback = bar_length_for(metre=metre)

    @lru_cache(maxsize=None)
    def window(stop: int) -> tuple[int, list[Note]]:
        if stop == len(onsets):
            return 0, line
        changed = onsets[max(0, stop - 3)]
        start = max(Fraction(0), slot_at(grid=grid, onset=changed).start - lookback)
        prior = bisect_left(common, changed)
        if prior:
            start = min(start, common[prior - 1])
        end = slot_at(grid=grid, onset=onsets[stop - 1]).end
        tail = [note for note in line if note.onset < end and note.onset + note.duration > start]
        following = next((note for note in line if note.onset >= end), None)
        if following is not None:
            tail.append(following)
        return bisect_right(releases, start), tail

    @lru_cache(maxsize=4096)
    def evaluate(stop: int, bass: tuple[Note, ...]) -> bool:
        _, fixed = window(stop)
        return not fixed or _bass_pair_clean(
            line=fixed, bass=list(bass), voice=voice, grid=grid, metre=metre)

    def check(bass: list[Note], stop: int) -> bool:
        first, _ = window(stop)
        return evaluate(stop, tuple(bass[max(0, first - (stop - len(bass))):]))

    return check
