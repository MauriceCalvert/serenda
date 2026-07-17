"""The companion's hard candidate filter -- one authority, widen-or-throw (line_engine_socket.md S4.1).

The fortspinnung follower ranked candidates with a `100*[is_parallel_perfect_pair]` term folded INTO
the cost (`answer._choose_rung`), so a parallel was merely expensive, not forbidden. The socket
DELETES that term and lifts the veto into a hard candidate FILTER through the single L017 authority
`find_pair_parallels`: a candidate survives iff it introduces no parallel-perfect against the lead
line already placed. `clean_own_side` builds the own-side chord-tone ladder, keeps only the survivors,
WIDENS the ladder in bounded steps when none clear, and THROWS when the register is genuinely
over-constrained (never a silent parallel, never a fallback). The echo+smooth ranking then picks among
the clean candidates (realize_follower). Shared by the follower and the walk companion (A007).

The filter routes every candidate through `find_pair_parallels` (not the attack-sampled kernel), so a
companion sustained under a MOVING lead is vetoed at every common offset, not only at its own attack --
the #0023/#0028 leak class the kernel missed.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from theory.chord_ladder import chord_tone_ladder

from realizer.realize_context import RawNote

_LADDER_HALF: int = 14      # the chord-tone ladder's half-width (semitones) before widening
_WIDEN_MAX: int = 12        # bounded widening before ParallelUnavoidable throws
_WIDEN_STEP: int = 3


def _note(*, pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    """A pre-spelling Note carrying NATURAL midi as pitch -- find_pair_parallels accepts natural-MIDI
    callers (its #0008 seam convention); degree is inert for the D013 pair check."""
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def introduces_parallel(
    *, cand: int, win_start: Fraction, win_end: Fraction, lead_window: list[RawNote],
    prior_lead: int | None, prior_foll: int | None,
) -> bool:
    """True iff seating the companion at *cand* (held across the window) introduces a parallel-perfect
    against the lead, via `find_pair_parallels`. The prior vertical (prev/seam lead+foll) supplies the
    motion-INTO check; the full lead window supplies the common-offset (sustained-companion) check."""
    span: Fraction = win_end - win_start
    lead_line: list[Note] = [
        _note(pitch=m, onset=o, duration=d, voice=0) for o, d, m, _g in lead_window
    ]
    foll_line: list[Note] = [_note(pitch=cand, onset=win_start, duration=span, voice=1)]
    if prior_lead is not None and prior_foll is not None:
        pre_onset: Fraction = win_start - span               # a synthetic prior vertical
        lead_line.append(_note(pitch=prior_lead, onset=pre_onset, duration=span, voice=0))
        foll_line.append(_note(pitch=prior_foll, onset=pre_onset, duration=span, voice=1))
    return bool(find_pair_parallels(lead_line, foll_line, 0, 1))


def _own_side(*, ladder: list[int], lead_pitches: list[int], is_upper: bool) -> list[int]:
    """The companion's own-side rungs: above every lead pitch (upper companion) or below (lower), so
    the lines never cross (L004). Ascending, order preserved (answer._own_side)."""
    if is_upper:
        return [m for m in ladder if m > max(lead_pitches)]
    return [m for m in ladder if m < min(lead_pitches)]


def clean_own_side(
    *, chord_pcs: frozenset[int], anchor: int, is_upper: bool, win_start: Fraction, win_end: Fraction,
    lead_window: list[RawNote], prior_lead: int | None, prior_foll: int | None,
    band: "tuple[int, int] | None" = None,
) -> list[int]:
    """The own-side chord tones that clear the filter, widening the ladder in bounded steps and
    throwing on a genuinely over-constrained register (S4.1 widen-or-throw). When `band` is given the
    candidates are kept inside that register window (S0: a line seated in a window). Ascending survivors."""
    lead_pitches: list[int] = [m for _o, _d, m, _g in lead_window]
    half: int = _LADDER_HALF
    while half <= _LADDER_HALF + _WIDEN_MAX:
        ladder: list[int] = chord_tone_ladder(chord_pcs, anchor, half)
        own: list[int] = _own_side(ladder=ladder, lead_pitches=lead_pitches, is_upper=is_upper)
        if band is not None:
            own = [m for m in own if band[0] <= m <= band[1]]
        clean: list[int] = [
            m for m in own
            if not introduces_parallel(
                cand=m, win_start=win_start, win_end=win_end, lead_window=lead_window,
                prior_lead=prior_lead, prior_foll=prior_foll,
            )
        ]
        if clean:
            return clean
        half += _WIDEN_STEP
    assert False, (
        f"ParallelUnavoidable: no chord tone of {sorted(chord_pcs)} on the companion's own side clears "
        f"find_pair_parallels against the lead over [{win_start}, {win_end}) even after widening the "
        f"ladder by {_WIDEN_MAX} semitones -- the register is over-constrained; fix the seat/roles at "
        f"source (never emit a parallel, never fall back)"
    )
