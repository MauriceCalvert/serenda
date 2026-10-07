"""Leader/follower voice realisation for the directed free tail.

The tail CONTINUES the last repetition's line in the frame it inherits (#0472),
so neither voice is re-seated: each is bounded by its playable band in that
frame (`_FreeTailOpenings.compass_*`) and its two endpoint knots are asserted to
lie inside it -- the first is a note that has already sounded, and a whole-octave
seat would teleport it. The leader is figured against the tiled tail grid; the
follower is a dominant pedal when the whole tail lies inside a
prep zone (Phase H item 4), else co-optimised with the leader via the joint
pair solve (#0057). When that solve is infeasible even at a full-octave follower
window the tail cannot be realised cleanly, so it is REJECTED (thrown) -- the
former leader-aware organum fallback (#0069) is deleted, a degrade-and-continue
being forbidden (L030). These helpers are pure -- values in by keyword, realised
voices out -- so the facade keeps the single function's exact control flow.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants import EPISODE_SOFT_KNOT_PULL
from common.domain import EpisodeSpec, HarmonicGrid, Scoring
from counterpoint_solver import CounterpointSolver
from episode.episode_solver import EpisodeKnot, PairVoiceInput, SolverResult
from episode.render_grids import PlCompass
from episode.render_knots import _figure_targets, _grid_leading_tone_context
from episode.render_refusal import joint_decline, refusal_detail
from episode.render_seams import _pedal_follower
from episode.render_solve import _solve_with_window_escalation, pair_priced
from episode.solver_infeasibility import SolveDeath
from episode.rhythm_transform import TransformSpec, TransformedGrid
from episode.solver_types import SolverConfig
from common.constants import TAIL_FIGURE_PHRASE_END, TAIL_FIGURE_PHRASE_START
from theory.harmony import diatonic_pos_to_midi
from tracer import NULL_TRACER, Tracer

# The free tail's directed phrase window: the tail decorates the approach to
# the episode joint, so every solve runs at the phrase's end (0.8 -> 1.0).
_TAIL_PHRASE_START: float = 0.8
_TAIL_PHRASE_END: float = 1.0


def _assert_continues_in_compass(
    knots: list[EpisodeKnot],
    compass: PlCompass,
    base_pos: int,
    voice: int,
    root_pc: int,
    scale: tuple[int, ...],
    tail_bar: int,
) -> None:
    """Refuse a free-tail knot outside the voice's playable band in the tail's INHERITED frame.

    The tail continues the last repetition's line, so it is never re-seated (#0472): its first
    knot is that line's last SOUNDED note, and a whole-octave seat -- the only thing that could
    pull a stray knot back into compass -- moves every knot, the sounded one included. That is
    how a chord snap past the keyboard's top F6 once seated a tail an octave down and dropped its
    E4 start to E3 under the bass's G3 pedal. By construction this never fires: the start knot
    sounded in compass, and every target mover chooses inside the band (`_free_tail_snap_targets`
    among the playable levels, the #0008 seam relaxation inside the window `_free_tail_openings`
    keeps inside it). The band is the compass span a seat reads; a natural brass's in-series set
    is the solve's own `allowed_pls` bound."""
    comp_low, comp_high, _allowed = compass
    for knot in knots:
        midi: int = diatonic_pos_to_midi(
            pos=base_pos + knot.pitch_level, root_pc=root_pc, scale=scale)
        assert comp_low <= knot.pitch_level <= comp_high, (
            f"Episode free tail at bar {tail_bar}: v{voice}'s knot at onset {knot.onset}, "
            f"pl {knot.pitch_level} (MIDI {midi}), "
            f"lies outside its playable band [{comp_low}, {comp_high}] in the frame the tail "
            f"inherits from the last repetition (#0472). The tail CONTINUES that line and is never "
            f"re-seated -- a whole-octave seat would move its first knot, a note already sounded. "
            f"A START knot here means the repetition sounded out of compass: fix its seat "
            f"(`seat_voice`). An END knot means a target mover chose a level the voice cannot play: "
            f"fix `_free_tail_snap_targets` or the #0008 seam relaxation, which choose inside "
            f"`_FreeTailOpenings.compass_*` -- never re-seat the tail."
        )


