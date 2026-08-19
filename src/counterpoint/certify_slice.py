"""Certify a realised two-voice SLICE against the D3 episode standard.

certify.py measures the WHOLE pair's invertibility at the canonical anchor;
this generalises that realise-and-check seam to an ARBITRARY two-line window
at an arbitrary transposition/register, so the episode construct-and-select
layer can certify a developed fragment on the compose hot path (design
counterpoint_solver_legal_set.md S15). A deterministic check over concrete
pitches -- realise the two lines through theory.harmony.realise_statement_voices
and judge with the SAME authority certify uses (checker.piece_checker.check_piece),
keeping the octave-invariant hard kinds plus the two-voice-strict exposed second
the whole-piece checker misses (exposed_slice, finding 0313). No CP-SAT, no
search: a verification the selection layer calls per candidate.

Two S15 deferrals are explicit, not silent: the slice's local spelling frame
(the leading-tone warrant on a transposed non-tonic landing) -- this realises in
ONE key, exactly as certify does; and voice_crossing -- deferred to the episode
integration (S15 step 2), which owns the span/body context the crossing check
needs.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import Note

from checker.piece_checker_faults import PieceFault
from counterpoint.exposed_slice import exposed_second_over_sustain

# The octave-invariant hard kinds an exchange is judged on -- certify's
# _PAIR_GATE_HARD_KINDS plus check_piece's own weak-beat exposed 2nd; a clean
# two-voice slice admits none of these. (voice_crossing: S15 step 2.)
_HARD_KINDS: tuple[str, ...] = (
    "parallel_perfect", "unprepared_dissonance", "exposed_second",
)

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
