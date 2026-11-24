"""Local and complete counterpoint checks for the accompanied canon bass."""

from fractions import Fraction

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


def _pair_window(
    *, line: list[Note], bass: list[Note], grid: HarmonicGrid, metre: tuple[int, int],
) -> tuple[list[Note], list[Note]]:
    """Retain the active seam, including the previous common attacks."""
    changed = bass[max(0, len(bass) - 3)].onset
    slot = slot_at(grid=grid, onset=changed)
    lookback = bar_length_for(metre=metre)
    start = max(Fraction(0), slot.start - lookback)
    attacks = {note.onset for note in line}
    shared = [note.onset for note in bass if note.onset < changed and note.onset in attacks]
    if shared:
        start = min(start, shared[-1])
    stop = slot_at(grid=grid, onset=bass[-1].onset).end
    tail = [note for note in line if note.onset < stop and note.onset + note.duration > start]
    following = next((note for note in line if note.onset >= stop), None)
    if following is not None:
        tail.append(following)
    return tail, [note for note in bass if note.onset + note.duration > start]


def check_bass_pair(
    *, line: list[Note], bass: list[Note], voice: int, grid: HarmonicGrid,
    metre: tuple[int, int], complete: bool,
) -> bool:
    """Check a growing seam and certify the entire pair on the last attack."""
    if not complete:
        line, bass = _pair_window(line=line, bass=bass, grid=grid, metre=metre)
    return not line or _bass_pair_clean(line=line, bass=bass, voice=voice, grid=grid, metre=metre)
