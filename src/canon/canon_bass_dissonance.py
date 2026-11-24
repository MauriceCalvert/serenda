"""Classify a bass note against the harmony it occupies and the sounding upper voices."""

from bisect import bisect_left, bisect_right
from fractions import Fraction

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import slot_at

UNRESOLVED = "unprepared or unresolved dissonance"
_OCTAVE = 12
_STEP = 2


def bass_overlap_kind(
    *, grid: HarmonicGrid, slot: HarmonicSlot, bass: list[Note],
    index: int, upper: list[Note],
) -> str:
    """Describe an outside tone, distinguishing chord membership from vertical clashes."""
    note = bass[index]
    start = max(note.onset, slot.start)
    end = min(note.onset + note.duration, slot.end)
    if not any(
        other.onset < end and start < other.onset + other.duration
        and abs(other.pitch - note.pitch) % _OCTAVE not in PIECE_CONSONANT_SEMITONE_CLASSES
        for other in upper
    ):
        return "vertically consonant non-chord tone"
    previous = bass[index - 1] if index else None
    following = bass[index + 1] if index + 1 < len(bass) else None
    if following is None or following.onset != note.onset + note.duration:
        return UNRESOLVED
    after = following.pitch - note.pitch
    landing = slot_at(grid=grid, onset=following.onset)
    if following.pitch % _OCTAVE not in landing.chord_pcs:
        return UNRESOLVED
    if after == 0 and landing.start > slot.start:
        return "anticipation"
    if not 0 < abs(after) <= _STEP:
        return UNRESOLVED
    previous_slot = bisect_left(grid.starts, slot.start) - 1
    if note.onset < slot.start and note.pitch % _OCTAVE in grid.slots[previous_slot].chord_pcs:
        return "prepared suspension" if after < 0 else "prepared retardation"
    if previous is None or previous.onset + previous.duration != note.onset:
        return UNRESOLVED
    before = note.pitch - previous.pitch
    prior = slot_at(grid=grid, onset=previous.onset)
    if not 0 < abs(before) <= _STEP or previous.pitch % _OCTAVE not in prior.chord_pcs:
        return UNRESOLVED
    if before * after > 0:
        return "passing tone"
    return "neighbour tone" if previous.pitch == following.pitch else UNRESOLVED


def bass_overlaps(
    *, grid: HarmonicGrid, bass: list[Note], upper: list[Note], indices: range,
) -> list[tuple[Fraction, int, str, str]]:
    """Classify each non-chord overlap in the requested part of a bass line."""
    return [
        (max(note.onset, slot.start), note.pitch, slot.numeral,
         bass_overlap_kind(grid=grid, slot=slot, bass=bass, index=index, upper=upper))
        for index in indices
        for note in (bass[index],)
        for slot in grid.slots[bisect_right(grid.starts, note.onset) - 1:
                               bisect_left(grid.starts, note.onset + note.duration)]
        if note.onset < slot.end and slot.start < note.onset + note.duration
        and note.pitch % _OCTAVE not in slot.chord_pcs
    ]
