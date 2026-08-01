"""Transform back-off + joint-solve loop for the episode renderer (M008 split).

The rep's solve cascade: for each of the two transform pairs, realise the leader
line, then either take the dominant-prep pedal win, the joint pair-solve win
(#0057 with soft-knot window escalation #0054), or carry on -- remembering the
guaranteed-feasible organum fallback (#0069) so a statement-clean but
episode-infeasible subject still renders for diagnosis (D015). `_run_transform_loop`
holds the `for`/`break` skeleton; `_transform_iteration` returns the `_LoopStep`
verdict it acts on. Pure value transforms moved verbatim from the original single
function, so the realised music stays byte-identical.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from common.constants import (
    EPISODE_SOFT_KNOT_PULL,
    EPISODE_SOFT_KNOT_WINDOW,
)
from episode.episode_solver import (
    PairBoundary,
    PairVoiceInput,
    SolverResult,
)
from episode.render_grids import (
    _follower_rep_grid,
    seat_voice,
)
from episode.render_knots import (
    _figure_targets,
    _grid_chord_context,
)
from episode.render_follower import _organum_follower
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_repetition_lines import (
    _LeaderLine,
    _follower_knots,
    _leader_line,
)
from episode.render_seams import _pedal_follower
from episode.render_solve import _solve_with_window_escalation
from episode.render_types import _EpisodeContext
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
)
from tracer import Tracer

solve_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _LoopWin:
    """A resolved rep: both voices solved, plus the register seats and the
    optional pedal opening the facade folds into the stored result."""
    leader_result: SolverResult
    follower_result: SolverResult
    leader_grid: TransformedGrid
    follower_grid: TransformedGrid
    leader_seat: int
    follower_seat: int
    pedal_opening: tuple[int, int] | None


_Organum = tuple[SolverResult, SolverResult, TransformedGrid, TransformedGrid]


@dataclass(frozen=True)
class _LoopStep:
    """One transform iteration's verdict for the facade loop. `kind` is
    "continue" (leader infeasible -- try the next transform), "break" (a win --
    stop with `win`), or "carry" (this pair failed the joint solve -- keep
    looping, `organum` may now hold the once-captured fallback)."""
    kind: str
    win: _LoopWin | None
    leader_seat: int
    organum: _Organum | None


def _prep_pedal_win(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    lead: _LeaderLine,
    tracer: Tracer,
) -> _LoopWin:
    """A dominant-prep rep: pair the solved leader with a held dominant pedal in
    the bass (Phase H item 4)."""
    p_result, p_grid, p_degree, p_octave = _pedal_follower(
        spec=ctx.spec, key=ctx.key,
        span_start=frame.rep_onset, span_end=frame.rep_end,
        follower_voice=frame.follower_voice,
        harmonic_grid=ctx.harmonic_grid,
        scoring=ctx.scoring, bar_length=ctx.bar_length,
    )
    assert lead.result is not None
    tracer.trace_decision(
        f"L2e Episode bar {int(frame.rep_onset / ctx.bar_length) + 1}: "
        f"dominant pedal in voice {frame.follower_voice} "
        f"(prep zone, rep {r})"
    )
    return _LoopWin(
        leader_result=lead.result, follower_result=p_result,
        leader_grid=lead.grid, follower_grid=p_grid,
        leader_seat=lead.seat, follower_seat=0,
        pedal_opening=(p_degree, p_octave),
    )


def _joint_solve(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    f_grid: TransformedGrid,
    f_knots: object,
    f_chord: object,
    f_fig: object,
    f_anti: object,
    f_seat_bounds: tuple[int, int | None, int | None, frozenset[int] | None],
    boundary: PairBoundary | None,
    tracer: Tracer,
) -> tuple[SolverResult, SolverResult] | None:
    """Joint pair solve (#0057) with soft-knot window escalation (2 -> 4 -> 7,
    #0054). None when no window admits a clean surface against the pinned
    leader; else the co-optimised (leader, follower) results."""
    _, f_comp_lo, f_comp_hi, f_allowed = f_seat_bounds

    def _solve_rep_pair(
        f_window: int,
    ) -> tuple[SolverResult, SolverResult] | None:
        return ctx.solver.solve_pair(
            config=ctx.config,
            leader=PairVoiceInput(
                rhythm_grid=list(lead.grid.positions), knots=lead.knots,
                pl_low=sl.pl_low_upper, pl_high=sl.pl_high_upper,
                opening_degree=sl.upper_opening,
                is_above=(frame.leader_voice == ctx.top_voice),
                base_pos=sl.leader_base_pos,
                chord_tones_per_beat=lead.chord,
                leading_tone_per_beat=lead.lead_tone, figure_targets=lead.figure,
                comp_pl_low=lead.comp_lo, comp_pl_high=lead.comp_hi,
                allowed_pls=lead.allowed,
            ),
            follower=PairVoiceInput(
                rhythm_grid=list(f_grid.positions), knots=f_knots,
                pl_low=sl.pl_low_lower, pl_high=sl.pl_high_lower,
                opening_degree=sl.lower_opening,
                is_above=(frame.follower_voice == ctx.top_voice),
                base_pos=sl.follower_base_pos,
                chord_tones_per_beat=f_chord, figure_targets=f_fig,
                anti_planing_targets=f_anti,
                knot_window=f_window, knot_pull=EPISODE_SOFT_KNOT_PULL,
                knot_soft_last=True,
                comp_pl_low=f_comp_lo, comp_pl_high=f_comp_hi,
                allowed_pls=f_allowed,
            ),
            metre=ctx.metre, mode=ctx.mode,
            phrase_position_start=sl.phrase_start,
            phrase_position_end=sl.phrase_end,
            boundary=boundary,
        )

    escalated_pair: tuple[
        tuple[SolverResult, SolverResult], int
    ] | None = _solve_with_window_escalation(solve=_solve_rep_pair)
    if escalated_pair is None:
        return None
    pair, f_window = escalated_pair
    if f_window > EPISODE_SOFT_KNOT_WINDOW:
        tracer.trace_decision(
            f"L2e Episode bar "
            f"{int(frame.rep_onset / ctx.bar_length) + 1}: joint pair "
            f"solve widened follower knot window to {f_window} "
            f"to clear a pinned conflict (#0054)"
        )
    return pair


def _remember_organum(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    f_grid: TransformedGrid,
    f_knots: object,
    f_chord: object,
    f_fig: object,
    resampled_degs: tuple[int, ...],
    resampled_pls: tuple[int, ...],
    organum: _Organum | None,
) -> _Organum | None:
    """Capture the guaranteed-feasible organum fallback once (#0069): the first
    pair with a feasible leader whose joint solve failed at every window. A
    clean joint solve on a later transform still overrides it."""
    if organum is not None:
        return organum
    f_solo: SolverResult | None = _organum_follower(
        f_grid=f_grid, f_knots=f_knots,
        resampled_degs=resampled_degs,
        resampled_pls=resampled_pls,
        leader_opening=sl.upper_opening,
        leader_is_above=(frame.leader_voice == ctx.top_voice),
        lower_opening=sl.lower_opening,
        pl_low=sl.pl_low_lower, pl_high=sl.pl_high_lower,
        f_chord=f_chord, f_fig=f_fig,
        metre=ctx.metre, mode=ctx.mode,
        phrase_start=sl.phrase_start, phrase_end=sl.phrase_end,
        solver=ctx.solver, config=ctx.config,
    )
    if f_solo is not None:
        return (lead.result, f_solo, lead.grid, f_grid)
    return organum


def _transform_iteration(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    l_t: TransformSpec,
    f_t: TransformSpec,
    boundary: PairBoundary | None,
    organum: _Organum | None,
    figure_history: dict[int, list[str]],
    tracer: Tracer,
) -> _LoopStep:
    """One transform pair of the back-off: solve the leader, then either take
    the prep-pedal win, the joint-solve win, or carry on (remembering the
    organum). Returns the verdict the facade loop acts on."""
    lead: _LeaderLine = _leader_line(
        ctx=ctx, r=r, frame=frame, sl=sl, l_t=l_t,
        figure_history=figure_history, tracer=tracer,
    )
    if lead.result is None:
        return _LoopStep(
            kind="continue", win=None, leader_seat=lead.seat, organum=organum,
        )
    if frame.is_prep_rep:
        win: _LoopWin = _prep_pedal_win(
            ctx=ctx, r=r, frame=frame, lead=lead, tracer=tracer,
        )
        return _LoopStep(
            kind="break", win=win, leader_seat=lead.seat, organum=organum,
        )
    f_grid: TransformedGrid = _follower_rep_grid(
        base_durations=sl.lower_dur, transform=f_t,
        rep_onset=frame.rep_onset, rep_end=frame.rep_end,
        extend=frame.is_last_rep and not frame.has_free_tail, metre=ctx.metre,
    )
    f_knots, resampled_degs, resampled_pls = _follower_knots(
        ctx=ctx, frame=frame, sl=sl, lead=lead, f_grid=f_grid, tracer=tracer,
    )
    f_seat, f_comp_lo, f_comp_hi, f_allowed = seat_voice(
        base_pos=sl.follower_base_pos, knots=f_knots, capability=sl.follower_cap,
        root_pc=ctx.root_pc, scale=ctx.scale,
    )
    f_chord: list[frozenset[int]] | None = _grid_chord_context(
        grid=f_grid, harmonic_grid=ctx.harmonic_grid, frame_key=ctx.key,
    )
    f_fig, _f_contours, f_anti = _figure_targets(
        knots=f_knots, grid=f_grid, harmonic_grid=ctx.harmonic_grid,
        key=ctx.key, mode=ctx.mode, transform_type=f_t.type,
        phrase_start=sl.phrase_start, phrase_end=sl.phrase_end,
        cadence_onset=ctx.cadence_onset, voice=frame.follower_voice,
        rep_onset=frame.rep_onset, bar_length=ctx.bar_length,
        figure_history=figure_history, bass_voice=ctx.bottom_voice,
        leader_contours=lead.contours, tracer=tracer,
    )
    pair: tuple[SolverResult, SolverResult] | None = _joint_solve(
        ctx=ctx, frame=frame, sl=sl, lead=lead, f_grid=f_grid, f_knots=f_knots,
        f_chord=f_chord, f_fig=f_fig, f_anti=f_anti,
        f_seat_bounds=(f_seat, f_comp_lo, f_comp_hi, f_allowed),
        boundary=boundary, tracer=tracer,
    )
    if pair is not None:
        win = _LoopWin(
            leader_result=pair[0], follower_result=pair[1],
            leader_grid=lead.grid, follower_grid=f_grid,
            leader_seat=lead.seat, follower_seat=f_seat, pedal_opening=None,
        )
        return _LoopStep(
            kind="break", win=win, leader_seat=lead.seat, organum=organum,
        )
    next_organum: _Organum | None = _remember_organum(
        ctx=ctx, frame=frame, sl=sl, lead=lead, f_grid=f_grid, f_knots=f_knots,
        f_chord=f_chord, f_fig=f_fig,
        resampled_degs=resampled_degs, resampled_pls=resampled_pls,
        organum=organum,
    )
    return _LoopStep(
        kind="carry", win=None, leader_seat=lead.seat, organum=next_organum,
    )


def _run_transform_loop(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    boundary: PairBoundary | None,
    figure_history: dict[int, list[str]],
    tracer: Tracer,
) -> _LoopWin:
    """The transform back-off (#0069): try each transform pair, taking the first
    clean win. If none wins, fall back to the leader-aware organum captured
    along the way (asserting the leader solved at least once)."""
    organum: _Organum | None = None
    for l_t, f_t in sl.transform_pairs:
        step: _LoopStep = _transform_iteration(
            ctx=ctx, r=r, frame=frame, sl=sl, l_t=l_t, f_t=f_t,
            boundary=boundary, organum=organum,
            figure_history=figure_history, tracer=tracer,
        )
        organum = step.organum
        if step.kind == "break":
            assert step.win is not None
            return step.win
    return _organum_win(
        ctx=ctx, r=r, frame=frame, organum=organum, tracer=tracer,
    )


def _organum_win(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    organum: _Organum | None,
    tracer: Tracer,
) -> _LoopWin:
    """Realise the organum fallback as a `_LoopWin` (#0069/#0054, D015),
    logging the degradation as a first-class ERROR (operator ruling
    2026-07-19: a degrading fallback is not silenced and not cleaned -- it
    surfaces as an explained error so the infeasibility is fixed at source,
    finding 0172). Asserts a leader solved (else the solve state is unstable,
    not a feasibility fault)."""
    assert organum is not None, (
        f"Episode rep {r}: the leader solo solve failed for every "
        f"transform, so there is no leader to anchor a follower against "
        f"-- an unstable solve state, not a feasibility fault (#0069)."
    )
    leader_result, follower_result, leader_grid, follower_grid = organum
    bar_no: int = int(frame.rep_onset / ctx.bar_length) + 1
    fallback_msg: str = (
        f"Episode bar {bar_no}: could not be realised as a clean two-voice "
        f"texture. No rhythmic transform of the subject -- even with the "
        f"follower's structural tones free to move a full diatonic octave -- "
        f"could seat the follower against the pinned leader without a "
        f"parallel-perfect or an unprepared strong-beat dissonance. Root "
        f"cause: the subject fragment developed at this bar is not "
        f"two-voice-developable against its own leader at this register; "
        f"fix at source (subject generation / register seat), not in the "
        f"episode renderer. The follower was rendered as a leader-shadowing "
        f"organum line so the piece still renders for audition (D015); any "
        f"residual parallel is reported separately by the checker "
        f"(#0069/#0054)."
    )
    solve_logger.error(fallback_msg)
    tracer.trace_decision(f"L2e {fallback_msg}")
    return _LoopWin(
        leader_result=leader_result, follower_result=follower_result,
        leader_grid=leader_grid, follower_grid=follower_grid,
        leader_seat=0, follower_seat=0, pedal_opening=None,
    )