@dataclass(frozen=True)
class _FreeTailLeader:
    """The leader tail's inherited frame and figure context: its two endpoint
    knots, its playable band, the leading-tone-per-beat and figure targets, the
    leader's own contours (threaded to the follower), and its base position."""
    ft_l_knots: list[EpisodeKnot]
    ft_leader_base_pos: int
    ftl_comp_lo: int
    ftl_comp_hi: int
    ftl_allowed: frozenset[int] | None
    ft_l_lt: list[int | None]
    ft_l_fig: list[int | None]
    ft_l_contours: dict[Fraction, tuple[int, ...]]


def _free_tail_leader_setup(
    spec: EpisodeSpec,
    compass: PlCompass,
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
    upper_open_oct: int,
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
    """Build the leader tail's endpoint knots, bound it by its playable band in
    the inherited frame (*compass*, `_free_tail_openings`) with both knots asserted
    inside it -- never re-seated, since its first knot already sounded -- and read
    its leading-tone and figure-target context. Mutates
    `figure_history` in place exactly as the inline block did. The frame octave
    is the PREVIOUS REP's stored opening octave (*upper_open_oct*) -- the line's
    register frame the emit reads (#0111 Stage 2.3) -- not the planner's
    `opening_octave`: a rep seated in its own band (the arpeggio carrier) stores
    the octave number of its first note, which need not be the planner's, and a
    tail re-based on the planner's number started an octave off its rep
    (bar23_register). Byte-identical for a rep that stores the planner's."""
    ft_l_knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=lf_first, degree=upper_open,
                    pitch_level=start_upper_pl),
        EpisodeKnot(
            onset=lf_last,
            degree=((upper_open - 1 + target_upper_pl) % 7) + 1,
            pitch_level=target_upper_pl,
        ),
    ]
    ft_leader_base_pos: int = upper_open_oct * 7 + (upper_open - 1)
    _assert_continues_in_compass(
        knots=ft_l_knots, compass=compass, base_pos=ft_leader_base_pos,
        voice=leader_voice, root_pc=root_pc, scale=scale,
        tail_bar=int(tail_onset / bar_length) + 1,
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
        ftl_comp_lo=compass[0], ftl_comp_hi=compass[1],
        ftl_allowed=compass[2], ft_l_lt=ft_l_lt, ft_l_fig=ft_l_fig,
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
    leader solo against the seated frame, hold the follower as ONE held
    dominant pedal. Returns both voices and the pedal's opening frame.

    The tail IS its own zone here: it runs from `tail_onset` to the episode's end and no
    repetition follows it, so its opening is the anchor and the single emitted note needs
    no merge (#0465). It used to be re-struck once a bar on the promise that the
    suspension tie would join them; since #0037 that tie tests what a suspension IS, and
    a consonant pedal is not one, so nothing has joined them."""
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
        # Over a static pedal gap the loop is the cheapest line: the solve refuses to close one
        # (episode_renderer_v2.md S4.6a).
        forbid_figure_loops=True,
    )
    assert ft_leader_solo is not None, (
        "Solver failed for free tail leader (pedal)"
    )
    ft_follower, follower_grid, p_deg, p_oct = _pedal_follower(
        spec=spec, key=key, zone_start=tail_onset,
        span_start=tail_onset, span_end=episode_end,
        follower_voice=follower_voice,
        harmonic_grid=harmonic_grid,
        scoring=scoring,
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
    """The follower tail's inherited frame and figure context for the joint pair
    solve: its endpoint knots, playable band, figure/anti-planing targets and base
    position. Its stored opening octave is the repetition's own -- never re-seated."""
    ft_f_knots: list[EpisodeKnot]
    ft_follower_base_pos: int
    ftf_comp_lo: int
    ftf_comp_hi: int
    ftf_allowed: frozenset[int] | None
    ft_f_fig: list[int | None]
    ft_f_anti: list[int | None]


def _free_tail_follower_setup(
    compass: PlCompass,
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
    lower_open_oct: int,
    start_lower_pl: int,
    target_lower_pl: int,
    ff_first: Fraction,
    ff_last: Fraction,
    cadence_onset: float,
    tail_onset: Fraction,
    bar_length: Fraction,
    figure_history: dict[int, list[str]],
    tracer: Tracer = NULL_TRACER,
) -> _FreeTailFollowerFrame:
    """Build the follower tail's endpoint knots, bound it by its playable band in
    the inherited frame (*compass*, `_free_tail_openings`) with both knots asserted
    inside it -- never re-seated, since its first knot already sounded, so its
    stored opening octave stays the repetition's -- and read its figure /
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
    ft_follower_base_pos: int = lower_open_oct * 7 + (lower_open - 1)
    _assert_continues_in_compass(
        knots=ft_f_knots, compass=compass, base_pos=ft_follower_base_pos,
        voice=follower_voice, root_pc=root_pc, scale=scale,
        tail_bar=int(tail_onset / bar_length) + 1,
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
    return _FreeTailFollowerFrame(
        ft_f_knots=ft_f_knots, ft_follower_base_pos=ft_follower_base_pos,
        ftf_comp_lo=compass[0], ftf_comp_hi=compass[1],
        ftf_allowed=compass[2], ft_f_fig=ft_f_fig, ft_f_anti=ft_f_anti,
    )


def _free_tail_pair_voices(
    ctx_solver: CounterpointSolver,
    ctx_config: SolverConfig,
    leader: _FreeTailLeader,
    follower: _FreeTailFollowerFrame,
    leader_free_grid: TransformedGrid,
    follower_free_grid: TransformedGrid,
    leader_is_above: bool,
    follower_is_above: bool,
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
    collision_beats: int | None = None,
    tracer: Tracer = NULL_TRACER,
) -> tuple[SolverResult, SolverResult]:
    """Co-optimise the leader and follower tails via the joint pair solve
    (#0057), escalating the follower's soft-knot window until feasible. A
    full-octave miss REJECTS the piece (L030; the leader-aware organum fallback,
    #0069, is deleted), naming both voices' pinned knots and, per window, where
    the solver's search emptied and which hard constraints emptied it (D003,
    #0377). Returns the realised (leader, follower) results.

    *collision_beats* (the formation's bound on a distinct-body pair, None on a shared one,
    `_EpisodeContext.collision_beats`) selects the pair solve's rules: a shared pair's
    crossing price steers the directed tail around a crossing; a distinct pair crosses
    freely under the collision price (stage M4; both costs since 2026-10-07, the tail the
    fewest-priced window). `leader_is_above` / `follower_is_above`
    are each line's side of the other, which the caller reads off the planned pair's
    orientation (`_EpisodeContext.is_above`, `Formation.partner_side`)."""
    # Each window tried, with the deaths the solver reported at it -- read only on a rejection.
    attempts: list[tuple[int, list[SolveDeath]]] = []

    def _solve_tail_pair(
        ft_window: int,
    ) -> tuple[SolverResult, SolverResult] | None:
        deaths: list[SolveDeath] = []
        attempts.append((ft_window, deaths))
        return ctx_solver.solve_pair(
            config=ctx_config,
            leader=PairVoiceInput(
                rhythm_grid=list(leader_free_grid.positions),
                knots=leader.ft_l_knots, pl_low=pl_lo_u, pl_high=pl_hi_u,
                opening_degree=upper_open,
                is_above=leader_is_above,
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
                is_above=follower_is_above,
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
            infeasible_out=deaths,
            enforce_no_cross=collision_beats is None,
            collision_beats=collision_beats,
        )

    escalated_tail: tuple[
        tuple[SolverResult, SolverResult], int
    ] | None = _solve_with_window_escalation(solve=_solve_tail_pair, priced=pair_priced)
    ft_pair: tuple[SolverResult, SolverResult] | None = (
        escalated_tail[0] if escalated_tail is not None else None
    )
    assert ft_pair is not None, (
        f"Episode free tail at bar {int(tail_onset / bar_length) + 1}: the "
        f"directed tail could not be co-optimised as a clean two-voice texture "
        f"-- the joint pair solve was infeasible even at a full-octave follower "
        f"knot window. The tail is NOT rendered as a degraded leader-aware "
        f"organum: a degrade-and-continue is forbidden (L030), so the piece is "
        f"REJECTED. Fix at source (subject draw / register seat), not in the "
        f"render -- and re-audition."
        + refusal_detail(declines=[joint_decline(
            path="directed free tail: joint pair solve", leader_knots=leader.ft_l_knots,
            follower_knots=follower.ft_f_knots, attempts=attempts)], metre=metre)
    )
    return ft_pair
