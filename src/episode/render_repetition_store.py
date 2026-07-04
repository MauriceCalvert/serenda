"""Repetition result storage for the episode renderer (M008 split).

The final step of `_render_repetition`: fold the resolved `_LoopWin` into a
stored `RepetitionResult` at its seated opening octave (#0111 Stage 2.3) and
report how far the cumulative offset advances (one statement span, doubled under
augmentation). A pure value transform moved verbatim from the original single
function, so the realised music stays byte-identical.
"""
from __future__ import annotations

from fractions import Fraction

from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_repetition_solve import _LoopWin
from episode.render_types import (
    RepetitionResult,
    _EpisodeContext,
    _RepetitionOutput,
)


def _finalise_repetition(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    win: _LoopWin,
) -> _RepetitionOutput:
    """Store the solved rep as a `RepetitionResult` at its seated opening octave
    (#0111 Stage 2.3) and advance the cumulative offset by one statement span
    (doubled under augmentation)."""
    spec = ctx.spec
    leader_open_oct = spec.opening_octave[frame.leader_voice] + win.leader_seat
    if win.pedal_opening is not None:
        lower_open_deg, follower_open_oct = win.pedal_opening
    else:
        lower_open_deg = sl.lower_opening
        follower_open_oct = (
            spec.opening_octave[frame.follower_voice] + win.follower_seat
        )
    leader_result = win.leader_result
    follower_result = win.follower_result
    upper_grid: tuple[tuple[Fraction, Fraction], ...] = (
        leader_result.grid if leader_result.grid is not None
        else win.leader_grid.positions
    )
    lower_grid: tuple[tuple[Fraction, Fraction], ...] = (
        follower_result.grid if follower_result.grid is not None
        else win.follower_grid.positions
    )
    rep_result: RepetitionResult = RepetitionResult(
        upper_degrees=leader_result.degrees,
        upper_pitch_levels=leader_result.pitch_levels,
        lower_degrees=follower_result.degrees,
        lower_pitch_levels=follower_result.pitch_levels,
        upper_grid=upper_grid,
        lower_grid=lower_grid,
        onset_offset=frame.rep_onset,
        total_cost=leader_result.total_cost + follower_result.total_cost,
        upper_opening_degree=sl.upper_opening,
        upper_opening_octave=leader_open_oct,
        lower_opening_degree=lower_open_deg,
        lower_opening_octave=follower_open_oct,
    )
    advance: Fraction = (
        ctx.statement_span * 2 if sl.leader_transform.type == "augment"
        else ctx.statement_span
    )
    return _RepetitionOutput(
        result=rep_result, leader_voice=frame.leader_voice, advance=advance,
    )
