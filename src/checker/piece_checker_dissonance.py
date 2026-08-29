"""R015 unprepared strong-beat dissonance for the piece checker.

A strong-beat vertical dissonance is a fault unless a voice treats it
(accented passing/neighbour or a suspension resolving down by step). Split
out of piece_checker (M008); re-exported from checker.piece_checker.
"""

from fractions import Fraction

from common.constants import (
    PIECE_STEP_MAX_SEMITONES,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import Note
from theory.metre import bar_length, is_strong_beat_onset

from checker.piece_checker_consonance import chord_context_consonant
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import (
    _is_pedal_at,
    _note_index_at,
    _note_sounding_at,
    _pair_common_offsets,
)

# The tritone is the ONE dissonant interval class that is also a genuine chord
# tone -- the defining interval of the dominant-seventh and diminished chords.
# A tritone arpeggiated (leapt into AND out of) is that chord tone, not a
# non-chord dissonance; seconds/sevenths leapt around stay flagged.
_TRITONE_CLASS: int = 6


def _check_strong_beat_dissonance(
    by_voice: dict[int, list[Note]],
    metre: tuple[int, int],
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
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
                retrieved_spans=retrieved_spans,
                other_voices={w: by_voice[w] for w in voices if w != va and w != vb},
            ))
    return faults


def _check_pair_dissonance(
    va: int,
    vb: int,
    a_notes: list[Note],
    b_notes: list[Note],
    metre: tuple[int, int],
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    other_voices: dict[int, list[Note]] | None = None,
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
        # Verbatim retrieved-gesture INTERIOR: both members attacked inside the same
        # retrieved cadence span. The gesture is real Bach seated by ONE rigid whole-
        # gesture transpose, so no internal vertical can be a seating collision -- the
        # dissonance is Bach's own spacing (a running final's dominant root over its
        # own seventh, BWV606: G5/F3 a compound 9th), not a generator-chosen unprepared
        # clash. R015 polices GENERATED dissonance; keep it at the SEAM (where a member's
        # onset precedes the span, failing this test) and across all generated body,
        # but skip the transplant's own interior (corpus: 3-5% of Bach's finals open on
        # a strong-beat 2nd/9th; measured 2026-08-23).
        if (
            _in_spans(t, retrieved_spans)
            and _in_spans(na.onset, retrieved_spans)
            and _in_spans(nb.onset, retrieved_spans)
        ):
            continue
        iv: int = abs(na.pitch - nb.pitch) % 12
        # Chord-context consonance (R2.6(a), #0100): a bare consonance always passes; a
        # fourth passes only when a THIRD voice sounds a third below its lower member (a 6/3
        # triad). Two-voice byte-identical -- an empty other_voices leaves a fourth flagged.
        others: dict[int, list[Note]] = other_voices or {}
        other_pitches: list[int] = [
            sounding.pitch for wn in others.values()
            for sounding in (_note_sounding_at(vnotes=wn, position=t),) if sounding is not None
        ]
        if chord_context_consonant(
            iv_class=iv, lower_pitch=min(na.pitch, nb.pitch), other_pitches=other_pitches,
        ):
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
        # Arpeggiated tritone: a dominant-seventh / diminished chord tone the
        # ear hears as harmony, not a non-chord dissonance needing melodic
        # treatment (real Bach arpeggiates the dominant seventh, BWV785). Narrow
        # to the tritone -- a leapt-around SECOND or SEVENTH stays flagged.
        if iv == _TRITONE_CLASS and (
            _is_arpeggiated(vnotes=a_notes, position=t)
            or _is_arpeggiated(vnotes=b_notes, position=t)
        ):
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
                f"{midi(na.pitch)} against {midi(nb.pitch)} ({iv} semitones apart) "
                f"on a strong beat with neither voice prepared (R015: step-approach "
                f"and step-leave, or suspension resolving down by step)"
            ),
        ))
    return faults


def _is_arpeggiated(vnotes: list[Note], position: Fraction) -> bool:
    """True if this voice LEAPS into AND out of its note at *position* over
    contiguous neighbours -- an arpeggiation, so the note is a chord tone
    (chords are outlined by leap; non-chord tones are approached or left by
    step). Used only to spare an arpeggiated tritone (a chord tone)."""
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None or idx == 0 or idx + 1 >= len(vnotes):
        return False
    prv: Note = vnotes[idx - 1]
    cur: Note = vnotes[idx]
    nxt: Note = vnotes[idx + 1]
    if prv.onset + prv.duration != cur.onset or nxt.onset != cur.onset + cur.duration:
        return False
    leapt_in: bool = abs(cur.pitch - prv.pitch) > PIECE_STEP_MAX_SEMITONES
    leapt_out: bool = abs(nxt.pitch - cur.pitch) > PIECE_STEP_MAX_SEMITONES
    return leapt_in and leapt_out


def _dissonance_justified(
    vnotes: list[Note],
    position: Fraction,
) -> bool:
    """True if this voice's note at *position* legitimises the dissonance.

    The treatment R015 tests for is a downward-step RESOLUTION (or a
    step-both-sides passing tone). Three legitimate shapes:
    - suspension: the note SUSTAINS into *position* (attacked earlier) and
      resolves DOWNWARD by step to a contiguous successor;
    - appoggiatura / accented resolving dissonance: the note ATTACKS at
      *position* and resolves DOWN by step to a contiguous successor,
      whatever its approach. This is the figure the former rule missed --
      real Bach leaps into an accented 7th and resolves it down by step
      (BWV781, 9/8); the old rule demanded a step APPROACH and flagged it.
      The resolution may itself continue a dissonance chain, so no
      consonance gate is applied to the destination (Bach chains
      appoggiaturas);
    - accented passing/neighbour: the note ATTACKS at *position*, approached
      by step from a contiguous predecessor and left by step (either
      direction) -- the ascending passing tone included.

    A dissonance leapt into and LEFT BY LEAP (piece 9 arpeggio), or one that
    merely lets an unrelated voice step (a bass moving up under a fourth
    whose upper member leaps away), is still unjustified -- the falsifying
    cases the checker keeps rejecting.
    """
    idx: int | None = _note_index_at(vnotes=vnotes, position=position)
    if idx is None:
        return False
    cur: Note = vnotes[idx]
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    contiguous_next: bool = (
        nxt is not None and nxt.onset == cur.onset + cur.duration
    )
    if not contiguous_next:
        return False

    resolves_down_by_step: bool = 0 < (cur.pitch - nxt.pitch) <= PIECE_STEP_MAX_SEMITONES
    if cur.onset < position:
        # Suspension: sustained in, must resolve down by step, no exception.
        return resolves_down_by_step

    # Attacked here. A downward step resolves it (appoggiatura / accented
    # dissonance); otherwise it is only an accented passing/neighbour tone
    # when ALSO approached by step from a contiguous predecessor.
    if resolves_down_by_step:
        return True
    prv: Note | None = vnotes[idx - 1] if idx > 0 else None
    contiguous_prev: bool = (
        prv is not None and prv.onset + prv.duration == cur.onset
    )
    if not contiguous_prev:
        return False
    approached_by_step: bool = 0 < abs(cur.pitch - prv.pitch) <= PIECE_STEP_MAX_SEMITONES
    left_by_step: bool = 0 < abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES
    return approached_by_step and left_by_step
