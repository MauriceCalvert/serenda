"""The certified carriers' REP SEAMS as faults (operator ruling 2026-10-07; moved out of `render_certified_exchange`,
whose `_clears_seams` they were): a placed rep that completes a parallel perfect into either rep seam, read on its
PLANNED pair (its leader and follower: the predicate is symmetric in the two; nvoice_parts.md S10.6 item 127, A31), or
that hands over into the next stamp other than as the entry-seam law admits (`render_entry_seam.hands_over_lawfully`,
fingerprints W1 S4.7c). Each is a checker WARNING or a listener's rule, never an ERROR, so it is a fault the
candidate's rank pays for (`render_certified_rank.priced_faults`), never a gate.
"""
from __future__ import annotations

from episode.render_entry_seam import hands_over_lawfully
from episode.render_repetition_boundary import _cross_rep_boundary
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_types import RepetitionResult, _EpisodeContext
from theory.harmony import diatonic_pos_to_midi

_Vertical = dict[int, int]   # voice -> concert MIDI
_PERFECT: frozenset[int] = frozenset({0, 7})   # unison/octave and fifth classes
# The fault kinds a seam yields: the checker's own parallel kind, and the entry-seam law's (no checker kind; a listener's
# rule, so a cost by the 2026-10-07 ruling). The rank weighs the law below every other fault, as the two-pass "the
# entry seam chooses, it never degrades" did (render_certified_rank.Priced.rank).
PARALLEL_KIND: str = "parallel_perfect"
ENTRY_SEAM_KIND: str = "entry_seam"


def _end_midis(
    *, open_oct: int, open_deg: int, pls: tuple[int, ...], ctx: _EpisodeContext,
) -> tuple[int, int]:
    """The (first, last) realised natural-scale MIDI of a placed line."""
    base: int = open_oct * 7 + (open_deg - 1)
    first: int = diatonic_pos_to_midi(pos=base + pls[0], root_pc=ctx.root_pc, scale=ctx.scale)
    last: int = diatonic_pos_to_midi(pos=base + pls[-1], root_pc=ctx.root_pc, scale=ctx.scale)
    return first, last


def _seam_parallel(a: _Vertical, b: _Vertical, u: int, v: int) -> bool:
    """True when the vertical a -> b of voices *u* and *v* (in either order: the predicate
    is symmetric) is a parallel perfect: both verticals the same perfect class
    (unison/octave or fifth) reached in similar motion."""
    if not all(w in a and w in b for w in (u, v)):
        return False
    iv_a: int = abs(a[u] - a[v]) % 12
    iv_b: int = abs(b[u] - b[v]) % 12
    if iv_a != iv_b or iv_a not in _PERFECT:
        return False
    d_u: int = b[u] - a[u]
    d_v: int = b[v] - a[v]
    return d_u != 0 and d_v != 0 and (d_u > 0) == (d_v > 0)


def closing_vertical(
    *, result: RepetitionResult, leader_voice: int, ctx: _EpisodeContext,
) -> _Vertical:
    """The (voice -> last-note MIDI) vertical that closes a rendered rep."""
    _, lead_last = _end_midis(
        open_oct=result.upper_opening_octave, open_deg=result.upper_opening_degree,
        pls=result.upper_pitch_levels, ctx=ctx)
    _, foll_last = _end_midis(
        open_oct=result.lower_opening_octave, open_deg=result.lower_opening_degree,
        pls=result.lower_pitch_levels, ctx=ctx)
    return {leader_voice: lead_last, ctx.pair_other(leader_voice): foll_last}


def seam_faults(
    *, result: RepetitionResult, ctx: _EpisodeContext, frame: _RepFrame,
    sl: _RepSlice, prev_close: _Vertical | None,
) -> list[str]:
    """One fault per seam the placed rep breaks (module docstring): a parallel into the previous rep's close, a
    parallel into the next rep's opening, an unlawful hand-over into the next stamp."""
    lead_v, foll_v = frame.leader_voice, frame.follower_voice
    lead_first, _ = _end_midis(
        open_oct=result.upper_opening_octave, open_deg=result.upper_opening_degree,
        pls=result.upper_pitch_levels, ctx=ctx)
    foll_first, _ = _end_midis(
        open_oct=result.lower_opening_octave, open_deg=result.lower_opening_degree,
        pls=result.lower_pitch_levels, ctx=ctx)
    opening: _Vertical = {lead_v: lead_first, foll_v: foll_first}
    closing: _Vertical = closing_vertical(result=result, leader_voice=lead_v, ctx=ctx)
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    forward: _Vertical | None = None if boundary is None else {
        lead_v: boundary.next_leader_midi, foll_v: boundary.next_follower_midi}
    faults: list[str] = [PARALLEL_KIND] * (
        (prev_close is not None and _seam_parallel(prev_close, opening, lead_v, foll_v))
        + (forward is not None and _seam_parallel(closing, forward, lead_v, foll_v)))
    # At a rep abutting the next stamp, the entry-seam law ranks (fingerprints W1 S4.7c).
    lawful: bool = hands_over_lawfully(ctx=ctx, frame=frame, result=result, closing=closing)
    return faults + ([] if lawful else [ENTRY_SEAM_KIND])
