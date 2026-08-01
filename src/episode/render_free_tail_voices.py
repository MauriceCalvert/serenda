"""Leader/follower voice realisation for the directed free tail.

The leader is seated once on its endpoint knots and figured against the tiled
tail grid; the follower is a dominant pedal when the whole tail lies inside a
prep zone (Phase H item 4), else co-optimised with the leader via the joint
pair solve (#0057), with a leader-aware organum fallback (#0069) so the tail
always renders for diagnosis instead of aborting (D015). These helpers are
pure -- values in by keyword, realised voices out -- so the facade keeps the
single function's exact control flow and evaluation order.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants import EPISODE_SOFT_KNOT_PULL
from common.domain import EpisodeSpec, HarmonicGrid, Scoring
from counterpoint_solver import CounterpointSolver
from episode.episode_solver import EpisodeKnot, PairVoiceInput, SolverResult
from episode.render_follower import _organum_follower
from episode.render_grids import _resample_to_grid, seat_voice
from episode.render_knots import _figure_targets, _grid_leading_tone_context
from episode.render_seams import _pedal_follower
from episode.render_solve import _solve_with_window_escalation
from episode.rhythm_transform import TransformSpec, TransformedGrid
from episode.solver_types import SolverConfig
from common.constants import TAIL_FIGURE_PHRASE_END, TAIL_FIGURE_PHRASE_START
from tracer import NULL_TRACER, Tracer
import logging

logger: logging.Logger = logging.getLogger(__name__)

# The free tail's directed phrase window: the tail decorates the approach to
# the episode joint, so every solve runs at the phrase's end (0.8 -> 1.0).
_TAIL_PHRASE_START: float = 0.8
_TAIL_PHRASE_END: float = 1.0


@dataclass(frozen=True)
class _FreeTailLeader:
    """The leader tail's seated frame and figure context: its two endpoint
    knots, the seat compass, the leading-tone-per-beat and figure targets, the
    leader's own contours (threaded to the follower), and its base position."""
    ft_l_knots: list[EpisodeKnot]
    ft_leader_base_pos: int
    ftl_seat: int
    ftl_comp_lo: int
    ftl_comp_hi: int
    ftl_allowed: frozenset[int]
    ft_l_lt: list[int | None]
    ft_l_fig: list[int | None]
    ft_l_contours: dict[Fraction, tuple[int, ...]]


def _free_tail_leader_setup(
    spec: EpisodeSpec,
    scoring: Scoring,
    harmonic_grid: HarmonicGrid,
    leader_free_grid: TransformedGrid,
    tail_l_transform: TransformSpec,
    leader_voice: int,
    bottom_voice: int,
    key: str,
    mode: str,
    root_pc: int,
    scale: tuple[int, ...],
    upper_open: int,
    start_upper_pl: int,
    target_upper_pl: int,
    lf_first: Fraction,
    lf_last: Fraction,
    cadence_onset: float,
    tail_onset: Fraction,
    bar_length: Fraction,
    figure_history: dict[int, list[str]],
    tracer: Tracer = NULL_TRACER,
) -> _FreeTailLeader:
    """Build the leader tail's endpoint knots, seat it once on them (#0111
    Stage 2.3), and read its leading-tone and figure-target context. Mutates
    `figure_history` in place exactly as the inline block did."""
    ft_l_knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=lf_first, degree=upper_open,
                    pitch_level=start_upper_pl),
        EpisodeKnot(
            onset=lf_last,
            degree=((upper_open - 1 + target_upper_pl) % 7) + 1,
            pitch_level=target_upper_pl,
        ),
    ]
    ft_leader_base_pos: int = (
        spec.opening_octave[leader_voice] * 7 + (upper_open - 1)
    )
    ftl_seat, ftl_comp_lo, ftl_comp_hi, ftl_allowed = seat_voice(
        base_pos=ft_leader_base_pos, knots=ft_l_knots,
        capability=scoring.voice_capability(leader_voice),
        root_pc=root_pc, scale=scale,
    )
    ft_l_lt: list[int | None] = _grid_leading_tone_context(
        grid=leader_free_grid, harmonic_grid=harmonic_grid, frame_key=key,
    )
    ft_l_fig: list[int | None]
    ft_l_contours: dict[Fraction, tuple[int, ...]]
    ft_l_fig, ft_l_contours, _ft_l_anti = _figure_targets(
        knots=ft_l_knots, grid=leader_free_grid,
        harmonic_grid=harmonic_grid, key=key, mode=mode,
        transform_type=tail_l_transform.type,
        phrase_start=TAIL_FIGURE_PHRASE_START,
        phrase_end=TAIL_FIGURE_PHRASE_END,
        cadence_onset=cadence_onset, voice=leader_voice,
        rep_onset=tail_onset, bar_length=bar_length,
        figure_history=figure_history, bass_voice=bottom_voice,
        tracer=tracer,
    )
    return _FreeTailLeader(
        ft_l_knots=ft_l_knots, ft_leader_base_pos=ft_leader_base_pos,
        ftl_seat=ftl_seat, ftl_comp_lo=ftl_comp_lo, ftl_comp_hi=ftl_comp_hi,
        ftl_allowed=ftl_allowed, ft_l_lt=ft_l_lt, ft_l_fig=ft_l_fig,
        ft_l_contours=ft_l_contours,
    )


