"""Solo-episode B-span family: axis engine, scale-chain, crest close,
dialogue link (bwv1054_grammar.md S3/S5/S7). Split from figures_solo.py (M008);
the shared `_members` helper and `_SPIN_SHAPES` come from there.

Every figure queries the grid at each onset (sub-bar slots) and emits natural
positions spelled per slot; the LH answers in DIALOGUE and stays oblique
against the RH cells. Contours vary by the planner-drawn variant (V001).
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, HALF, LH, LH_COMPASS, LH_SOLO_TARGET, QUARTER, RH, RH_SOLO_TARGET,
    S16, bar_onset, emit, octave_below, root_pos, slot_of,
)
from grammar.tables import cell_row, cell_rows
from grammar.figures.ritornello.suspension import emit_suspension, plan_suspension
from grammar.figures.ritornello.figures_solo import _SPIN_SHAPES, _members

_AXIS_CELL: tuple[int, ...] = cell_row("axis_cell")
_AXIS_CELL_2: tuple[int, ...] = cell_row("axis_cell_2")
# The bar as one 16-slot diatonic contour (half 1 then half 2): the suspension
# variant splices a held preparation over a contiguous slot window of it.
_AXIS_16: tuple[int, ...] = _AXIS_CELL + _AXIS_CELL_2
_CHAIN_CELLS: tuple[tuple[int, ...], ...] = cell_rows("chain_cells")
# [prep_slot16, hold16, resolve_dur16] for the beat-3 suspension (cells.yaml).
_SUSPENSION: tuple[int, ...] = cell_row("suspension_timing")


def _axis_lh(notes: list[Note], *, frame: Frame, onset: Fraction) -> None:
    """Per-half roots with an octave re-strike -- static pitch class per half
    (oblique against the cell restarts; a stepping quarter walk makes parallel
    12ths with the axis). The beat-3 root is the suspension's dissonant bass."""
    for half in (Fraction(0), HALF):
        hslot: HarmonicSlot = slot_of(frame=frame, onset=onset + half)
        broot: int = root_pos(frame=frame, slot=hslot, target_midi=LH_SOLO_TARGET)
        emit(notes, frame=frame, voice=LH, onset=onset + half, dur=QUARTER,
             pos=broot)
        emit(notes, frame=frame, voice=LH, onset=onset + half + QUARTER,
             dur=QUARTER, pos=octave_below(frame=frame, pos=broot, voice=LH))


def axis_bar(notes: list[Note], *, frame: Frame, bar_index: int,
             descent: int, suspend: bool = False) -> None:
    """F9: the B-span axis-oscillation motor; the axis (and its peak) sit
    `descent` diatonic steps below the segment's opening axis. `suspend` grafts
    the inner-strand beat-3 suspension chain (finding #0145) where the half-bar
    harmony changes -- a held dotted-8th preparation resolving down by step."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    axis: int = root_pos(frame=frame, slot=slot,
                         target_midi=RH_SOLO_TARGET) - descent
    _axis_lh(notes, frame=frame, onset=onset)
    prep_slot, hold16, resolve16 = _SUSPENSION
    sus: tuple[int, int] | None = plan_suspension(
        frame=frame, prep_onset=onset + prep_slot * S16,
        accent_onset=onset + HALF, target=RH_SOLO_TARGET) if suspend else None
    if sus is None:
        for i, off in enumerate(_AXIS_16):
            emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
                 pos=axis + off)
        return
    first_cont: int = prep_slot + hold16 + resolve16
    for i, off in enumerate(_AXIS_16):
        if prep_slot <= i < first_cont:
            continue
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=axis + off)
    emit_suspension(notes, frame=frame, prep_onset=onset + prep_slot * S16,
                    hold16=hold16, resolve_dur16=resolve16,
                    prep_pos=sus[0], resolve_pos=sus[1])


def chain_cell_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """F11: the fifths scale-chain retransition cell, 2 beats per harmony."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    for h, half in enumerate((Fraction(0), HALF)):
        slot: HarmonicSlot = slot_of(frame=frame, onset=onset + half)
        members: tuple[int, ...] = _members(frame=frame, slot=slot,
                                            target=RH_SOLO_TARGET)
        base: int = members[2]
        cell: tuple[int, ...] = _CHAIN_CELLS[(bar_index + h) % len(_CHAIN_CELLS)]
        for i, off in enumerate(cell):
            emit(notes, frame=frame, voice=RH, onset=onset + half + i * S16,
                 dur=S16, pos=base - 3 + off)
        broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET)
        if h == 0:
            # Every chain bar's downbeat root takes the LOW octave (the
            # octave-hop walk): the cell restarts leap upward bar to bar, and
            # a bass leaping with them makes parallel 12ths at every barline.
            broot = octave_below(frame=frame, pos=broot, voice=LH)
        emit(notes, frame=frame, voice=LH, onset=onset + half, dur=QUARTER,
             pos=broot)
        # Second quarter walks to a chord tone -- third or fifth by bar
        # parity, so a repeated two-chord stretch neither drones an octave
        # pair (operator, 2026-07-09) nor loops literally (repetition gate).
        step_up: int = 2 if bar_index % 2 == 0 else 4
        emit(notes, frame=frame, voice=LH, onset=onset + half + QUARTER,
             dur=QUARTER, pos=broot + step_up)


