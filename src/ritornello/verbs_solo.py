"""Solo-episode verbs: SPIN, PAD-SPIN, scaffold, leap-cascade, axis engine,
scale-chain, crest close, dialogue link (bwv1054_grammar.md S3/S5/S7).

Every verb queries the grid at each onset (sub-bar slots) and emits natural
positions spelled per slot; the LH stays sparse (roots off the RH grid) in
SPIN, pedals in PAD-SPIN, and answers in DIALOGUE. Contours vary by the
planner-drawn variant (V001); dissonances are entered and left by step.
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from ritornello.states import (
    Frame, HALF, LH, LH_COMPASS, LH_SOLO_TARGET, QUARTER, RH, RH_SOLO_TARGET,
    S8, S16, bar_onset, chord_steps, emit, octave_below, root_pos, slot_of,
)
from ritornello.tables import cell_row, cell_rows

# Vocabulary tables live in data/ritornello/cells.yaml (A003); the rationale
# for each contour is documented there with the data.
_SPIN_SHAPES: tuple[tuple[int, ...], ...] = cell_rows("spin_shapes")
_SCAFFOLD: tuple[int, ...] = cell_row("scaffold")
_AXIS_CELL: tuple[int, ...] = cell_row("axis_cell")
_AXIS_CELL_2: tuple[int, ...] = cell_row("axis_cell_2")
_CHAIN_CELLS: tuple[tuple[int, ...], ...] = cell_rows("chain_cells")


def _members(*, frame: Frame, slot: HarmonicSlot, target: int,
             count: int = 4) -> tuple[int, ...]:
    return chord_steps(frame=frame, slot=slot,
                       from_pos=root_pos(frame=frame, slot=slot,
                                         target_midi=target),
                       count=count, step=1)


def spin_half(notes: list[Note], *, frame: Frame, onset: Fraction,
              variant: int, target: int = RH_SOLO_TARGET) -> None:
    """One half-bar of episode travel: the F7 chord-spin by default; under
    the SCALAR idiom (the wired Idiom axis, bwv1054_genre.md S1) every other
    half becomes a genuine scale sweep between the chord's outer members --
    the passaggi surface that makes two seeds audibly different pieces."""
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    members: tuple[int, ...] = _members(frame=frame, slot=slot, target=target)
    if frame.seg.params.scalar_bias and variant % 2 == 1:
        span: int = members[3] - members[0]
        down: bool = variant % 4 == 1
        run: tuple[int, ...] = tuple(
            members[3] - i if down else members[0] + i for i in range(8)
        )
        for i, pos in enumerate(run):
            capped: int = max(pos, members[3] - span) if down else min(pos, members[0] + span + 1)
            emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
                 pos=capped)
        return
    shape: tuple[int, ...] = _SPIN_SHAPES[variant % len(_SPIN_SHAPES)]
    for i, m in enumerate(shape):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=members[m])


# The plateau/standing texture (PAD): the WITNESS's annexation motor -- the
# RH recites ONE chord tone in octave alternation (static pitch class =
# oblique against anything) while the LH carries the animated 1-2-3-2 walk.
# An RH spin over a moving bass correlates step-for-step and littered the
# piece with parallel 12ths; the reciting swap is both safer and truer
# (bwv1054_grammar.md S6: the plateau IS head-motor texture).
_PAD_WALKS: tuple[tuple[int, ...], ...] = cell_rows("pad_walks")


def spin_bar(notes: list[Note], *, frame: Frame, bar_index: int, variant: int,
             pedal_lh: bool) -> None:
    """SPIN (travel): RH spins, LH sparse roots. PAD (plateau/standing):
    RH reciting octave-alternation on the chord third, LH walking pedal."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    for h, half in enumerate((Fraction(0), HALF)):
        slot: HarmonicSlot = slot_of(frame=frame, onset=onset + half)
        broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET)
        if pedal_lh:
            third: int = chord_steps(frame=frame, slot=slot,
                                     from_pos=root_pos(frame=frame, slot=slot,
                                                       target_midi=RH_SOLO_TARGET),
                                     count=2, step=1)[1]
            low: int = octave_below(frame=frame, pos=third, voice=RH)
            recite: tuple[int, int] = (third, low) if (bar_index + h) % 2 == 0 else (low, third)
            for i in range(8):
                emit(notes, frame=frame, voice=RH, onset=onset + half + i * S16,
                     dur=S16, pos=recite[i % 2])
            walk: tuple[int, ...] = _PAD_WALKS[(bar_index + h) % len(_PAD_WALKS)]
            for i, off in enumerate(walk):
                emit(notes, frame=frame, voice=LH,
                     onset=onset + half + i * S8, dur=S8, pos=broot + off)
            continue
        spin_half(notes, frame=frame, onset=onset + half, variant=variant + 1)
        emit(notes, frame=frame, voice=LH, onset=onset + half, dur=QUARTER,
             pos=broot)


def scaffold_bar(notes: list[Note], *, frame: Frame, bar_index: int) -> None:
    """F5: the head-diminution solo entry -- rising triadic scaffold."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    members: tuple[int, ...] = _members(frame=frame, slot=slot,
                                        target=RH_SOLO_TARGET - 7, count=5)
    for i, m in enumerate(_SCAFFOLD):
        emit(notes, frame=frame, voice=RH, onset=onset + i * S16, dur=S16,
             pos=members[m])
    for i, m in enumerate(_SCAFFOLD):
        emit(notes, frame=frame, voice=RH, onset=onset + HALF + i * S16,
             dur=S16, pos=members[m])
    broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET)
    emit(notes, frame=frame, voice=LH, onset=onset, dur=QUARTER, pos=broot)
    emit(notes, frame=frame, voice=LH, onset=onset + HALF, dur=QUARTER,
         pos=broot)


def axis_bar(notes: list[Note], *, frame: Frame, bar_index: int,
             descent: int) -> None:
    """F9: the B-section axis-oscillation motor; the axis (and its peak)
    sit `descent` diatonic steps below the segment's opening axis."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    axis: int = root_pos(frame=frame, slot=slot,
                         target_midi=RH_SOLO_TARGET) - descent
    for half, cell in ((Fraction(0), _AXIS_CELL), (HALF, _AXIS_CELL_2)):
        for i, off in enumerate(cell):
            emit(notes, frame=frame, voice=RH,
                 onset=onset + half + i * S16, dur=S16, pos=axis + off)
    # LH: per-half roots with an octave re-strike -- static pitch class per
    # half (oblique against the cell restarts; a stepping quarter walk makes
    # parallel 12ths with the axis).
    for half in (Fraction(0), HALF):
        hslot: HarmonicSlot = slot_of(frame=frame, onset=onset + half)
        broot: int = root_pos(frame=frame, slot=hslot,
                              target_midi=LH_SOLO_TARGET)
        emit(notes, frame=frame, voice=LH, onset=onset + half, dur=QUARTER,
             pos=broot)
        emit(notes, frame=frame, voice=LH, onset=onset + half + QUARTER,
             dur=QUARTER,
             pos=octave_below(frame=frame, pos=broot, voice=LH))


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
