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

from collections.abc import Iterator
from dataclasses import dataclass, replace
from fractions import Fraction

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
from episode.render_refusal import (
    CarrierDecline,
    SolveDecline,
    joint_decline,
    leader_solo_decline,
    transform_attempt_label,
)
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_repetition_lines import (
    _LeaderLine,
    _follower_knots,
    _leader_line,
)
from episode.render_seams import _pedal_follower, prep_zone
from episode.render_solve import _solve_with_window_escalation, fewest_priced, pair_priced
from episode.render_types import _EpisodeContext
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
)
from episode.solver_infeasibility import SolveDeath
from episode.voice_leading import line_clears_constant
from tracer import Tracer
from episode.solver_pair_distinct import parks_on
from theory.metre import beat_length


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
    # The dominant-prep ZONE this rep's follower holds, or None off the pedal path. Every
    # rep inside one zone sounds the same pitch, and the emit path merges them into the one
    # held note the device is (`render_seams.hold_pedals`, #0465) -- so the zone, not the
    # rep, is what has to be carried out of here.
    pedal_zone: tuple[Fraction, Fraction] | None = None
    # Which transform pair realised this rep ("<leader>/<follower>"), for the facade to record
    # (D003, #0377). A refused rep names every transform that declined; a realised one named
    # none, so a composing seed could not be read against a refused one. Diagnostic only: the
    # facade traces it and nothing reads it back, so it decides nothing.
    transform_name: str = ""


@dataclass(frozen=True)
class _LoopStep:
    """One transform iteration's verdict for the facade loop. `kind` is
    "continue" (leader infeasible -- try the next transform), "break" (a win --
    stop with `win`), or "carry" (this pair failed the joint solve -- keep
    looping). No transform winning is a rejection, thrown by the facade (L030);
    a step that did not win carries its `decline`, which the rejection names
    (D003, #0377)."""
    kind: str
    win: _LoopWin | None
    leader_seat: int
    decline: SolveDecline | None = None