@dataclass(frozen=True)
class _FreeTailFollower:
    """The realised free-tail voices plus the follower's stored opening frame:
    the leader/follower solver results, the follower's (possibly pedal-swapped)
    grid, and its opening degree/octave."""
    ft_leader: SolverResult
    ft_follower: SolverResult
    follower_free_grid: TransformedGrid
    tail_lower_open_deg: int
    tail_lower_open_oct: int


def _free_tail_pedal_voices(
    ctx_solver: CounterpointSolver,
    ctx_config: SolverConfig,
    spec: EpisodeSpec,
    scoring: Scoring,
    harmonic_grid: HarmonicGrid,
    leader: _FreeTailLeader,
    leader_free_grid: TransformedGrid,
    follower_voice: int,
    key: str,
    mode: str,
    metre: tuple[int, int],
    upper_open: int,
    lower_open: int,
    pl_lo_u: int,
    pl_hi_u: int,
    tail_onset: Fraction,
    episode_end: Fraction,
    bar_length: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> _FreeTailFollower:
    """Realise the free tail over a dominant pedal (Phase H item 4): solve the
    leader solo against the seated frame, hold the follower as a re-struck
    dominant pedal. Returns both voices and the pedal's opening frame."""
    ft_leader_solo: SolverResult | None = ctx_solver.solve_voice(
        config=ctx_config,
        rhythm_grid=list(leader_free_grid.positions),
        knots=leader.ft_l_knots, existing_voice=None,
        pl_low=pl_lo_u, pl_high=pl_hi_u, opening_degree=upper_open,
        metre=metre, mode=mode, leading_tone_per_beat=leader.ft_l_lt,
        figure_targets=leader.ft_l_fig,
        phrase_position_start=_TAIL_PHRASE_START,
        phrase_position_end=_TAIL_PHRASE_END,
        comp_pl_low=leader.ftl_comp_lo, comp_pl_high=leader.ftl_comp_hi,
        allowed_pls=leader.ftl_allowed,
    )
    assert ft_leader_solo is not None, (
        "Solver failed for free tail leader (pedal)"
    )
    ft_follower, follower_grid, p_deg, p_oct = _pedal_follower(
        spec=spec, key=key,
        span_start=tail_onset, span_end=episode_end,
        follower_voice=follower_voice,
        harmonic_grid=harmonic_grid,
        scoring=scoring, bar_length=bar_length,
    )
    tracer.trace_decision(
        f"L2e Episode bar {int(tail_onset / bar_length) + 1}: "
        f"dominant pedal in voice {follower_voice} "
        f"(prep zone, free tail)"
    )
    return _FreeTailFollower(
        ft_leader=ft_leader_solo, ft_follower=ft_follower,
        follower_free_grid=follower_grid,
        tail_lower_open_deg=p_deg, tail_lower_open_oct=p_oct,
    )


@dataclass(frozen=True)
class _FreeTailFollowerFrame:
    """The follower tail's seated frame and figure context for the joint pair
    solve: its endpoint knots, seat compass, figure/anti-planing targets, base
    position, and the seat-adjusted stored opening octave."""
    ft_f_knots: list[EpisodeKnot]
    ft_follower_base_pos: int
    ftf_comp_lo: int
    ftf_comp_hi: int
    ftf_allowed: frozenset[int]
    ft_f_fig: list[int | None]
    ft_f_anti: list[int | None]
    tail_lower_open_oct: int


def _free_tail_follower_setup(
    spec: EpisodeSpec,
    scoring: Scoring,
    harmonic_grid: HarmonicGrid,
    follower_free_grid: TransformedGrid,
    tail_f_transform: TransformSpec,
    leader: _FreeTailLeader,
    follower_voice: int,
    bottom_voice: int,
    key: str,
    mode: str,
    root_pc: int,
    scale: tuple[int, ...],
    lower_open: int,
    start_lower_pl: int,
    target_lower_pl: int,
    ff_first: Fraction,
    ff_last: Fraction,
    cadence_onset: float,
    tail_onset: Fraction,
    bar_length: Fraction,
    tail_lower_open_oct: int,
    figure_history: dict[int, list[str]],
    tracer: Tracer = NULL_TRACER,
) -> _FreeTailFollowerFrame:
    """Build the follower tail's endpoint knots, seat it (#0111 Stage 2.3,
    carrying the seat into its stored opening octave), and read its figure /
    anti-planing targets threaded against the leader's contours (#0095).
    Mutates `figure_history` in place exactly as the inline block did."""
    ft_f_knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=ff_first, degree=lower_open,
                    pitch_level=start_lower_pl),
        EpisodeKnot(
            onset=ff_last,
            degree=((lower_open - 1 + target_lower_pl) % 7) + 1,
            pitch_level=target_lower_pl,
        ),
    ]
    ftf_seat, ftf_comp_lo, ftf_comp_hi, ftf_allowed = seat_voice(
        base_pos=spec.opening_octave[follower_voice] * 7 + (lower_open - 1),
        knots=ft_f_knots,
        capability=scoring.voice_capability(follower_voice),
        root_pc=root_pc, scale=scale,
    )
    ft_f_fig: list[int | None]
    ft_f_anti: list[int | None]
    ft_f_fig, _ft_f_contours, ft_f_anti = _figure_targets(
        knots=ft_f_knots, grid=follower_free_grid,
        harmonic_grid=harmonic_grid, key=key, mode=mode,
        transform_type=tail_f_transform.type,
        phrase_start=TAIL_FIGURE_PHRASE_START,
        phrase_end=TAIL_FIGURE_PHRASE_END,
        cadence_onset=cadence_onset, voice=follower_voice,
        rep_onset=tail_onset, bar_length=bar_length,
        figure_history=figure_history, bass_voice=bottom_voice,
        leader_contours=leader.ft_l_contours, tracer=tracer,
    )
    ft_follower_base_pos: int = (
        spec.opening_octave[follower_voice] * 7 + (lower_open - 1)
    )
    return _FreeTailFollowerFrame(
        ft_f_knots=ft_f_knots, ft_follower_base_pos=ft_follower_base_pos,
        ftf_comp_lo=ftf_comp_lo, ftf_comp_hi=ftf_comp_hi,
        ftf_allowed=ftf_allowed, ft_f_fig=ft_f_fig, ft_f_anti=ft_f_anti,
        tail_lower_open_oct=tail_lower_open_oct + ftf_seat,
    )


