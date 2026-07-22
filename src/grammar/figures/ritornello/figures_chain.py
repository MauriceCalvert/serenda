"""The Fortspinnung chain figures: the drum motor, the chain tip, the cascade.

M bar (RECITE): the RH hammers ONE chord tone -- the station chord's third,
which is the 7th of the coming applied dominant -- as the keyboard's octave
alternation; the LH sweeps a rising octave scale from the station root (the
tutti bass motor), then the applied-dominant answer (cell D) hands the chain
forward. The motor pitch steps down one degree per bar because each station
sits a fifth lower -- the grammar's audible chain trace. Cascade (C): 1-beat
returning cells chained down by step with one register reset, converging on
the dominant joint (bwv1054_grammar.md S2/S3).
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, HALF, LH, LH_COMPASS, LH_TUTTI_TARGET, QUARTER, RH, RH_COMPASS,
    S8, S16, bar_onset, chord_steps, emit, octave_below, root_pos, slot_of,
)
from grammar.tables import cell_rows

_RH_MOTOR_TARGET: int = 76   # the drum sits high (witness: A5 region)
# The returning cell (data/grammars/ritornello/cells.yaml, shared with figures_walkup).
_CELLS: tuple[tuple[int, ...], ...] = cell_rows("returning_cells")
_CELLS_PER_BAR: int = 4
_RESET_STEPS: int = 3        # the register reset: down a diatonic 4th


def motor_bar(notes: list[Note], *, frame: Frame, bar_index: int,
              invert: bool = False) -> None:
    """One chain leg: motor half then dominant-answer half. `invert` is
    the R5 re-elaboration draw (bwv1054_genre.md S4): the drum starts on
    the LOW octave and the bass answer takes the other permutation, so a
    home-key tail return is never note-identical to R1."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    station: HarmonicSlot = slot_of(frame=frame, onset=onset)
    applied: HarmonicSlot = slot_of(frame=frame, onset=onset + HALF)
    members: tuple[int, ...] = chord_steps(
        frame=frame, slot=station,
        from_pos=root_pos(frame=frame, slot=station, target_midi=_RH_MOTOR_TARGET),
        count=2, step=1,
    )
    motor: int = members[1]   # the station third = the chain's melody note
    low: int = octave_below(frame=frame, pos=motor, voice=RH)
    pair: tuple[int, int] = (low, motor) if invert else (motor, low)
    for i in range(8):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=pair[i % 2])
    sweep_root: int = root_pos(frame=frame, slot=station,
                               target_midi=LH_TUTTI_TARGET)
    for i in range(8):
        emit(notes, frame=frame, voice=LH, onset=onset + i * S16, dur=S16,
             pos=sweep_root + i)
    answer: tuple[int, ...] = chord_steps(
        frame=frame, slot=applied, from_pos=motor, count=4, step=-1,
    )
    shape: tuple[int, ...] = answer + tuple(reversed(answer))
    for i, p in enumerate(shape):
        emit(notes, frame=frame, voice=RH, onset=onset + HALF + i * S16,
             dur=S16, pos=p)
    # The applied-dominant ANSWER in the bass: an ascending arpeggio in 8ths
    # (the witness's own device) -- contrary to the RH's descent half, and it
    # breaks the octave-sweep window the plagiarism gate would otherwise
    # match (a uniform root-octave pattern reproduces the witness's bass
    # interval string exactly; the arpeggio does not).
    a_root: int = root_pos(frame=frame, slot=applied,
                           target_midi=LH_TUTTI_TARGET)
    members_up: tuple[int, ...] = chord_steps(frame=frame, slot=applied,
                                              from_pos=a_root, count=4, step=1)
    # Permuted (root, fifth, third, octave): still the applied-dominant
    # answer, but never the witness's own linear bass ascent.
    order: tuple[int, ...] = (0, 1, 3, 2) if invert else (0, 2, 1, 3)
    for i, k in enumerate(order):
        emit(notes, frame=frame, voice=LH, onset=onset + HALF + i * S8, dur=S8,
             pos=members_up[k])