def crest_close_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """Wave-crest approach onto a held dominant: 1-beat arpeggio cells whose
    start migrates up while the crest holds; the LH assembles the dominant."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    # Six members climb ~1.5 octaves: anchor low so the last crest stays in
    # compass for every station key (a root at the anchor's octave +19
    # semitones must clear the ceiling).
    members: tuple[int, ...] = _members(frame=frame, slot=slot,
                                        target=RH_SOLO_TARGET - 10, count=6)
    for c in range(4):
        cell: tuple[int, ...] = (members[c], members[c + 1], members[c + 2],
                                 members[c + 2])
        for i, p in enumerate(cell):
            emit(notes, frame=frame, voice=RH, onset=onset + c * QUARTER + i * S16,
                 dur=S16, pos=p)
    # LH root a clear octave region below the crest cells (Bob's bar-22
    # unison collision), ENTERING on the upper octave then dropping: the
    # chain-cell seam into the crest plunges in the RH, so the bass must not
    # plunge with it (parallel octaves at the E3 seam).
    broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET - 8)
    upper: int = broot + 7 if frame.pos_midi(broot + 7) <= LH_COMPASS[1] else broot
    emit(notes, frame=frame, voice=LH, onset=onset, dur=HALF, pos=upper)
    emit(notes, frame=frame, voice=LH, onset=onset + HALF, dur=HALF, pos=broot)


def dialogue_bar(notes: list[Note], *, frame: Frame, bar_index: int,
                 variant: int) -> None:
    """The B3 rung link: RH states the applied-dominant cell, LH answers it
    (carrier swap) in the second half."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    rh_members: tuple[int, ...] = _members(frame=frame, slot=slot,
                                           target=RH_SOLO_TARGET)
    lh_members: tuple[int, ...] = _members(frame=frame, slot=slot,
                                           target=LH_SOLO_TARGET)
    shape: tuple[int, ...] = _SPIN_SHAPES[variant % len(_SPIN_SHAPES)]
    for i, m in enumerate(shape):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=rh_members[m])
    # Held on the THIRD: the coming hammer opens on the new root, and a held
    # root here would approach it in octaves over the LH answer.
    emit(notes, frame=frame, voice=RH, onset=onset + HALF, dur=HALF,
         pos=rh_members[1])
    for i, m in enumerate(shape):
        emit(notes, frame=frame, voice=LH, onset=onset + HALF + i * S16,
             dur=S16, pos=lh_members[m])
    emit(notes, frame=frame, voice=LH, onset=onset, dur=QUARTER,
         pos=lh_members[0])
