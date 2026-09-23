"""Cross-rep / seam boundary vetoes for the episode renderer (M008 split).

The joint solve must not complete a D013 parallel into a fixed opening it cannot
see: the next rep's transposed opening, the next span's seam (#0008), or --
on the start side -- the previous span's closing vertical. These helpers
compute those `PairBoundary` / `StartSeam` contracts. Pure value transforms
moved verbatim from the original single function, so the music stays
byte-identical.
"""
from __future__ import annotations

from fractions import Fraction

from common.episode_transposition import rep_transposition
from episode.render_grids import _transpose_voice
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_seams import _span_is_dominant_prep
from episode.render_types import StartSeam, _EpisodeContext
from episode.episode_solver import PairBoundary, SolverResult
from theory.harmony import diatonic_pos_to_midi


def _cross_rep_boundary(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
) -> PairBoundary | None:
    """The fixed opening the final vertical must not parallel into (#0008):
    the next rep's transposed opening, or -- for the last rep abutting the next
    span -- the next span's seam. None when neither boundary applies."""
    spec = ctx.spec
    leader_voice = frame.leader_voice
    follower_voice = frame.follower_voice
    if not frame.is_prep_rep and frame.r < spec.repetition_count - 1:
        return _next_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    if (
        frame.is_last_rep and not frame.has_free_tail and ctx.next_seam is not None
        and not frame.is_prep_rep
        and leader_voice in ctx.next_seam and follower_voice in ctx.next_seam
    ):
        return PairBoundary(
            next_leader_midi=ctx.next_seam[leader_voice],
            next_follower_midi=ctx.next_seam[follower_voice],
            leader_base_pos=sl.leader_base_pos,
            follower_base_pos=sl.follower_base_pos,
            root_pc=ctx.root_pc, scale=ctx.scale,
        )
    return None


def _next_rep_boundary(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
) -> PairBoundary | None:
    """The next interior rep's realised opening as a `PairBoundary`. None when
    the next rep swaps roles for a dominant-prep pedal (voice alignment
    differs; that rarer seam falls to the checker)."""
    spec = ctx.spec
    r = frame.r
    next_onset: Fraction = frame.rep_onset + (
        ctx.statement_span * 2 if sl.leader_transform.type == "augment"
        else ctx.statement_span
    )
    next_prep: bool = _span_is_dominant_prep(
        harmonic_grid=ctx.harmonic_grid,
        start=next_onset, end=next_onset + ctx.statement_span,
    )
    if next_prep and frame.follower_voice != ctx.bottom_voice:
        return None
    next_trans: int = rep_transposition(
        spec=spec, rep=r + 1, onset=next_onset, statement_span=ctx.statement_span,
        bar_length=ctx.bar_length)
    n_up_deg, n_up_pls = _transpose_voice(
        degrees=sl.upper_deg, pitch_levels=sl.upper_pls,
        diatonic_steps=next_trans,
    )
    n_lo_deg, n_lo_pls = _transpose_voice(
        degrees=sl.lower_deg, pitch_levels=sl.lower_pls,
        diatonic_steps=next_trans,
    )
    return PairBoundary(
        next_leader_midi=diatonic_pos_to_midi(
            pos=sl.leader_anchor_oct * 7
            + (n_up_deg[0] - 1) + n_up_pls[0],
            root_pc=ctx.root_pc, scale=ctx.scale,
        ),
        next_follower_midi=diatonic_pos_to_midi(
            pos=sl.follower_anchor_oct * 7
            + (n_lo_deg[0] - 1) + n_lo_pls[0],
            root_pc=ctx.root_pc, scale=ctx.scale,
        ),
        leader_base_pos=sl.leader_base_pos,
        follower_base_pos=sl.follower_base_pos,
        root_pc=ctx.root_pc, scale=ctx.scale,
    )


def _start_seam_for(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    leader_res: SolverResult,
) -> StartSeam | None:
    """Start-side contract: only the episode's FIRST repetition abuts the
    previous span. Skipped when the previous span did not sound both
    voices of this pair (e.g. a voice that has not yet entered): there is no
    vertical to parallel against."""
    prev_seam = ctx.prev_seam
    leader_voice = frame.leader_voice
    follower_voice = frame.follower_voice
    if (
        frame.r != 0 or prev_seam is None
        or leader_voice not in prev_seam
        or follower_voice not in prev_seam
    ):
        return None
    return StartSeam(
        prev_leader_midi=prev_seam[leader_voice],
        prev_follower_midi=prev_seam[follower_voice],
        leader_first_midi=diatonic_pos_to_midi(
            pos=sl.leader_base_pos + leader_res.pitch_levels[0],
            root_pc=ctx.root_pc, scale=ctx.scale,
        ),
        follower_base_pos=sl.follower_base_pos,
    )
