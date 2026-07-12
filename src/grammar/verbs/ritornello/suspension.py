"""Prepared-suspension vocabulary for the ritornello upper strand (finding #0145).

A genuine suspension is a chord-tone preparation HELD across a strong beat into
a dissonance against the changed harmony, resolving DOWN by step to a chord
tone (R015) -- not a re-struck dissonance. Bob's ranked-3 complaint was "motion
without ache": no held-over notes, so no true suspensions. This is the reusable
device the axis engine (B2) and the Epilog P/K cells graft onto their upper
strand.

Self-contained per bar: the preparation is struck on a weak sixteenth before the
accent and sustains across it; the caller suppresses the accent's own upper
attack so the held note stays monophonic. Timing (which sixteenth, how long the
hold) is data (cells.yaml `*_suspension`); the PITCHES are harmony-derived here
so the resolution always lands a diatonic step lower on a chord tone -- a
guarantee, not a hope. plan_suspension returns None when the harmony does not
change at the accent (no dissonance to prepare), so the caller renders normally.
"""

from fractions import Fraction

from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_STEP_MAX_SEMITONES,
)
from common.domain import HarmonicSlot, Note
from figuration.figuration_chromatic import _spell_chord_tone
from grammar.emit import (
    Frame, LH_SOLO_TARGET, RH, S16, chord_steps, emit, root_pos, slot_of,
)

# Chord members scanned around the register target for a resolution tone.
_MEMBER_SCAN: int = 4
_SEMITONES_PER_OCTAVE: int = 12


def _spelled(*, frame: Frame, onset: Fraction, pos: int) -> int:
    """The MIDI `emit` would sound for a natural position at `onset` -- the
    natural position spelled against that onset's slot (matches emit.emit)."""
    slot: HarmonicSlot = slot_of(frame=frame, onset=onset)
    return _spell_chord_tone(frame.pos_midi(pos), slot)


def _is_dissonant(*, upper: int, lower: int) -> bool:
    return (abs(upper - lower) % _SEMITONES_PER_OCTAVE
            not in PIECE_CONSONANT_SEMITONE_CLASSES)


def plan_suspension(*, frame: Frame, prep_onset: Fraction,
                    accent_onset: Fraction, target: int,
                    bass_pos: int | None = None) -> tuple[int, int] | None:
    """(prep_pos, resolve_pos) for a suspension across the strong beat at
    accent_onset, or None if the harmony does not change there.

    resolve_pos is a chord tone of the accent harmony near `target` (never the
    bass octave -- that would resolve onto a bare double); prep_pos is the
    diatonic step above it, whose SPELLED pitch is dissonant against the accent
    bass and a step above the resolution. Holding prep_pos across the accent and
    resolving to resolve_pos is therefore a prepared dissonance resolving DOWN by
    step (R015). `bass_pos` is the lower voice's ACTUAL position at the accent
    when it is not the chord root (the P cell's parallel-10th answer); it
    defaults to the root. Deterministic: chord_steps walks members in fixed
    order."""
    prep_slot: HarmonicSlot = slot_of(frame=frame, onset=prep_onset)
    accent_slot: HarmonicSlot = slot_of(frame=frame, onset=accent_onset)
    if (accent_slot.root_pc == prep_slot.root_pc
            and accent_slot.chord_pcs == prep_slot.chord_pcs):
        return None
    bass_at: int = bass_pos if bass_pos is not None else root_pos(
        frame=frame, slot=accent_slot, target_midi=LH_SOLO_TARGET)
    bass: int = _spelled(frame=frame, onset=accent_onset, pos=bass_at)
    members: tuple[int, ...] = chord_steps(
        frame=frame, slot=accent_slot,
        from_pos=root_pos(frame=frame, slot=accent_slot, target_midi=target),
        count=_MEMBER_SCAN, step=1)
    for m in members:
        res: int = _spelled(frame=frame, onset=accent_onset, pos=m)
        if (res - bass) % _SEMITONES_PER_OCTAVE == 0:
            continue                       # resolution would double the bass
        held: int = _spelled(frame=frame, onset=prep_onset, pos=m + 1)
        if 0 < held - res <= PIECE_STEP_MAX_SEMITONES and _is_dissonant(
                upper=held, lower=bass):
            return m + 1, m
    return None


def emit_suspension(notes: list[Note], *, frame: Frame, prep_onset: Fraction,
                    hold16: int, resolve_dur16: int, prep_pos: int,
                    resolve_pos: int, voice: int = RH) -> None:
    """Emit the held preparation (hold16 sixteenths, crossing the accent) then
    its contiguous downward-step resolution (resolve_dur16 sixteenths)."""
    assert hold16 >= 2, (
        f"suspension hold {hold16} < 2 sixteenths cannot cross the accent; a "
        f"note re-struck ON the beat is an appoggiatura, not a suspension"
    )
    assert resolve_pos < prep_pos, (
        f"suspension resolve_pos {resolve_pos} must lie below prep_pos "
        f"{prep_pos} (a suspension resolves DOWN)"
    )
    hold: Fraction = hold16 * S16
    emit(notes, frame=frame, voice=voice, onset=prep_onset, dur=hold, pos=prep_pos)
    emit(notes, frame=frame, voice=voice, onset=prep_onset + hold,
         dur=resolve_dur16 * S16, pos=resolve_pos)
