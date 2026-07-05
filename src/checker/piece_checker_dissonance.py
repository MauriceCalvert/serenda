"""R015 unprepared strong-beat dissonance for the piece checker.

A strong-beat vertical dissonance is a fault unless a voice treats it
(accented passing/neighbour or a suspension resolving down by step). Split
out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from fractions import Fraction

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_STEP_MAX_SEMITONES,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import Note
from theory.metre import bar_length, is_strong_beat_onset

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_timeline import (
    _is_pedal_at,
    _note_index_at,
    _note_sounding_at,
    _pair_common_offsets,
)


def _check_strong_beat_dissonance(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    voices: list[int] = sorted(by_voice.keys())
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_check_pair_dissonance(
                va=va,
                vb=vb,
                a_notes=by_voice[va],
                b_notes=by_voice[vb],
                metre=metre,
            ))
    return faults


def _check_pair_dissonance(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
    metre: tuple[int, int],
) -> list[PieceFault]:
    faults: list[PieceFault] = []
    bl: Fraction = bar_length(metre=metre)
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a_notes, b_notes=b_notes)
    for t in offsets:
        if not is_strong_beat_onset(onset=t, metre=metre):
            continue
        na: Note | None = _note_sounding_at(vnotes=a_notes, position=t)
        nb: Note | None = _note_sounding_at(vnotes=b_notes, position=t)
        assert na is not None and nb is not None, "common offset lost a note"
        iv: int = abs(na.pitch - nb.pitch) % 12
        if iv in PIECE_CONSONANT_SEMITONE_CLASSES:
            continue
        # Figuration gate: a dissonance is a structural vertical only when
        # both sounding notes carry harmonic weight. If either member is
        # briefer than an eighth (a passing/turn semiquaver merely coinciding
        # with the beat), the clash is melodic figuration the ear does not
        # hear as harmony, not an unprepared dissonance.
        if min(na.duration, nb.duration) < PIECE_VERTICAL_MIN_DURATION:
            continue
        # Pedal exemption (R015 as amended, v1_3_plan item 10):
        # dissonance over a pedal point is assessed among the voices
        # ABOVE the pedal; in two-voice texture the interval against
        # the pedal itself is exempt.
        lower_notes: list[Note] = a_notes if na.pitch <= nb.pitch else b_notes
        if _is_pedal_at(vnotes=lower_notes, position=t, bl=bl):
            continue
        ok: bool = (
            _dissonance_justified(vnotes=a_notes, position=t)
            or _dissonance_justified(vnotes=b_notes, position=t)
        )
        if ok:
            continue
        faults.append(PieceFault(
            kind="unprepared_dissonance",
            onset=t,
            voices=(va, vb),
            detail=(
                f"interval class {iv} ({na.pitch} vs {nb.pitch}) on a strong "
                f"beat with neither voice prepared (R015: step-approach and "
                f"step-leave, or suspension resolving down by step)"
            ),
        ))
    return faults


def _dissonance_justified(
    vnotes: list[Note],
    position: Fraction,
) -> bool:
    """True if this voice's note at *position* legitimises the dissonance.

    Two legitimate shapes (R015):
    - accented passing/neighbour: the note ATTACKS at *position*,
      approached by step from a contiguous predecessor, and leaves by
      step to a contiguous successor;
    - suspension: the note SUSTAINS into *position* (attacked earlier)
      and resolves DOWNWARD by step to a contiguous successor.
    """
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None:
        return False
    cur: Note = vnotes[idx]
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    contiguous_next: bool = (
        nxt is not None and nxt.onset == cur.onset + cur.duration
    )

    if cur.onset < position:
        # Suspension: must resolve down by step, no exception.
        if not contiguous_next:
            return False
        drop: int = cur.pitch - nxt.pitch
        return 0 < drop <= PIECE_STEP_MAX_SEMITONES

    # Attacked here: accented passing tone / appoggiatura by step.
    prv: Note | None = vnotes[idx - 1] if idx > 0 else None
    contiguous_prev: bool = (
        prv is not None and prv.onset + prv.duration == cur.onset
    )
    if not contiguous_prev or not contiguous_next:
        return False
    approached_by_step: bool = (
        0 < abs(cur.pitch - prv.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    left_by_step: bool = (
        0 < abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES
    )
    return approached_by_step and left_by_step