def _free_tail_pair_fallback(
    ctx_solver: CounterpointSolver,
    ctx_config: SolverConfig,
    leader: _FreeTailLeader,
    follower: _FreeTailFollowerFrame,
    leader_free_grid: TransformedGrid,
    follower_free_grid: TransformedGrid,
    leader_voice: int,
    top_voice: int,
    key: str,
    mode: str,
    metre: tuple[int, int],
    upper_open: int,
    lower_open: int,
    pl_lo_u: int,
    pl_hi_u: int,
    pl_lo_l: int,
    pl_hi_l: int,
    tail_onset: Fraction,
    bar_length: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> tuple[SolverResult, SolverResult]:
    """#0069 fallback when no clean joint tail solve exists even at a
    full-octave follower window: solve the leader solo (relaxing hard blocks
    only if the strict solo also fails), then the follower as leader-aware
    organum (hard blocks off). Residual verticals are the checker's (D015)."""
    ft_leader_fb: SolverResult | None = ctx_solver.solve_voice(
        config=ctx_config,
        rhythm_grid=list(leader_free_grid.positions),
        knots=leader.ft_l_knots, existing_voice=None,
        pl_low=pl_lo_u, pl_high=pl_hi_u, opening_degree=upper_open,
        metre=metre, mode=mode, leading_tone_per_beat=leader.ft_l_lt,
        figure_targets=leader.ft_l_fig,
        phrase_position_start=_TAIL_PHRASE_START,
        phrase_position_end=_TAIL_PHRASE_END,
        comp_pl_low=leader.ftl_comp_lo, comp_pl_high=leader.ftl_comp_hi,
        allowed_pls=leader.ftl_allowed,
    )
    if ft_leader_fb is None:
        ft_leader_fb = ctx_solver.solve_voice(
            config=ctx_config,
            rhythm_grid=list(leader_free_grid.positions),
            knots=leader.ft_l_knots, existing_voice=None,
            pl_low=pl_lo_u, pl_high=pl_hi_u,
            opening_degree=upper_open,
            metre=metre, mode=mode, leading_tone_per_beat=leader.ft_l_lt,
            figure_targets=leader.ft_l_fig,
            phrase_position_start=_TAIL_PHRASE_START,
            phrase_position_end=_TAIL_PHRASE_END,
            hard_constraints=False,
            comp_pl_low=leader.ftl_comp_lo, comp_pl_high=leader.ftl_comp_hi,
            allowed_pls=leader.ftl_allowed,
        )
    assert ft_leader_fb is not None, (
        "Episode free-tail leader solve failed even with hard "
        "blocks off -- an unstable single-voice solve, not a "
        "feasibility fault (#0069)."
    )
    ft_resamp_degs, ft_resamp_pls = _resample_to_grid(
        result=ft_leader_fb,
        source_grid=list(leader_free_grid.positions),
        target_grid=list(follower_free_grid.positions),
    )
    ft_follower_fb: SolverResult | None = _organum_follower(
        f_grid=follower_free_grid, f_knots=follower.ft_f_knots,
        resampled_degs=ft_resamp_degs,
        resampled_pls=ft_resamp_pls,
        leader_opening=upper_open,
        leader_is_above=(leader_voice == top_voice),
        lower_opening=lower_open,
        pl_low=pl_lo_l, pl_high=pl_hi_l,
        f_chord=None, f_fig=follower.ft_f_fig,
        metre=metre, mode=mode,
        phrase_start=_TAIL_PHRASE_START, phrase_end=_TAIL_PHRASE_END,
        solver=ctx_solver, config=ctx_config,
    )
    assert ft_follower_fb is not None, (
        "Episode free-tail organum follower solve failed even "
        "with hard blocks off (#0069)."
    )
    tail_fallback_msg: str = (
        f"Episode bar {int(tail_onset / bar_length) + 1}: free "
        f"tail joint solve infeasible even at a full-octave "
        f"follower window; fell back to leader-aware organum "
        f"(solo follower, hard blocks off). Residual verticals are "
        f"left to the checker (#0069/#0054, D015)."
    )
    logger.warning(tail_fallback_msg)
    tracer.trace_decision(f"L2e {tail_fallback_msg}")
    return ft_leader_fb, ft_follower_fb


def _free_tail_pair_voices(
    ctx_solver: CounterpointSolver,
    ctx_config: SolverConfig,
    leader: _FreeTailLeader,
    follower: _FreeTailFollowerFrame,
    leader_free_grid: TransformedGrid,
    follower_free_grid: TransformedGrid,
    leader_voice: int,
    follower_voice: int,
    top_voice: int,
    key: str,
    mode: str,
    metre: tuple[int, int],
    upper_open: int,
    lower_open: int,
    pl_lo_u: int,
    pl_hi_u: int,
    pl_lo_l: int,
    pl_hi_l: int,
    tail_onset: Fraction,
    bar_length: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> tuple[SolverResult, SolverResult]:
    """Co-optimise the leader and follower tails via the joint pair solve
    (#0057), escalating the follower's soft-knot window until feasible; on a
    full-octave miss fall back to leader-aware organum (#0069). Returns the
    realised (leader, follower) results."""
    def _solve_tail_pair(
        ft_window: int,
    ) -> tuple[SolverResult, SolverResult] | None:
        return ctx_solver.solve_pair(
            config=ctx_config,
            leader=PairVoiceInput(
                rhythm_grid=list(leader_free_grid.positions),
                knots=leader.ft_l_knots, pl_low=pl_lo_u, pl_high=pl_hi_u,
                opening_degree=upper_open,
                is_above=(leader_voice == top_voice),
                base_pos=leader.ft_leader_base_pos,
                leading_tone_per_beat=leader.ft_l_lt,
                figure_targets=leader.ft_l_fig,
                comp_pl_low=leader.ftl_comp_lo, comp_pl_high=leader.ftl_comp_hi,
                allowed_pls=leader.ftl_allowed,
            ),
            follower=PairVoiceInput(
                rhythm_grid=list(follower_free_grid.positions),
                knots=follower.ft_f_knots, pl_low=pl_lo_l, pl_high=pl_hi_l,
                opening_degree=lower_open,
                is_above=(follower_voice == top_voice),
                base_pos=follower.ft_follower_base_pos,
                figure_targets=follower.ft_f_fig,
                anti_planing_targets=follower.ft_f_anti,
                knot_window=ft_window,
                knot_pull=EPISODE_SOFT_KNOT_PULL,
                knot_soft_last=True,
                comp_pl_low=follower.ftf_comp_lo,
                comp_pl_high=follower.ftf_comp_hi,
                allowed_pls=follower.ftf_allowed,
            ),
            metre=metre, mode=mode,
            phrase_position_start=_TAIL_PHRASE_START,
            phrase_position_end=_TAIL_PHRASE_END,
        )

    escalated_tail: tuple[
        tuple[SolverResult, SolverResult], int
    ] | None = _solve_with_window_escalation(solve=_solve_tail_pair)
    ft_pair: tuple[SolverResult, SolverResult] | None = (
        escalated_tail[0] if escalated_tail is not None else None
    )
    if ft_pair is None:
        return _free_tail_pair_fallback(
            ctx_solver=ctx_solver, ctx_config=ctx_config,
            leader=leader, follower=follower,
            leader_free_grid=leader_free_grid,
            follower_free_grid=follower_free_grid,
            leader_voice=leader_voice, top_voice=top_voice,
            key=key, mode=mode, metre=metre,
            upper_open=upper_open, lower_open=lower_open,
            pl_lo_u=pl_lo_u, pl_hi_u=pl_hi_u,
            pl_lo_l=pl_lo_l, pl_hi_l=pl_hi_l,
            tail_onset=tail_onset, bar_length=bar_length, tracer=tracer,
        )
    return ft_pair
