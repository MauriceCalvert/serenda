"""Which chord tones a bar's figure rotates through -- the #0404/#0415 chord-statement
preference, split out of `spun_cell` under the M008 size law.

`rotation_anchors` chooses the anchors; this decides WHICH of the candidates it keeps. The two are
apart only because `spun_cell` is at its statement cap, exactly as `counterpoint.stretto_tail`
lives apart from `_entry_bars` for the same reason. `_cell_positions` and `_sounding_pc` are read
from `spun_cell` rather than re-derived: a rotation that judged a statement by a reconstruction of
the realiser would be measuring something the piece does not play (A007).
"""
from common.constants import LEAP_OR_STEP_SEMITONES
from common.domain import GestureCell, HarmonicSlot
from realizer.spun_cell import _cell_positions, _sounding_pc
from register.skeleton import PosMidi

_MAX_ROTATION_ANCHORS: int = 3
# The rotation's reason for existing: two distinct chord tones so consecutive
# statements do not restate one pitch (#0415's literal loop). Never traded away.
_MIN_ROTATION_ANCHORS: int = 2


def _statement_states_its_chord(
    *, cell: GestureCell, anchor: int, pos_midi: PosMidi, slot: HarmonicSlot,
) -> bool:
    """True iff every note this statement reaches AND leaves by a real LEAP is a chord tone of
    *slot* -- the #0404 chord-statement test, applied where the choice actually is
    (operator ruling 2026-09-22).

    Bach's rule over the 96 preludes the quality table is mined from: a note approached and quitted
    by a skip is a chord tone 14160/15021 = 0.943 octave-blind (15662/16585 = 0.944 counting
    octaves -- the target does not move), while a note walked into and out of by step is free at
    0.678. Ours, within a statement, was 0.616.

    An OCTAVE is not a leap here: it lands on the same pitch class, so it is the same note higher,
    not a skip to a new harmonic place. Counting it made the whole test degenerate -- a figure of
    octave snaps stated its chord trivially over every chord.

    Only INTERIOR notes are judged. A statement's first and last note are bounded by the
    NEIGHBOURING statement, which is this rotation's business rather than the cell's; measured
    separately at 0.848, much nearer Bach, and not what this reads. Positions come from
    `_cell_positions` and pitches from the caller's own `pos_midi`, so this judges exactly what
    will sound -- not a reconstruction of it.
    """
    positions: list[int] = _cell_positions(
        intervals=cell.intervals, anchor_pos=anchor, onsets=list(cell.durations))
    midis: list[int] = [pos_midi(pos) for pos in positions]
    for i in range(1, len(midis) - 1):
        into: int = midis[i] - midis[i - 1]
        out_of: int = midis[i + 1] - midis[i]
        if into % 12 == 0 or out_of % 12 == 0:    # lawcheck: L028 semitones folded by the octave
            continue
        if abs(into) <= LEAP_OR_STEP_SEMITONES or abs(out_of) <= LEAP_OR_STEP_SEMITONES:
            continue
        if _sounding_pc(natural_midi=midis[i], slot=slot) not in slot.chord_pcs:
            return False
    return True


def kept_anchors(
    *, nearest: list[int], cell: GestureCell, pos_midi: PosMidi, slot: HarmonicSlot,
) -> list[int]:
    """The anchors this bar rotates through: the nearest to the seated root, DROPPING those from
    which the cell cannot state its chord -- but never below `_MIN_ROTATION_ANCHORS`
    (#0404/#0415, operator ruling 2026-09-22).

    **It has to DROP, not merely order.** `spin_bar_figure` cycles through every anchor it is
    given, so an unclean anchor left in the list still sounds; and `rotation_anchors` sorts the
    result ascending to keep the rising broken chord, which discards any ordering this returns.
    Preferring without removing was measured to change nothing at all -- seven of eight seeds
    byte-identical, and the within-statement chord-tone share unmoved to three decimals.

    **A choice among chord tones the rotation was already free to make, never a re-fit of the
    cell.** No note of the cell is touched, so the 2026-07-13 route stays refused.

    **The floor is the point.** The rotation exists so consecutive statements open on DIFFERENT
    chord tones rather than restating one pitch, which the checker reads as a literal loop
    (#0415). So a clean set is taken only when it still holds `_MIN_ROTATION_ANCHORS`; below that
    the nearest anchors stand, unclean ones included, and the bar states its chord less well
    rather than looping. Measured over four pieces: two clean anchors are available in 23 of 38
    rotations, one in 12, none in 3 -- so the floor binds on roughly a third of them, by design.

    It is applied HERE and not at the cell draw, which is where the ruling first put it, because a
    whole-piece filter must hold on every chord: demanding 42 of 42 where Bach is 0.943 threw out
    a genuine arpeggio for failing ONE window in forty-two, while octave-snap and neighbour cells
    passed vacuously, having no leap-bounded note to judge. Per statement the same criterion
    simply states the chord on the 41 and not on the 42nd.
    """
    clean: list[int] = [
        p for p in nearest
        if _statement_states_its_chord(cell=cell, anchor=p, pos_midi=pos_midi, slot=slot)
    ]
    if len(clean) >= _MIN_ROTATION_ANCHORS:
        return clean[:_MAX_ROTATION_ANCHORS]
    return nearest[:_MAX_ROTATION_ANCHORS]