def _prep_pedal_win(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    tracer: Tracer,
) -> _LoopWin:
    """A dominant-prep rep: pair the solved leader with a held dominant pedal in the
    bass (Phase H item 4).

    The win is PRICED (`SolverResult.priced` 1 on its leader result) when that held
    pedal would CROSS the solo-solved leader, or a distinct pair's leader parks on it
    (`_pedal_clears_leader`). Unlike the joint solve, this path never co-solves the
    two lines: the leader is solved blind to the pedal, against its own compass only,
    and the pedal is seated at the lowest octave of the dominant that fits the
    follower's register (`_pedal_anchor`), so a fragment whose tessitura dips past
    that pedal crosses it. Crossing is a cost, never a veto (L004 as amended, operator
    ruling 2026-10-07): the caller tries the joint solve first and seats the priced
    pedal only where that solve finds nothing, and the back-off ranks it with the rest
    (L004/#0318/#0015).

    THE HOLD OWNS THE WHOLE STRETCH (operator ruling on #0465): the pedal is anchored at
    the ZONE's opening, never at this repetition's, so every rep of one build-up sounds
    the same pitch and the emit path can merge them into the one held note the device is.
    The zone travels out on the win for that merge."""
    zone_start, zone_end = prep_zone(
        harmonic_grid=ctx.harmonic_grid, onset=frame.rep_onset,
        lo=ctx.episode_onset, hi=ctx.episode_end,
    )
    p_result, p_grid, p_degree, p_octave = _pedal_follower(
        spec=ctx.spec, key=ctx.key, zone_start=zone_start,
        span_start=frame.rep_onset, span_end=frame.rep_end,
        follower_voice=frame.follower_voice,
        harmonic_grid=ctx.harmonic_grid,
        scoring=ctx.scoring,
    )
    assert lead.result is not None
    clears: bool = _pedal_clears_leader(
        ctx=ctx, frame=frame, sl=sl, lead=lead,
        pedal_degree=p_degree, pedal_octave=p_octave,
    )
    if clears:
        tracer.trace_decision(
            f"L2e Episode bar {int(frame.rep_onset / ctx.bar_length) + 1}: "
            f"dominant pedal in voice {frame.follower_voice} "
            f"(prep zone {zone_start}-{zone_end}, rep {r})"
        )
    return _LoopWin(
        leader_result=replace(lead.result, priced=int(not clears)), follower_result=p_result,
        leader_grid=lead.grid, follower_grid=p_grid,
        leader_seat=lead.seat, follower_seat=0,
        pedal_opening=(p_degree, p_octave),
        pedal_zone=(zone_start, zone_end),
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
    shared-body sense the episode emit gate enforces (`render_finalise`, over
    `pair_scope.episode_scope`: the upper part of a same-body pair, by its body's
    declared order, must not sound below the lower).

    A distinct-body pair (a consort) may invert register freely -- crossing is
    idiomatic there, not a fault -- so the pedal clears unless the leader COLLIDES with
    it: parks on the pedal's pitch, one run of attacks, longer than the formation's
    `collision_max_beats` beats (stage M4; the pedal rep bypasses the pair DP's own
    collision veto). Otherwise the leader's
    realised natural MIDI is read off the SAME seated anchor the emit path stores
    (render_repetition_store: opening_octave + seat), and the constant pedal off its
    own (degree, octave); the pedal clears iff the upper of the two (the leader when it
    sits above the pedal's part, `ctx.is_above`) stays at or above the lower across the
    whole line (`>=`; a unison is not a crossing)."""
    assert lead.result is not None
    leader_base: int = (
        sl.leader_anchor_oct + lead.seat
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
    bound: int | None = ctx.collision_beats(frame.leader_voice, frame.follower_voice)
    if bound is not None:
        return not parks_on(leader_midis=leader_midis, grid=lead.grid.positions, pitch=pedal_midi,
                            limit=beat_length(metre=ctx.metre) * bound)
    return line_clears_constant(
        leader_midis=leader_midis, pedal_midi=pedal_midi,
        leader_above=ctx.is_above(frame.leader_voice),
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
    transforms: str,
    tracer: Tracer,
) -> tuple[SolverResult, SolverResult] | SolveDecline:
    """Joint pair solve (#0057) with soft-knot window escalation (2 -> 4 -> 7,
    #0054): the co-optimised (leader, follower) results, or -- when no window
    admits a clean surface against the pinned leader -- the decline naming both
    voices' knots and, per window, where the search emptied (D003, #0377)."""
    _, f_comp_lo, f_comp_hi, f_allowed = f_seat_bounds
    attempts: list[tuple[int, list[SolveDeath]]] = []

    def _solve_rep_pair(
        f_window: int,
    ) -> tuple[SolverResult, SolverResult] | None:
        deaths: list[SolveDeath] = []
        attempts.append((f_window, deaths))
        return ctx.solver.solve_pair(
            config=ctx.config,
            leader=PairVoiceInput(
                rhythm_grid=list(lead.grid.positions), knots=lead.knots,
                pl_low=sl.pl_low_upper, pl_high=sl.pl_high_upper,
                opening_degree=sl.upper_opening,
                is_above=ctx.is_above(frame.leader_voice),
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
                is_above=ctx.is_above(frame.follower_voice),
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
            infeasible_out=deaths,
            enforce_no_cross=not sl.is_consort,
            collision_beats=ctx.collision_beats(frame.leader_voice, frame.follower_voice),
        )

    escalated_pair: tuple[
        tuple[SolverResult, SolverResult], int
    ] | None = _solve_with_window_escalation(solve=_solve_rep_pair, priced=pair_priced)
    if escalated_pair is None:
        return joint_decline(
            path=f"transform {transforms}: joint pair solve", leader_knots=lead.knots,
            follower_knots=f_knots, attempts=attempts,
        )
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
    attempt: int,
    boundary: PairBoundary | None,
    figure_history: dict[int, list[str]],
    tracer: Tracer,
) -> _LoopStep:
    """One transform pair of the back-off: solve the leader, then either take
    the prep-pedal win, the joint-solve win, or carry on to the next transform
    with the decline the rejection names. Returns the verdict the facade loop
    acts on. *attempt* is the pair's position in the back-off, which names it
    apart from an identical pair at the other position (`transform_attempt_label`)."""
    lead: _LeaderLine = _leader_line(
        ctx=ctx, r=r, frame=frame, sl=sl, l_t=l_t,
        figure_history=figure_history, tracer=tracer,
    )
    transforms: str = transform_attempt_label(
        leader=l_t.name, follower=f_t.name, attempt=attempt)
    if lead.result is None:
        return _LoopStep(
            kind="continue", win=None, leader_seat=lead.seat,
            decline=leader_solo_decline(
                path=f"transform {transforms}: leader solo solve", knots=lead.knots,
                deaths=lead.deaths),
        )
    pedal_win: _LoopWin | None = None
    if frame.is_prep_rep:
        pedal_win = replace(_prep_pedal_win(ctx=ctx, r=r, frame=frame, sl=sl, lead=lead, tracer=tracer),
                            transform_name=f"{transforms} (dominant pedal)")
        # A priced pedal (it crosses the solo-solved leader) waits: the joint solve below goes
        # first, turning this into a non-pedal rep, and the pedal seats only where it finds nothing.
        if pedal_win.leader_result.priced == 0:
            return _LoopStep(kind="break", win=pedal_win, leader_seat=lead.seat)
    f_grid: TransformedGrid = _follower_rep_grid(
        base_durations=sl.lower_dur, transform=f_t,
        rep_onset=frame.rep_onset, rep_end=frame.rep_end, metre=ctx.metre,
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
    pair: tuple[SolverResult, SolverResult] | SolveDecline = _joint_solve(
        ctx=ctx, frame=frame, sl=sl, lead=lead, f_grid=f_grid, f_knots=f_knots,
        f_chord=f_chord, f_fig=f_fig, f_anti=f_anti,
        f_seat_bounds=(f_seat, f_comp_lo, f_comp_hi, f_allowed),
        boundary=boundary, transforms=transforms, tracer=tracer,
    )
    if isinstance(pair, SolveDecline):
        # No joint win: the priced pedal, when this is a prep rep, is the step's win (the back-off ranks it).
        return _LoopStep(kind="carry" if pedal_win is None else "break", win=pedal_win, leader_seat=lead.seat,
                         decline=pair)
    win: _LoopWin = _LoopWin(
        leader_result=pair[0], follower_result=pair[1],
        leader_grid=lead.grid, follower_grid=f_grid,
        leader_seat=lead.seat, follower_seat=f_seat, pedal_opening=None,
        transform_name=transforms,
    )
    return _LoopStep(kind="break", win=win, leader_seat=lead.seat)


def _run_transform_loop(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    boundary: PairBoundary | None,
    figure_history: dict[int, list[str]],
    tracer: Tracer,
    declines: tuple[CarrierDecline, ...],
) -> tuple[_LoopWin | None, tuple[CarrierDecline | SolveDecline, ...]]:
    """The transform back-off: try each transform pair, taking the first clean
    win -- a win whose pair solve PRICED no fault (`SolverResult.priced`, operator
    ruling 2026-10-07: a warning kind is paid for, never pruned). A priced win does
    not end the back-off, a later transform may avoid it; when every win is priced
    the fewest is returned, the earliest on a tie (the search's best-ranked result).
    Returns that win, or None when no transform yields one, with every path that
    declined: the certified *declines* the caller tried first, then each transform's
    (D003, #0377). The caller refuses the rep when nothing at all seats (L030,
    `render_refusal.reject_infeasible_rep`); the degraded organum shadow that used to
    render here is deleted: a degrade-and-continue is forbidden."""
    tried: list[CarrierDecline | SolveDecline] = list(declines)

    def _wins() -> Iterator[_LoopWin]:
        for attempt, (l_t, f_t) in enumerate(sl.transform_pairs):
            step: _LoopStep = _transform_iteration(
                ctx=ctx, r=r, frame=frame, sl=sl, l_t=l_t, f_t=f_t, attempt=attempt,
                boundary=boundary, figure_history=figure_history, tracer=tracer,
            )
            if step.win is not None:
                yield step.win
                continue
            assert step.decline is not None, f"a {step.kind!r} transform step carries no decline"
            tried.append(step.decline)

    win: _LoopWin | None = fewest_priced(_wins(), priced=lambda w: w.leader_result.priced)
    return win, tuple(tried)
