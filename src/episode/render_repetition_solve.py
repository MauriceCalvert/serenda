"""Transform back-off + joint-solve loop for the episode renderer (M008 split).

The rep's solve cascade: for each of the two transform pairs, realise the leader
line, then either take the dominant-prep pedal win or the joint pair-solve win
(#0057 with soft-knot window escalation #0054), or carry on to the next transform.
If NO transform pair yields a clean win, the rep cannot be realised as a clean
two-voice texture under the full sanctioned relaxation, so `_run_transform_loop`
THROWS -- the piece is rejected, never rendered in a degraded organum mode
(L030, no degrade-and-continue; the #0069 organum shadow is deleted).
`_run_transform_loop` holds the `for`/`break` skeleton; `_transform_iteration`
returns the `_LoopStep` verdict it acts on.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import NoReturn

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
    _pl_to_midi,
    seat_voice,
)
from episode.render_knots import (
    _figure_targets,
    _grid_chord_context,
)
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


@dataclass(frozen=True)
class _LoopStep:
    """One transform iteration's verdict for the facade loop. `kind` is
    "continue" (leader infeasible -- try the next transform), "break" (a win --
    stop with `win`), or "carry" (this pair failed the joint solve -- keep
    looping). No transform winning is a rejection, thrown by the facade (L030)."""
    kind: str
    win: _LoopWin | None
    leader_seat: int


def _prep_pedal_win(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    tracer: Tracer,
) -> _LoopWin | None:
    """A dominant-prep rep: pair the solved leader with a held dominant pedal in the
    bass (Phase H item 4).

    Returns None when that held pedal would CROSS the solo-solved leader. Unlike the
    joint solve, this path never co-solves the two lines (`enforce_no_cross`): the
    leader is solved blind to the pedal, against its own compass only, and the pedal
    is seated at the lowest octave of the dominant that fits the follower's register
    (`_pedal_anchor`). A fragment whose tessitura dips past that pedal would seat a
    voice crossing no by-construction gate sees (only the emit gate `_assert_no_
    episode_crossing` would, and it rejects the whole piece). So when the pedal does
    not clear the leader, decline the pedal and let the caller fall through to the
    joint solve -- a fully no-cross-constrained rep -- reducing prep reps on such
    seeds rather than rejecting the piece (L004/#0318/#0015)."""
    p_result, p_grid, p_degree, p_octave = _pedal_follower(
        spec=ctx.spec, key=ctx.key,
        span_start=frame.rep_onset, span_end=frame.rep_end,
        follower_voice=frame.follower_voice,
        harmonic_grid=ctx.harmonic_grid,
        scoring=ctx.scoring, bar_length=ctx.bar_length,
    )
    assert lead.result is not None
    if not _pedal_clears_leader(
        ctx=ctx, frame=frame, sl=sl, lead=lead,
        pedal_degree=p_degree, pedal_octave=p_octave,
    ):
        return None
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


def _pedal_clears_leader(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    pedal_degree: int,
    pedal_octave: int,
) -> bool:
    """True iff the held pedal never crosses the solo-solved leader, in the exact
    shared-body sense the piece checker enforces (piece_checker_crossing._check_voice
    _crossing: the lower-index voice must not sound below the higher-index voice).

    A distinct-body pair (a consort) may invert register freely -- crossing is
    idiomatic there, not a fault -- so the pedal always clears. Otherwise the leader's
    realised natural MIDI is read off the SAME seated anchor the emit path stores
    (render_repetition_store: opening_octave + seat), and the constant pedal off its
    own (degree, octave); the pedal clears iff the lower-index voice stays at or above
    the higher-index voice across the whole line (`>=`; a unison is not a crossing)."""
    assert lead.result is not None
    bodies: dict[int, str] = ctx.scoring.voice_bodies()
    if bodies.get(frame.leader_voice) != bodies.get(frame.follower_voice):
        return True
    leader_base: int = (
        ctx.spec.opening_octave[frame.leader_voice] + lead.seat
    ) * 7 + (sl.upper_opening - 1)
    leader_midis: list[int] = [
        _pl_to_midi(pl=pl, base_pos=leader_base,
                    root_pc=ctx.root_pc, scale=ctx.scale)[2]
        for pl in lead.result.pitch_levels
    ]
    if not leader_midis:
        return True
    pedal_midi: int = _pl_to_midi(
        pl=0, base_pos=pedal_octave * 7 + (pedal_degree - 1),
        root_pc=ctx.root_pc, scale=ctx.scale,
    )[2]
    return _no_crossing(
        leader_midis=leader_midis, pedal_midi=pedal_midi,
        leader_voice=frame.leader_voice, follower_voice=frame.follower_voice,
    )


def _no_crossing(
    *,
    leader_midis: list[int],
    pedal_midi: int,
    leader_voice: int,
    follower_voice: int,
) -> bool:
    """True iff the varying leader line and the constant pedal never cross, in the
    piece checker's index sense (piece_checker_crossing: the LOWER-index voice sounding
    below the higher-index voice is the fault; `<` fires it, so `>=` everywhere clears).

    When the leader is the lower index its whole line must stay at or above the pedal
    (min >= pedal); when the pedal is the lower index the leader must stay at or below
    it (max <= pedal). A unison (`==`) is not a crossing, so the bound is inclusive."""
    if leader_voice < follower_voice:
        return min(leader_midis) >= pedal_midi
    return max(leader_midis) <= pedal_midi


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
            enforce_no_cross=not sl.is_consort,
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


def _transform_iteration(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    l_t: TransformSpec,
    f_t: TransformSpec,
    boundary: PairBoundary | None,
    figure_history: dict[int, list[str]],
    tracer: Tracer,
) -> _LoopStep:
    """One transform pair of the back-off: solve the leader, then either take
    the prep-pedal win, the joint-solve win, or carry on to the next transform.
    Returns the verdict the facade loop acts on."""
    lead: _LeaderLine = _leader_line(
        ctx=ctx, r=r, frame=frame, sl=sl, l_t=l_t,
        figure_history=figure_history, tracer=tracer,
    )
    if lead.result is None:
        return _LoopStep(kind="continue", win=None, leader_seat=lead.seat)
    if frame.is_prep_rep:
        pedal_win: _LoopWin | None = _prep_pedal_win(
            ctx=ctx, r=r, frame=frame, sl=sl, lead=lead, tracer=tracer,
        )
        # None = the pedal would cross the solo-solved leader; fall through to the
        # joint solve below (enforce_no_cross), turning this into a non-pedal rep
        # rather than seating a crossing the emit gate would reject (L004/#0318).
        if pedal_win is not None:
            return _LoopStep(kind="break", win=pedal_win, leader_seat=lead.seat)
    f_grid: TransformedGrid = _follower_rep_grid(
        base_durations=sl.lower_dur, transform=f_t,
        rep_onset=frame.rep_onset, rep_end=frame.rep_end,
        extend=frame.is_last_rep and not frame.has_free_tail, metre=ctx.metre,
    )
    f_knots, _resampled_degs, _resampled_pls = _follower_knots(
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
        win: _LoopWin = _LoopWin(
            leader_result=pair[0], follower_result=pair[1],
            leader_grid=lead.grid, follower_grid=f_grid,
            leader_seat=lead.seat, follower_seat=f_seat, pedal_opening=None,
        )
        return _LoopStep(kind="break", win=win, leader_seat=lead.seat)
    return _LoopStep(kind="carry", win=None, leader_seat=lead.seat)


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
    """The transform back-off: try each transform pair, taking the first clean
    win. If NO pair yields a clean win, the rep cannot be realised as a clean
    two-voice texture under the full sanctioned relaxation -- so throw and reject
    the piece (L030). The degraded organum shadow that used to render here is
    deleted: a degrade-and-continue is forbidden, and the infeasibility is fixed
    at source (subject draw / register seat), not papered over in the render."""
    for l_t, f_t in sl.transform_pairs:
        step: _LoopStep = _transform_iteration(
            ctx=ctx, r=r, frame=frame, sl=sl, l_t=l_t, f_t=f_t,
            boundary=boundary, figure_history=figure_history, tracer=tracer,
        )
        if step.kind == "break":
            assert step.win is not None
            return step.win
    _reject_infeasible_rep(ctx=ctx, r=r, frame=frame)


def _reject_infeasible_rep(
    *, ctx: _EpisodeContext, r: int, frame: _RepFrame,
) -> NoReturn:
    """Reject a rep no transform could realise cleanly (L030, no degrade-and-
    continue). Every transform either left the LEADER solo solve infeasible or
    failed the joint pair solve at every soft-knot window, so no constraint-
    respecting two-voice realisation of the developed subject exists at this bar.
    A common leader-solo cause -- an extended grid whose fabricated tail REPEATED
    the last skeleton pitch (a forbidden cantus repeat, the reject long
    misattributed to a register-blind seat) -- was fixed at source 2026-08-22
    (`chord_resolving_tail`); a reject that survives it is a genuine infeasibility
    of the developed configuration (fragment x transform x transposition x
    register). Fixed at source, never in the render."""
    bar_no: int = int(frame.rep_onset / ctx.bar_length) + 1
    assert False, (
        f"Episode bar {bar_no} (rep {r}): no rhythm transform yields a clean "
        f"two-voice texture -- the leader solo solve was infeasible, or the joint "
        f"pair solve failed at every soft-knot window (the follower free to move a "
        f"full diatonic octave). The developed subject is not two-voice-developable "
        f"at this seated configuration. It is NOT rendered as a degraded organum "
        f"shadow: a degrade-and-continue is forbidden (L030), so the piece is "
        f"REJECTED. Fix at source: draw a two-voice-developable subject (the S12 "
        f"intricacy ladder), or re-examine the developed configuration (fragment x "
        f"transform x transposition x register) -- and re-audition."
    )
