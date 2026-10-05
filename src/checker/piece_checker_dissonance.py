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
from theory.metre_beats import beat_onsets_in_range, next_strong_beat_onset

from checker.piece_checker_consonance import chord_context_consonant
from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import (
    _is_pedal_index,
    _sounding_index_walk,
    _sounding_walk,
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
    verticals: list[tuple[Fraction, int, int]] = _strong_verticals(
        a_notes=a_notes, b_notes=b_notes, metre=metre)
    # Every OTHER voice's sounding note at each strong beat, walked once per voice (no rescan).
    offsets: list[Fraction] = [t for t, _ia, _ib in verticals]
    others: list[list[Note | None]] = [
        _sounding_walk(vnotes=wn, positions=offsets) for wn in (other_voices or {}).values()]
    for k, (t, ia, ib) in enumerate(verticals):
        na, nb = a_notes[ia], b_notes[ib]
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
        other_pitches: list[int] = [s.pitch for s in (walk[k] for walk in others) if s is not None]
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
        lower_notes, lower_idx = (a_notes, ia) if na.pitch <= nb.pitch else (b_notes, ib)
        if _is_pedal_index(vnotes=lower_notes, idx=lower_idx, bl=bl):
            continue
        # Arpeggiated tritone: a dominant-seventh / diminished chord tone the
        # ear hears as harmony, not a non-chord dissonance needing melodic
        # treatment (real Bach arpeggiates the dominant seventh, BWV785). Narrow
        # to the tritone -- a leapt-around SECOND or SEVENTH stays flagged.
        if iv == _TRITONE_CLASS and (
            _is_arpeggiated(vnotes=a_notes, idx=ia) or _is_arpeggiated(vnotes=b_notes, idx=ib)
        ):
            continue
        if (_justified_index(vnotes=a_notes, idx=ia, position=t, metre=metre)
                or _justified_index(vnotes=b_notes, idx=ib, position=t, metre=metre)):
            continue
        faults.append(PieceFault(
            kind="unprepared_dissonance",
            onset=t,
            voices=(va, vb),
            detail=(
                f"{midi(na.pitch)} against {midi(nb.pitch)} ({iv} semitones apart) "
                f"on a strong beat with neither voice prepared (R015: step-approach "
                f"and step-leave, or suspension resolving down by step before the next "
                f"strong beat)"
            ),
        ))
    return faults


def _strong_verticals(
    a_notes: list[Note], b_notes: list[Note], metre: tuple[int, int],
) -> list[tuple[Fraction, int, int]]:
    """Every STRONG beat at which both voices sound, with the index of each voice's sounding
    note -- struck there or HELD across it.

    R015 used to read only the offsets where some voice attacks (`_pair_vertical_indices`), so a
    dissonance held through an accent with nothing struck on it was never judged, although it is
    the vertical the ear hears on that beat and the subject solver's own law judges it on every
    strong cell (`counterpoint.law_dissonance`). A certified pair held a fourth through BOTH
    strong beats of a bar that way (`prize_C_11_00`, refused by blind Bob 2026-09-23; W7).
    Every strong beat is a beat onset, so this is a superset of the old reading."""
    if not a_notes or not b_notes:
        return []
    start: Fraction = min(a_notes[0].onset, b_notes[0].onset)
    end: Fraction = max(n.onset + n.duration for n in (a_notes[-1], b_notes[-1]))
    strong: list[Fraction] = [t for t in beat_onsets_in_range(start=start, end=end, metre=metre)
                              if is_strong_beat_onset(onset=t, metre=metre)]
    a_at: list[int | None] = _sounding_index_walk(vnotes=a_notes, positions=strong)
    b_at: list[int | None] = _sounding_index_walk(vnotes=b_notes, positions=strong)
    return [(t, ia, ib) for t, ia, ib in zip(strong, a_at, b_at)
            if ia is not None and ib is not None]


def _is_arpeggiated(vnotes: list[Note], idx: int) -> bool:
    """True if this voice LEAPS into AND out of its note at *idx* over
    contiguous neighbours -- an arpeggiation, so the note is a chord tone
    (chords are outlined by leap; non-chord tones are approached or left by
    step). Used only to spare an arpeggiated tritone (a chord tone)."""
    if idx == 0 or idx + 1 >= len(vnotes):
        return False
    prv: Note = vnotes[idx - 1]
    cur: Note = vnotes[idx]
    nxt: Note = vnotes[idx + 1]
    if prv.onset + prv.duration != cur.onset or nxt.onset != cur.onset + cur.duration:
        return False
    leapt_in: bool = abs(cur.pitch - prv.pitch) > PIECE_STEP_MAX_SEMITONES
    leapt_out: bool = abs(nxt.pitch - cur.pitch) > PIECE_STEP_MAX_SEMITONES
    return leapt_in and leapt_out


def _justified_index(
    vnotes: list[Note], idx: int, position: Fraction, metre: tuple[int, int],
) -> bool:
    """True if this voice's note at *idx*, the one sounding at *position*, legitimises the
    dissonance.

    The treatment R015 tests for is a downward-step RESOLUTION (or a
    step-both-sides passing tone). Three legitimate shapes:
    - suspension: the note SUSTAINS into *position* (attacked earlier) and
      resolves DOWNWARD by step to a contiguous successor BEFORE the next strong
      beat. Bach's suspension resolves before the next accent in all 53 of the
      inventions' and duetti's two-voice suspensions, and none of his held
      dissonances is still sounding at the next strong beat (0 of 111,
      `data/mined/{inventions,duetti}/held_dissonance.yaml`). Without the bound a
      fourth held through BOTH strong beats of a bar was justified by a step three
      beats later (the certified pair `prize_C_11_00`, refused by blind Bob,
      2026-09-23). The destination is NOT gated: 6 of Bach's 53 land on another
      dissonance (a chain);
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
    cur: Note = vnotes[idx]
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    contiguous_next: bool = (
        nxt is not None and nxt.onset == cur.onset + cur.duration
    )
    if not contiguous_next:
        return False

    resolves_down_by_step: bool = 0 < (cur.pitch - nxt.pitch) <= PIECE_STEP_MAX_SEMITONES
    if cur.onset < position:
        # Suspension: sustained in, must resolve down by step before the next accent.
        return resolves_down_by_step and nxt.onset < next_strong_beat_onset(position, metre)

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


# The pair predicate under its PUBLIC name (design_fortspinnung.md S8.5.5: FRAGEN's pair law applies the checker's own
# predicate while composing, L017); the same function, the private name kept for its existing callers.
check_pair_dissonance = _check_pair_dissonance
