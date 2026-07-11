"""Solo-episode SPIN family: SPIN, PAD-SPIN, scaffold (bwv1054_grammar.md S3/S7).

Every verb queries the grid at each onset (sub-bar slots) and emits natural
positions spelled per slot; the LH stays sparse (roots off the RH grid) in
SPIN and pedals in PAD-SPIN. Contours vary by the planner-drawn variant (V001);
dissonances are entered and left by step. The axis/chain/crest/dialogue verbs
live in verbs_episode.py (M008 split); both import the shared `_members` helper
and `_SPIN_SHAPES` from here.
"""

from fractions import Fraction

from common.domain import HarmonicSlot, Note
from grammar.emit import (
    Frame, HALF, LH, LH_SOLO_TARGET, QUARTER, RH, RH_SOLO_TARGET,
    S8, S16, bar_onset, chord_steps, emit, octave_below, root_pos, slot_of,
)
from grammar.tables import cell_row, cell_rows

# Vocabulary tables live in data/grammars/ritornello/cells.yaml (A003); the rationale
# for each contour is documented there with the data.
_SPIN_SHAPES: tuple[tuple[int, ...], ...] = cell_rows("spin_shapes")
_SCAFFOLD: tuple[int, ...] = cell_row("scaffold")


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
