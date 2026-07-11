"""B-section specials: the lament launch, the chromatic-lift bar, the interior
solo close (bwv1054_grammar.md S5/S6).

The lament fuses the orchestral one-quarter-per-bar bass into the LH root-low
+ broken-chord walk (the solo-minor accompaniment default); the lift bar walks
the LH down the prevailing dominant-7th to its root and LIFTS a semitone --
the raised natural is licensed by the slot, so the natural position spells
itself up (no explicit chromatic); the B5 close ascends the melodic minor to a
beat-3 tonic and relaunches in the same bar (interior arrivals keep moving).
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, HALF, LH, LH_SOLO_TARGET, QUARTER, RH, RH_SOLO_TARGET, S8, S16,
    bar_onset, chord_steps, emit, root_pos, slot_of,
)
from grammar.tables import cell_row

# The lament cell + relaunch run live in data/grammars/ritornello/cells.yaml (A003).
_LAMENT_CELL: tuple[int, ...] = cell_row("lament_cell")
_RELAUNCH: tuple[int, ...] = cell_row("relaunch")


def lament_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """One lament step: RH minor turn cell; LH root LOW on beat 1, then the
    broken-chord walk arpeggiating above it inside the bar."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    top: int = root_pos(frame=frame, slot=slot, target_midi=RH_SOLO_TARGET + 4)
    for i, off in enumerate(_LAMENT_CELL):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=top + off - 2)
    broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET - 8)
    emit(notes, frame=frame, voice=LH, onset=onset, dur=QUARTER, pos=broot)
    walk: tuple[int, ...] = chord_steps(frame=frame, slot=slot,
                                        from_pos=broot + 2, count=3, step=1)
    for i, p in enumerate((walk[0], walk[1], walk[2], walk[1], walk[0], walk[1])):
        emit(notes, frame=frame, voice=LH, onset=onset + QUARTER + i * S8,
             dur=S8, pos=p)


def lift_bar(notes: list[Note], *, frame: Frame, bar_index: int,
             variant: int) -> None:
    """The chromatic-lift bar: LH walks the dominant-7th down to its root in
    8ths and lifts by step into the next bar's first-inversion dominant; the
    raised member spells itself from the slot. RH spins above."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    members: tuple[int, ...] = chord_steps(
        frame=frame, slot=slot,
        from_pos=root_pos(frame=frame, slot=slot, target_midi=RH_SOLO_TARGET),
        count=4, step=1,
    )
    # The RH spin RISES overall (contrary to the LH walk down the chord) and
    # OPENS on the third -- never root-over-root at the pad->lift seam.
    for half in (Fraction(0), HALF):
        for i, m in enumerate((1, 0, 1, 2, 1, 3, 2, 3)):
            emit(notes, frame=frame, voice=RH, onset=onset + half + i * S16,
                 dur=S16, pos=members[m])
    walk_top: int = root_pos(frame=frame, slot=slot,
                             target_midi=LH_SOLO_TARGET + 7)
    descent: tuple[int, ...] = chord_steps(frame=frame, slot=slot,
                                           from_pos=walk_top, count=4, step=-1)
    for i, p in enumerate(descent):
        emit(notes, frame=frame, voice=LH, onset=onset + i * S8, dur=S8, pos=p)
    for i, p in enumerate((descent[3], descent[3] - 1, descent[3] - 1,
                           descent[3])):
        emit(notes, frame=frame, voice=LH, onset=onset + HALF + i * S8, dur=S8,
             pos=p)


def b5_close_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """The interior solo close: ascend the (melodic) minor to the beat-3
    tonic, then relaunch instantly -- covered punctuation, never a stop."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    dom: HarmonicSlot = slot_of(frame=frame, onset=onset)
    tonic_slot: HarmonicSlot = slot_of(frame=frame, onset=onset + HALF)
    top: int = root_pos(frame=frame, slot=tonic_slot,
                        target_midi=RH_SOLO_TARGET + 4)
    for i, off in enumerate((-4, -3, -2, -1, -4, -2, -1, 0)):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=top + off)
    emit(notes, frame=frame, voice=RH, onset=onset + HALF, dur=QUARTER, pos=top)
    for i, off in enumerate(_RELAUNCH):
        emit(notes, frame=frame, voice=RH,
             onset=onset + HALF + QUARTER + i * S16, dur=S16, pos=top + off)
    emit(notes, frame=frame, voice=LH, onset=onset, dur=HALF,
         pos=root_pos(frame=frame, slot=dom, target_midi=LH_SOLO_TARGET))
    emit(notes, frame=frame, voice=LH, onset=onset + HALF, dur=HALF,
         pos=root_pos(frame=frame, slot=tonic_slot, target_midi=LH_SOLO_TARGET))
