"""Certify a realised two-voice SLICE against the D3 episode standard.

certify.py measures the WHOLE pair's invertibility at the canonical anchor;
this generalises that realise-and-check seam to an ARBITRARY two-line window
at an arbitrary transposition/register, so the episode construct-and-select
layer can certify a developed fragment on the compose hot path (design
counterpoint_solver_legal_set.md S15). A deterministic check over concrete
pitches -- realise the two lines through theory.harmony.realise_statement_voices
and judge with the SAME authority certify uses (checker.piece_checker.check_piece),
keeping the octave-invariant hard kinds plus the two-voice-strict exposed second
over a sustain (checker.piece_checker_exposed_sustain, finding 0313 -- since
2026-08-19 also a global check_piece error). No CP-SAT, no search: a verification
the selection layer calls per candidate.

Two S15 deferrals are explicit, not silent: the slice's local spelling frame
(the leading-tone warrant on a transposed non-tonic landing) -- this realises in
ONE key, exactly as certify does; and voice_crossing -- deferred to the episode
integration (S15 step 2), which owns the span/body context the crossing check
needs.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import Note

from common.constants_piece import PIECE_ERROR_KINDS
from checker.piece_checker_exposed_sustain import exposed_second_over_sustain
from checker.piece_checker_faults import PieceFault

# The octave-invariant hard kinds the SUBJECT class gate is judged on -- certify's
# _PAIR_GATE_HARD_KINDS plus check_piece's own weak-beat exposed 2nd. This is the STRICTER
# two-voice SUBJECT standard (S4): a subject is heard as the piece's DNA, so it is held to a
# stricter bar than a transient episode. `slice_faults` / `is_clean` (the abstract-anchor
# class check) keep it; the episode SEAT gate below does NOT (S18). (voice_crossing: S15 step 2.)
_HARD_KINDS: tuple[str, ...] = (
    "parallel_perfect", "unprepared_dissonance", "exposed_second",
)

# The episode SEAT gate is the PIECE's own error standard, NOT the stricter subject gate
# (design S18): a candidate is refused iff it would be a check_piece ERROR in the finished
# piece. This is the fix that unblocked S15 step 3. Episode reps are non-cadence, where
# `unprepared_dissonance` is only a WARNING (never gated -- `piece_checker_spans._assign_
# severities`), and `exposed_second` is a warning that "never gates" (#0062) -- the subject
# gate's `_HARD_KINDS` over-reject both, which stalled the certified deployment on reps the
# joint solve seats fine. So the seat gate is derived from PIECE_ERROR_KINDS, minus the kinds
# a two-voice SLICE cannot own: the per-bar harmonic errors (chord_not_stated / unrooted_
# arrival, the S1 two-voice non-issues), the R016 span_boundary, and unwarranted_chromatic
# (the slice realises in one key -- the S15/S10 spelling deferral). What remains -- parallel_
# perfect / range / literal_repeat / physical_leap / masked_resolution (S16.4) / exposed_
# second_over_sustain (#0313) -- are exactly the register-dependent, ear-rejected clashes the
# certified development must avoid at source, decided on the concrete seated MIDI.
_SEAT_NON_SLICE_ERRORS: frozenset[str] = frozenset({
    "chord_not_stated", "unrooted_arrival", "span_boundary", "unwarranted_chromatic",
})
_SEAT_HARD_KINDS: tuple[str, ...] = tuple(sorted(PIECE_ERROR_KINDS - _SEAT_NON_SLICE_ERRORS))

# One line for realise_statement_voices: (degrees, durations, pitch_levels, anchor_octave).
SliceVoice = tuple[list[int], list[Fraction], list[int], int]


def slice_faults(
    voices: list[SliceVoice],
    key: str,
    metre: tuple[int, int],
    voice_ranges: dict[int, tuple[int, int]] | None = None,
) -> list[PieceFault]:
    """The D3-hard faults in the realised slice; empty iff the slice is clean."""
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    notes: list[Note] = realise_statement_voices(voices=voices, key=key, metre=metre)
    faults: list[PieceFault] = [
        f for f in check_piece(notes=notes, metre=metre, voice_ranges=voice_ranges)
        if f.kind in _HARD_KINDS
    ]
    faults.extend(exposed_second_over_sustain(notes=notes, metre=metre))
    return faults


def is_clean(
    voices: list[SliceVoice],
    key: str,
    metre: tuple[int, int],
    voice_ranges: dict[int, tuple[int, int]] | None = None,
) -> bool:
    """True iff the realised slice carries no D3-hard fault."""
    return not slice_faults(
        voices=voices, key=key, metre=metre, voice_ranges=voice_ranges,
    )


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
    range / physical_leap / literal_repeat) nor is refused for a fault the finished piece merely
    warns on (an off-cadence unprepared_dissonance, an exposed_second). This is the integration
    gate S15(A) deferred, now aligned to the piece (S18); the stricter subject standard stays in
    `slice_faults`. `exposed_second_over_sustain` is in _SEAT_HARD_KINDS via PIECE_ERROR_KINDS
    (check_piece emits it globally since S16.4), so no separate call is needed."""
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    notes: list[Note] = realise_statement_voices(voices=voices, key=key, metre=metre)
    return [
        f for f in check_piece(notes=notes, metre=metre, voice_ranges=voice_ranges)
        if f.kind in _SEAT_HARD_KINDS
    ]
