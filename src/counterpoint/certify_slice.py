"""Certify a realised two-voice SLICE against the D3 episode standard.

certify.py measures the WHOLE pair's invertibility at the canonical anchor;
this generalises that realise-and-check seam to an ARBITRARY two-line window
at an arbitrary transposition/register, so the episode construct-and-select
layer can certify a developed fragment on the compose hot path (design
counterpoint_solver_legal_set.md S15). A deterministic check over concrete
pitches -- realise the two lines through theory.harmony.realise_statement_voices
and judge with the SAME authority certify uses (checker.piece_checker.check_piece),
keeping the octave-invariant hard kinds plus the two-voice-strict exposed second
over a sustain (checker.piece_checker_exposed_sustain, finding 0313 -- cadence-scoped
at the PIECE level since 2026-08-23, but a hard fault at these context-free two-voice
gates regardless). No CP-SAT, no search: a verification the selection layer calls per
candidate.

Two S15 deferrals are explicit, not silent: the slice's local spelling frame
(the leading-tone warrant on a transposed non-tonic landing) -- this realises in
ONE key, exactly as certify does; and voice_crossing -- deferred to the episode
integration (S15 step 2), which owns the span/body context the crossing check
needs.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from common.domain import Note

from common.constants_piece import SUBJECT_CLASS_HARD_KINDS, TWO_VOICE_HARD_ERROR_KINDS
from checker.piece_checker_exposed_sustain import exposed_second_over_sustain
from checker.piece_checker_faults import PieceFault

# The stricter SUBJECT-class bar (S4): `slice_faults` / `is_clean` (the abstract-anchor
# class check) keep it; the episode SEAT gate below does NOT (S18). One definition now in
# common.constants_piece (was hand-kept here). (voice_crossing: S15 step 2.)
_HARD_KINDS: tuple[str, ...] = SUBJECT_CLASS_HARD_KINDS

# The episode SEAT gate is the PIECE's own error standard, NOT the stricter subject gate
# (design S18): a candidate is refused iff it would be a check_piece ERROR in the finished
# piece. This is the fix that unblocked S15 step 3. Now the shared two-voice piece standard
# (common.constants_piece.TWO_VOICE_HARD_ERROR_KINDS) -- the SAME set the DCP gates use,
# defined once: PIECE_ERROR_KINDS minus the kinds a bare pair cannot own.
_SEAT_HARD_KINDS: tuple[str, ...] = TWO_VOICE_HARD_ERROR_KINDS

# One line for realise_statement_voices: (degrees, durations, pitch_levels, anchor_octave).
SliceVoice = tuple[list[int], list[Fraction], list[int], int]


def slice_faults(
    voices: list[SliceVoice],
    key: str,
    metre: tuple[int, int],
) -> list[PieceFault]:
    """The D3-hard faults in the realised slice; empty iff the slice is clean. REGISTER-FREE: the slice is laid at
    its voices' own anchor octaves, so every voice is bounded by the MIDI range (the checker holds no default
    instrument, nvoice_parts.md S10.6 item 159); a slice at a real seat is judged by `seat_faults`, which takes the
    scoring's ranges."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    notes: list[Note] = realise_statement_voices(voices=voices, key=key, metre=metre)
    unbounded: dict[int, tuple[int, int]] = dict.fromkeys({n.voice for n in notes}, FULL_MIDI_RANGE)
    faults: list[PieceFault] = [
        f for f in check_piece(notes=notes, metre=metre, voice_ranges=unbounded, pairs=PAIR_DEFAULT)
        if f.kind in _HARD_KINDS
    ]
    faults.extend(exposed_second_over_sustain(notes=notes, metre=metre))
    return faults


def is_clean(
    voices: list[SliceVoice],
    key: str,
    metre: tuple[int, int],
) -> bool:
    """True iff the realised slice carries no D3-hard fault."""
    return not slice_faults(voices=voices, key=key, metre=metre)


def seat_faults(
    voices: list[SliceVoice],
    key: str,
    metre: tuple[int, int],
    voice_ranges: dict[int, tuple[int, int]],
) -> list[PieceFault]:
    """The faults that disqualify an episode seat AT ITS SEATED REGISTER (design S16.1/S18):
    every check_piece fault whose kind is a PIECE ERROR relevant to a two-voice slice
    (`_SEAT_HARD_KINDS`), judged on the concrete MIDI with the voices' actual compasses. Empty
    iff the seat is deployable BY THE PIECE'S OWN STANDARD -- so the certified deployment neither
    seats an ear-rejected clash (parallel / masked_resolution / exposed_second_over_sustain /
    range / literal_repeat) nor is refused for a fault the finished piece merely
    warns on (an off-cadence unprepared_dissonance, an exposed_second). This is the integration
    gate S15(A) deferred, now aligned to the piece (S18); the stricter subject standard stays in
    `slice_faults`. `exposed_second_over_sustain` and `masked_resolution` are in _SEAT_HARD_KINDS
    via TWO_VOICE_CADENCE_SCOPED_HARD_KINDS (they left PIECE_ERROR_KINDS when the piece-level
    severity became cadence-scoped, 2026-08-23, but stay hard at this context-free gate);
    check_piece emits them regardless of severity, so no separate call is needed."""
    from checker.pair_scope import PAIR_DEFAULT
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    notes: list[Note] = realise_statement_voices(voices=voices, key=key, metre=metre)
    return [
        f for f in check_piece(notes=notes, metre=metre, voice_ranges=voice_ranges, pairs=PAIR_DEFAULT)
        if f.kind in _SEAT_HARD_KINDS
    ]
