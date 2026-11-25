"""A spun cell restated in a ONE-BEAT rhythm pattern (planner.figure_rhythm_sections). Beat by beat across its
statement, the cell keeps as many of its notes as the pattern has values and plays them in the pattern's rhythm.
The notes it lets go are the most dispensable INNER ones of the beat: a passing tone (a step in and a step out)
before a note reached or left by a leap, the later first. The beat's first note (its attack and anchor) and its
last (the link into the next beat, often the cell's closing leap) always stay, so the contour's shape points and
the seam between statements survive and only the rhythm changes.

Dropping the notes that missed the pattern's ONSETS instead (the first draft) let go of the closing leap note on
every running-into-an-eighth pattern, and the next beat's anchor then repeated the held pitch across the beat
(praeludium C/4099 bars 11-12: C5 C5, F5 F5, E5 E5).

A cell can CARRY a pattern only where its statement fills whole beats, every beat opens on a note, and every
beat holds at least the pattern's number of notes (`beat_rhythm_kept` returns None otherwise). Pure (A005)."""
from fractions import Fraction

from common.domain import GestureCell

_STEP: int = 1   # a diatonic move of at most a step is not a leap


def beat_rhythm_kept(*, cell: GestureCell, pattern: tuple[Fraction, ...], beat: Fraction) -> "list[int] | None":
    """The indices of *cell*'s notes kept under *pattern* (one beat of note values), or None where it cannot
    carry it."""
    span: Fraction = sum(cell.durations, Fraction(0))
    beats: Fraction = span / beat   # lawcheck: L028 whole-note statement over the whole-note beat, one unit
    if beats.denominator != 1:
        return None
    onsets: list[Fraction] = [sum(cell.durations[:k], Fraction(0)) for k in range(len(cell.durations))]
    kept: list[int] = []
    for b in range(beats.numerator):
        group = [k for k, o in enumerate(onsets) if b * beat <= o < (b + 1) * beat]
        if not group or onsets[group[0]] != b * beat or len(group) < len(pattern):
            return None
        kept.extend(_reduced(cell=cell, group=group, keep=len(pattern)))
    return kept


def _reduced(*, cell: GestureCell, group: list[int], keep: int) -> list[int]:
    """*group*'s notes less its most dispensable inner ones, down to *keep* (at least its first and last)."""
    if keep == 1:
        return group[:1]
    inner = group[1:-1]
    leaps = {k: (abs(cell.intervals[k - 1]) > _STEP) + (abs(cell.intervals[k]) > _STEP) for k in inner}
    drop = set(sorted(inner, key=lambda k: (leaps[k], -k))[:len(group) - keep])
    return [k for k in group if k not in drop]


def beat_rhythm_cell(*, cell: GestureCell, kept: list[int], pattern: tuple[Fraction, ...]) -> GestureCell:
    """*cell* restated on its *kept* notes (`beat_rhythm_kept`) in *pattern*'s rhythm, beat after beat, the
    intervals summed across every dropped note."""
    assert kept and kept[0] == 0 and kept == sorted(set(kept)) and len(kept) % len(pattern) == 0, (  # lawcheck: L028 note counts, one unit
        f"kept notes {kept} must open on the cell's first note, ascend, and fill whole beats of {len(pattern)}")
    pitches: list[int] = [sum(cell.intervals[:k]) for k in range(len(cell.durations))]
    return GestureCell(
        intervals=tuple(pitches[b] - pitches[a] for a, b in zip(kept, kept[1:])),
        durations=tuple(pattern) * (len(kept) // len(pattern)))  # lawcheck: L028 a note count over a note count: beats