def tip_bar(notes: list[Note], *, frame: Frame, bar_index: int,
            invert: bool = False) -> None:
    """The chain's third bar: tonic motor half, then the vi -> V tip quarters
    that hand the chain into the cascade."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    tonic: HarmonicSlot = slot_of(frame=frame, onset=onset)
    members: tuple[int, ...] = chord_steps(
        frame=frame, slot=tonic,
        from_pos=root_pos(frame=frame, slot=tonic, target_midi=_RH_MOTOR_TARGET),
        count=2, step=1,
    )
    motor: int = members[1]
    low: int = octave_below(frame=frame, pos=motor, voice=RH)
    pair: tuple[int, int] = (low, motor) if invert else (motor, low)
    for i in range(8):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=pair[i % 2])
    sweep_root: int = root_pos(frame=frame, slot=tonic, target_midi=LH_TUTTI_TARGET)
    for i in range(8):
        emit(notes, frame=frame, voice=LH, onset=onset + i * S16, dur=S16,
             pos=sweep_root + i)
    for j, beat in enumerate((HALF, HALF + QUARTER)):
        slot: HarmonicSlot = slot_of(frame=frame, onset=onset + beat)
        third: int = chord_steps(frame=frame, slot=slot, from_pos=motor - 1 - j,
                                 count=1, step=-1)[0]
        emit(notes, frame=frame, voice=RH, onset=onset + beat, dur=QUARTER,
             pos=third)
        emit(notes, frame=frame, voice=LH, onset=onset + beat, dur=QUARTER,
             pos=root_pos(frame=frame, slot=slot, target_midi=LH_TUTTI_TARGET))


def cascade_bars(notes: list[Note], *, frame: Frame, first_bar_index: int,
                 bars: int, start_offset: int = 0,
                 variant_shift: int = 0) -> None:
    """The returning-cell cascade: anchors step down each cell, one register
    reset, converging on the held dominant joint in the final half-bar."""
    onset0: Fraction = bar_onset(frame=frame, bar_index=first_bar_index)
    top: HarmonicSlot = slot_of(frame=frame, onset=onset0)
    # Anchor on the third above the root region: a root-anchored first cell
    # opens root-over-root with the LH (parallel-octave seams). Octave-drop
    # when the cell top (anchor+2) would overflow the compass.
    anchor: int = root_pos(frame=frame, slot=top,
                           target_midi=_RH_MOTOR_TARGET + 2) + 2
    if frame.pos_midi(anchor + 2) > RH_COMPASS[1]:
        anchor -= 7
    anchor += start_offset
    total_cells: int = bars * _CELLS_PER_BAR - 2   # last half-bar converges
    for c in range(total_cells):
        if c == _CELLS_PER_BAR + 1:
            anchor -= _RESET_STEPS - 1   # the downward-4th register reset
            # (regular 1-step descent + 2 extra = the witness's dropped 4th)
        cell_onset: Fraction = onset0 + c * QUARTER
        # Alternate the cell form per link: a uniform chain of one form is
        # the witness's own cascade string (plagiarism gate, leak B/D).
        cell: tuple[int, ...] = _CELLS[(frame.seg.params.cell_variant
                                        + variant_shift + c) % len(_CELLS)]
        for i, off in enumerate(cell):
            emit(notes, frame=frame, voice=RH, onset=cell_onset + i * S16,
                 dur=S16, pos=anchor - c + off)
    joint: Fraction = onset0 + total_cells * QUARTER
    slot: HarmonicSlot = slot_of(frame=frame, onset=joint)
    landing: int = chord_steps(frame=frame, slot=slot,
                               from_pos=anchor - total_cells, count=1, step=-1)[0]
    emit(notes, frame=frame, voice=RH, onset=joint, dur=QUARTER, pos=landing)
    emit(notes, frame=frame, voice=RH, onset=joint + QUARTER, dur=QUARTER,
         pos=landing)
    _cascade_lh(notes, frame=frame, onset0=onset0, bars=bars)


def _cascade_lh(notes: list[Note], *, frame: Frame, onset0: Fraction,
                bars: int) -> None:
    """The cascade's LH bass: per-half roots with an octave-hop, and a contrary
    entry at the opening seam (split from cascade_bars for M008)."""
    for b in range(bars):
        b_onset: Fraction = onset0 + b
        for half in (Fraction(0), HALF):
            hslot: HarmonicSlot = slot_of(frame=frame, onset=b_onset + half)
            broot: int = root_pos(frame=frame, slot=hslot,
                                  target_midi=LH_TUTTI_TARGET)
            if b == 0 and half == 0:
                # Contrary entry (as the chain cell): a cascade opening with
                # both voices leaping up makes parallel 12ths at the seam.
                broot = octave_below(frame=frame, pos=broot, voice=LH)
            emit(notes, frame=frame, voice=LH, onset=b_onset + half, dur=S8,
                 pos=broot)
            low_ok: bool = frame.pos_midi(broot - 7) >= LH_COMPASS[0]
            emit(notes, frame=frame, voice=LH, onset=b_onset + half + S8,
                 dur=S8, pos=broot - 7 if low_ok else broot + 7)
            emit(notes, frame=frame, voice=LH, onset=b_onset + half + QUARTER,
                 dur=QUARTER, pos=broot)
