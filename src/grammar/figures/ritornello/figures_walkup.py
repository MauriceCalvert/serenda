"""The F1 walk-up figure: the universal branch joint (bwv1054_grammar.md S2).

Two returning cells chained down a step, then the scale sweep launching the
register while the bass walks 4-1-5 and HOLDS the dominant from beat 3 -- the
joint every later surgery cuts at. hold_only is R2's truncation: two cells,
then the halt on the held dominant (the carrier-swap window).
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, HALF, LH, LH_TUTTI_TARGET, QUARTER, RH, RH_TUTTI_TARGET, S16,
    bar_onset, chord_steps, emit, root_pos, slot_of,
)
from grammar.tables import cell_rows

# The returning cell (data/grammars/ritornello/cells.yaml, shared with figures_chain).
_CELLS: tuple[tuple[int, ...], ...] = cell_rows("returning_cells")


def walkup_bar(notes: list[Note], *, frame: Frame, bar_index: int,
               hold_only: bool) -> None:
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    first: HarmonicSlot = slot_of(frame=frame, onset=onset)
    anchor: int = root_pos(frame=frame, slot=first,
                           target_midi=RH_TUTTI_TARGET - 5) + 2
    cell: tuple[int, ...] = _CELLS[frame.seg.params.cell_variant % len(_CELLS)]
    for c in range(2):
        for i, off in enumerate(cell):
            emit(notes, frame=frame, voice=RH,
                 onset=onset + c * QUARTER + i * S16, dur=S16,
                 pos=anchor - c + off)
    dom: HarmonicSlot = slot_of(frame=frame, onset=onset + HALF)
    if hold_only:
        third: int = chord_steps(frame=frame, slot=dom, from_pos=anchor,
                                 count=1, step=1)[0]
        emit(notes, frame=frame, voice=RH, onset=onset + HALF, dur=HALF,
             pos=third)
        for at, slot in ((Fraction(0), first), (QUARTER, first), (HALF, dom)):
            dur: Fraction = HALF if at == HALF else QUARTER
            emit(notes, frame=frame, voice=LH, onset=onset + at, dur=dur,
                 pos=root_pos(frame=frame, slot=slot, target_midi=LH_TUTTI_TARGET))
        return
    sweep_end: int = root_pos(frame=frame, slot=dom,
                              target_midi=RH_TUTTI_TARGET + 7)
    for i in range(8):
        emit(notes, frame=frame, voice=RH, onset=onset + HALF + i * S16,
             dur=S16, pos=sweep_end - 7 + i)
    for at in (Fraction(0), QUARTER, HALF, HALF + QUARTER):
        slot: HarmonicSlot = slot_of(frame=frame, onset=onset + at)
        emit(notes, frame=frame, voice=LH, onset=onset + at, dur=QUARTER,
             pos=root_pos(frame=frame, slot=slot, target_midi=LH_TUTTI_TARGET))
