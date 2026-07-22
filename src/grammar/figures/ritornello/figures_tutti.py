"""The tutti identity figures: HAMMER and TURN (bwv1054_grammar.md S2/S7).

The head pair is the genre's key-arrival certificate: three detached quarter
strikes whose RH tops unfold the local triad upward (the arpeggio-across-
attacks substitutes for vertical mass), LH root octave-alternated low, a
melodic beat-4 gap punctured by a two-16th stepwise anacrusis into degree 5;
then the turn bar answers stasis with 16ths on the degree-5 axis over the
animated tonic pedal. Fresh instances per params.cell_variant (V001); the
class contract (strike rhythm + triad unfold + gap + ignite) is fixed.
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, LH, LH_COMPASS, LH_TUTTI_TARGET, QUARTER, RH, RH_TUTTI_TARGET,
    S8, S16, bar_onset, chord_steps, emit, pos_of, root_pos, slot_of,
)
from grammar.tables import cell_row, cell_rows

# Anacrusis window: beats 4.5 and 4.75 (the gap is beat 4 itself).
_ANACRUSIS_1: Fraction = Fraction(7, 8)
_ANACRUSIS_2: Fraction = Fraction(15, 16)
# TURN contours + LH pedal walk live in data/grammars/ritornello/cells.yaml (A003);
# the contour rationale is documented there with the data.
_TURN_VARIANTS: tuple[tuple[int, ...], ...] = cell_rows("turn_variants")
_TURN_BASS: tuple[int, ...] = cell_row("turn_bass")


def _lh_octave_pair(*, frame: Frame, slot: HarmonicSlot) -> tuple[int, int]:
    """(high, low) LH root positions an octave apart, both in compass."""
    hi: int = root_pos(frame=frame, slot=slot, target_midi=LH_TUTTI_TARGET + 5)
    if frame.pos_midi(hi - 7) >= LH_COMPASS[0]:
        return hi, hi - 7
    return hi + 7, hi


def hammer_bar(notes: list[Note], *, frame: Frame, bar_index: int,
               inversion: int = 0, with_anacrusis: bool = True) -> None:
    """The hammer bar. inversion staggers the unfold's starting member
    (the R4 staircase variant); the anacrusis fires only when the next bar
    opens on the degree-5 axis (a TURN or the walk-up)."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    base: int = root_pos(frame=frame, slot=slot, target_midi=RH_TUTTI_TARGET - 6,
                         tie_high=True)
    members: tuple[int, ...] = chord_steps(
        frame=frame, slot=slot, from_pos=base, count=3 + inversion, step=1,
    )
    tops: tuple[int, ...] = members[inversion:inversion + 3]
    lh_hi, lh_lo = _lh_octave_pair(frame=frame, slot=slot)
    lh_pattern: tuple[int, int, int] = (lh_hi, lh_lo, lh_hi)
    for i in range(3):
        strike: Fraction = onset + i * QUARTER
        emit(notes, frame=frame, voice=RH, onset=strike, dur=QUARTER, pos=tops[i])
        emit(notes, frame=frame, voice=LH, onset=strike, dur=QUARTER,
             pos=lh_pattern[i])
    if not with_anacrusis:
        return
    octave: int = tops[0] // 7
    emit(notes, frame=frame, voice=RH, onset=onset + _ANACRUSIS_1, dur=S16,
         pos=pos_of(degree=3, octave=octave))
    emit(notes, frame=frame, voice=RH, onset=onset + _ANACRUSIS_2, dur=S16,
         pos=pos_of(degree=4, octave=octave))


def turn_bar(notes: list[Note], *, frame: Frame, bar_index: int,
             variant: int) -> None:
    """The turn bar: 16 RH sixteenths around the degree-5 axis over the
    1-2-3-2 pedal walk. The axis octave hugs the tutti anchor."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    axis: int = root_pos(frame=frame, slot=slot, target_midi=RH_TUTTI_TARGET - 2) + 4
    contour: tuple[int, ...] = _TURN_VARIANTS[variant % len(_TURN_VARIANTS)]
    for i, off in enumerate(contour):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=axis + off)
    bass_root: int = root_pos(frame=frame, slot=slot, target_midi=LH_TUTTI_TARGET + 7)
    for i, off in enumerate(_TURN_BASS):
        emit(notes, frame=frame, voice=LH, onset=onset + i * S8, dur=S8,
             pos=bass_root + off)
