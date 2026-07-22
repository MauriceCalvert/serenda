"""Solo-episode SPIN family: SPIN, PAD-SPIN, scaffold (bwv1054_grammar.md S3/S7).

Every figure queries the grid at each onset (sub-bar slots) and emits natural
positions spelled per slot; the LH stays sparse (roots off the RH grid) in
SPIN and pedals in PAD-SPIN. Contours vary by the planner-drawn variant (V001);
dissonances are entered and left by step. The axis/chain/crest/dialogue figures
live in figures_episode.py (M008 split); both import the shared `_members` helper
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


# The plateau/standing texture (PAD): the WITNESS's annexation motor -- the RH
# recites the triad in octave oscillations (one chord tone per sub-cell, a static
# pitch class PER MOMENT = oblique against the walking 1-2-3-2 bass) while the LH
# carries that walk. An RH spin over a moving bass correlates step-for-step and
# littered the piece with parallel 12ths; the octave recite is both safer and
# truer (bwv1054_grammar.md S6: the plateau IS head-motor texture). Reciting ONE
# tone for a whole plateau droned literally, though (#0158), so the recited tone
# arpeggiates the triad across the plateau -- see the sub-cell constants below.
_PAD_WALKS: tuple[tuple[int, ...], ...] = cell_rows("pad_walks")

# The PAD reciting arpeggio tiles each half-bar as _PAD_SUBCELLS sub-cells of
# _PAD_SUBCELL_SIXTEENTHS sixteenths; each sub-cell octave-alternates one of the
# triad's _PAD_ARPEGGIO_TONES members (root/third/fifth) and the member steps on
# per sub-cell and per half-bar. Two copies per sub-cell -- never three -- is
# what keeps a static-harmony plateau off the literal_repeat hard gate while
# staying the witness's reciting octave-oscillation motor (#0158).
_PAD_ARPEGGIO_TONES: int = 3
_PAD_SUBCELLS: int = 2
_PAD_SUBCELL_SIXTEENTHS: int = 4
assert _PAD_SUBCELLS * _PAD_SUBCELL_SIXTEENTHS == int(HALF / S16), (
    "the PAD sub-cells must tile exactly one half-bar of sixteenths; "
    f"got {_PAD_SUBCELLS}*{_PAD_SUBCELL_SIXTEENTHS} != {int(HALF / S16)}"
)


def spin_bar(notes: list[Note], *, frame: Frame, bar_index: int, variant: int,
             pedal_lh: bool) -> None:
    """SPIN (travel): RH spins, LH sparse roots. PAD (plateau/standing): RH
    recites the triad in octave oscillations, arpeggiated across the plateau so
    it never literally loops (#0158); LH walks the pedal."""
    onset: Fraction = bar_onset(frame=frame, bar_index=bar_index)
    for h, half in enumerate((Fraction(0), HALF)):
        slot: HarmonicSlot = slot_of(frame=frame, onset=onset + half)
        broot: int = root_pos(frame=frame, slot=slot, target_midi=LH_SOLO_TARGET)
        if pedal_lh:
            # PAD plateau: the witness's reciting octave-oscillation motor, but
            # ARPEGGIATING the chord across the plateau rather than droning ONE
            # tone. Each half-bar is two 4-sixteenth sub-cells; each sub-cell
            # octave-alternates a SINGLE chord tone (a static pitch class per
            # moment -- still oblique against the walking bass, no parallel
            # 12ths), and the recited tone steps through the triad members per
            # sub-cell and per half-bar. So no (pitch,duration) cell survives
            # three literal copies: the old single-tone recite droned an octave
            # dyad for whole plateaus (the literal_repeat x16/x24 ruts, #0158);
            # the arpeggiated recite keeps the plateau alive and loops never.
            members: tuple[int, ...] = _members(frame=frame, slot=slot,
                                                target=RH_SOLO_TARGET)
            half_index: int = 2 * bar_index + h
            for sub in range(_PAD_SUBCELLS):
                # A strictly monotonic per-sub-cell index over the whole
                # plateau: the recited tone advances one triad member and the
                # octave phase flips EVERY sub-cell, so no two adjacent
                # sub-cells are identical (the half-bar boundary otherwise
                # repeats a member and reforms a period-2 rut, #0158).
                cell_index: int = _PAD_SUBCELLS * half_index + sub
                tone: int = members[cell_index % _PAD_ARPEGGIO_TONES]
                low: int = octave_below(frame=frame, pos=tone, voice=RH)
                pair: tuple[int, int] = (
                    (tone, low) if cell_index % 2 == 0 else (low, tone)
                )
                for i in range(_PAD_SUBCELL_SIXTEENTHS):
                    emit(notes, frame=frame, voice=RH,
                         onset=onset + half
                         + (sub * _PAD_SUBCELL_SIXTEENTHS + i) * S16,
                         dur=S16, pos=pair[i % 2])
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
