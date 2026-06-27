"""The directed free-tail phase of the episode renderer.

`_render_free_tail` decorates the outer pair toward the target register after
the sequential repetitions, applies the end-seam contract, and layers the
interior voice against the directed tail (#0081). Every leaf helper it calls
lives in the sibling render_* modules.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from common.constants import (
    EPISODE_SOFT_KNOT_PULL,
    TAIL_FIGURE_PHRASE_END,
    TAIL_FIGURE_PHRASE_START,
)
from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    SolverResult,
    solve_episode_pair,
    solve_episode_voice,
)
from episode.render_grids import (
    _compute_pl_range,
    _get_transform,
    _nearest_pl_for_degrees,
    _resample_to_grid,
    _snap_pl_to_degree,
    _tiled_tail_grid,
    seat_voice,
)
from episode.render_knots import (
    _figure_targets,
    _grid_leading_tone_context,
    _slot_root_third_degrees,
)
from episode.render_middle import (
    _layer_middle_voice,
    _organum_follower,
)
from episode.render_seams import (
    _pedal_anchor,
    _pedal_follower,
    _seam_safe_final_pl,
    _span_is_dominant_prep,
)
from episode.render_solve import _solve_with_window_escalation
from episode.render_types import (
    RepetitionResult,
    _EpisodeContext,
)
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
)
from planner.harmonic_planner import (
    chord_degrees_in_frame,
    natural_scale_pcs,
    slot_at,
)
from tracer import get_tracer
from subject_generator.harmony import diatonic_pos_to_midi

logger: logging.Logger = logging.getLogger(__name__)


def _render_free_tail(
    ctx: _EpisodeContext,
    cumulative_offset: Fraction,
    results: list[RepetitionResult],
    leader_voices: list[int],
    figure_history: dict[int, list[str]],
) -> RepetitionResult | None:
    """Render the directed free tail to one `RepetitionResult`, or None when
    the episode has no free tail (no `target_pitch_level`, no remaining time,
    or no prior repetition to extend). The tail decorates the outer pair and
    directs it toward the target register, then layers the interior voice
    against it (#0081). Reads `results[-1]` / `leader_voices[-1]` for the
    handoff state and the `figure_history` Rule-of-Three accumulator (mutated
    in place); appends nothing -- the caller folds the returned result and the
    carried-forward leader voice into the episode accumulators."""
    spec = ctx.spec
    scoring = ctx.scoring
    bar_length = ctx.bar_length
    metre = ctx.metre
    harmonic_grid = ctx.harmonic_grid
    next_seam = ctx.next_seam
    key = ctx.key
    root_pc = ctx.root_pc
    mode = ctx.mode
    scale = ctx.scale
    transforms = ctx.transforms
    cadence_onset = ctx.cadence_onset
    episode_onset = ctx.episode_onset
    episode_end = ctx.episode_end
    top_voice = ctx.top_voice
    bottom_voice = ctx.bottom_voice
    middle_voices = ctx.middle_voices
    _pair_other = ctx.pair_other

    # 13. Free tail: if target_pitch_level is set and there's remaining
    #     time after the sequential content, fill it with directed
    #     voice-leading toward the target register.
    tail_onset: Fraction = episode_onset + cumulative_offset
    if spec.target_pitch_level is not None and tail_onset < episode_end and results:
        prev: RepetitionResult = results[-1]
        start_upper_pl: int = prev.upper_pitch_levels[-1]
        start_lower_pl: int = prev.lower_pitch_levels[-1]
        target_upper_pl: int = spec.target_pitch_level[0]
        target_lower_pl: int = spec.target_pitch_level[1]

        upper_open: int = ((prev.upper_opening_degree - 1 + start_upper_pl) % 7) + 1
        lower_open: int = ((prev.lower_opening_degree - 1 + start_lower_pl) % 7) + 1

        pl_lo_u, pl_hi_u = _compute_pl_range(
            spec=spec, voice=leader_voices[-1],
            opening_degree=upper_open, key=key,
            instrument_range=(
                scoring.assignments[leader_voices[-1]].sounding_low,
                scoring.assignments[leader_voices[-1]].sounding_high,
            ),
        )
        pl_lo_l, pl_hi_l = _compute_pl_range(
            spec=spec, voice=_pair_other(leader_voices[-1]),
            opening_degree=lower_open, key=key,
            instrument_range=(
                scoring.assignments[_pair_other(leader_voices[-1])].sounding_low,
                scoring.assignments[_pair_other(leader_voices[-1])].sounding_high,
            ),
        )

        # Grids from skeleton durations — keeps the rhythmic profile
        # of the kopfmotiv and CS but with all positions free (no pinned
        # pitches).  Only the two endpoints are knots.
        # #0042: the tail inherits the LAST repetition's rhythm transform
        # (the diminish-class surface the planner chose for the approach),
        # not a hardcoded "original", and the transform's sub-beat pattern
        # is TILED across the whole tail span rather than the span being
        # padded with beat-aligned crotchets (_extend_grid). Forcing
        # crotchets left the directed tail rhythmically dead against the
        # live diminutions immediately before it; the tiled sub-beat grid
        # restores the surface (the figure tiler then shapes its gap).
        tail_l_transform: TransformSpec = _get_transform(
            name=spec.transform_schedule[-1], transforms=transforms,
        )
        tail_f_transform: TransformSpec = _get_transform(
            name=spec.follower_transform_schedule[-1], transforms=transforms,
        )
        leader_free_grid: TransformedGrid = _tiled_tail_grid(
            base_durations=spec.skeleton.upper_durations,
            transform=tail_l_transform,
            tail_onset=tail_onset, episode_end=episode_end,
        )
        # #0024: the follower's tail grid must cover the same span as
        # the leader's — the tiler fills [tail_onset, episode_end] for
        # both, so the lower voice is never left silent for the remainder.
        follower_free_grid: TransformedGrid = _tiled_tail_grid(
            base_durations=spec.skeleton.lower_durations,
            transform=tail_f_transform,
            tail_onset=tail_onset, episode_end=episode_end,
        )

        lf_first: Fraction = leader_free_grid.positions[0][0]
        lf_last: Fraction = leader_free_grid.positions[-1][0]
        ff_first: Fraction = follower_free_grid.positions[0][0]
        ff_last: Fraction = follower_free_grid.positions[-1][0]

        # Functional targets at the joint (Phase H item 3): the
        # directed tail lands on the grid's chord at the episode end —
        # the lower voice on the chord ROOT (root motion argued at the
        # phrase joint), the upper voice on the nearest chord tone.
        # Register intent is preserved: snapping moves a target by at
        # most 3 diatonic steps.
        end_slot = slot_at(grid=harmonic_grid, onset=lf_last)
        end_chord_degrees: frozenset[int] = chord_degrees_in_frame(
            slot=end_slot, frame_key=key,
        )
        frame_pcs: tuple[int, ...] = natural_scale_pcs(key=key)
        target_upper_pl = _nearest_pl_for_degrees(
            pl=target_upper_pl, degrees=end_chord_degrees,
            opening_degree=upper_open,
        )
        if end_slot.root_pc in frame_pcs:
            target_lower_pl = _snap_pl_to_degree(
                pl=target_lower_pl,
                desired_degree=frame_pcs.index(end_slot.root_pc) + 1,
                opening_degree=lower_open,
            )
        else:
            target_lower_pl = _nearest_pl_for_degrees(
                pl=target_lower_pl, degrees=end_chord_degrees,
                opening_degree=lower_open,
            )

        # End-side seam contract (#0008): the tail's final vertical
        # must not complete a D013 parallel into the next stamp's
        # opening (next_seam: the driver renders stamps ahead). Over a
        # pedal the lower pitch is fixed and only the upper target
        # moves; otherwise the upper relaxes across the chord first,
        # and the lower leaves the root only when the upper cannot
        # break the pair. Naturals are compared; the checker stays the
        # authority.
        tail_is_pedal: bool = _span_is_dominant_prep(
            harmonic_grid=harmonic_grid, start=tail_onset, end=episode_end,
        )
        ft_lead_v: int = leader_voices[-1]
        if (
            next_seam is not None
            and ft_lead_v in next_seam
            and _pair_other(ft_lead_v) in next_seam
        ):
            ft_next_up: int = next_seam[ft_lead_v]
            ft_next_lo: int = next_seam[_pair_other(ft_lead_v)]
            ft_upper_base: int = (
                spec.opening_octave[ft_lead_v] * 7 + (upper_open - 1)
            )
            ft_lower_base: int = (
                spec.opening_octave[_pair_other(ft_lead_v)] * 7 + (lower_open - 1)
            )
            ft_tiers: tuple[frozenset[int], ...] = (
                _slot_root_third_degrees(slot=end_slot, frame_key=key),
                end_chord_degrees,
                frozenset(range(1, 8)),
            )
            if tail_is_pedal:
                ftp_deg, ftp_oct = _pedal_anchor(
                    spec=spec, key=key, span_start=tail_onset,
                    follower_voice=_pair_other(ft_lead_v),
                    harmonic_grid=harmonic_grid, scoring=scoring,
                )
                ft_lower_final: int = diatonic_pos_to_midi(
                    pos=ftp_oct * 7 + (ftp_deg - 1),
                    root_pc=root_pc, scale=scale,
                )
            else:
                ft_lower_final = diatonic_pos_to_midi(
                    pos=ft_lower_base + target_lower_pl,
                    root_pc=root_pc, scale=scale,
                )
            ft_upper_final: int = diatonic_pos_to_midi(
                pos=ft_upper_base + target_upper_pl,
                root_pc=root_pc, scale=scale,
            )
            if is_parallel_perfect_pair(
                a1=ft_upper_final, b1=ft_lower_final,
                a2=ft_next_up, b2=ft_next_lo,
            ):
                tail_bar: int = int(tail_onset / bar_length) + 1
                safe_upper: int | None = _seam_safe_final_pl(
                    base_pl=target_upper_pl, opening_degree=upper_open,
                    base_pos=ft_upper_base,
                    other_final_midi=ft_lower_final,
                    next_self_midi=ft_next_up,
                    next_other_midi=ft_next_lo,
                    chord_tiers=ft_tiers,
                    pl_bounds=(pl_lo_u, pl_hi_u),
                    root_pc=root_pc, scale=scale,
                )
                if safe_upper is not None:
                    get_tracer().trace_decision(
                        f"L2e Episode bar {tail_bar}: free-tail upper "
                        f"target pl {target_upper_pl} -> {safe_upper} "
                        f"vetoes the seam parallel into the next stamp "
                        f"(#0008)"
                    )
                    target_upper_pl = safe_upper
                elif not tail_is_pedal:
                    safe_lower: int | None = _seam_safe_final_pl(
                        base_pl=target_lower_pl, opening_degree=lower_open,
                        base_pos=ft_lower_base,
                        other_final_midi=ft_upper_final,
                        next_self_midi=ft_next_lo,
                        next_other_midi=ft_next_up,
                        chord_tiers=ft_tiers,
                        pl_bounds=(pl_lo_l, pl_hi_l),
                        root_pc=root_pc, scale=scale,
                    )
                    if safe_lower is not None:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {tail_bar}: free-tail lower "
                            f"target pl {target_lower_pl} -> {safe_lower} "
                            f"vetoes the seam parallel into the next "
                            f"stamp (#0008)"
                        )
                        target_lower_pl = safe_lower
                    else:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {tail_bar}: end-seam veto "
                            f"unresolved at the free tail; left to the "
                            f"checker (#0008)"
                        )
                else:
                    get_tracer().trace_decision(
                        f"L2e Episode bar {tail_bar}: end-seam veto "
                        f"unresolved over the free-tail pedal; left to "
                        f"the checker (#0008)"
                    )

        # Leader free tail — two endpoint knots, everything else free
        ft_l_knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=lf_first, degree=upper_open,
                        pitch_level=start_upper_pl),
            EpisodeKnot(
                onset=lf_last,
                degree=((upper_open - 1 + target_upper_pl) % 7) + 1,
                pitch_level=target_upper_pl,
            ),
        ]
        # Register authority (#0111 Stage 2.3): seat the tail leader ONCE on its
        # endpoint knots and bound its tail figuration to the seated compass, as
        # the rep loop does. Keyboard: seat == 0 -> inert (byte-identical).
        ft_leader_base_pos: int = (
            spec.opening_octave[leader_voices[-1]] * 7 + (upper_open - 1)
        )
        ftl_seat, ftl_comp_lo, ftl_comp_hi, ftl_allowed = seat_voice(
            base_pos=ft_leader_base_pos, knots=ft_l_knots,
            capability=scoring.voice_capability(leader_voices[-1]),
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
            cadence_onset=cadence_onset, voice=leader_voices[-1],
            rep_onset=tail_onset, bar_length=bar_length,
            figure_history=figure_history, bass_voice=bottom_voice,
        )

        # Follower free tail — a dominant pedal when the whole tail lies
        # inside a prep zone (Phase H item 4), else co-optimised with the
        # leader via the joint pair solve (#0057). The directed tail
        # decorates both voices with diminution exactly like a repetition;
        # the joint solve prevents the sub-beat realised parallels at source
        # (D013/D008/D010), so the old free-tail plain-skeleton repair is
        # gone. The follower's interior knots are soft (#0054) for the rare
        # pinned conflict.
        tail_lower_open_deg: int = lower_open
        tail_lower_open_oct: int = spec.opening_octave[_pair_other(leader_voices[-1])]
        ft_leader: SolverResult
        if tail_is_pedal:
            ft_leader_solo: SolverResult | None = solve_episode_voice(
                rhythm_grid=list(leader_free_grid.positions),
                knots=ft_l_knots, existing_voice=None,
                pl_low=pl_lo_u, pl_high=pl_hi_u, opening_degree=upper_open,
                metre=metre, mode=mode, leading_tone_per_beat=ft_l_lt,
                figure_targets=ft_l_fig,
                phrase_position_start=0.8, phrase_position_end=1.0,
                comp_pl_low=ftl_comp_lo, comp_pl_high=ftl_comp_hi,
                allowed_pls=ftl_allowed,
            )
            assert ft_leader_solo is not None, (
                "Solver failed for free tail leader (pedal)"
            )
            ft_leader = ft_leader_solo
            ft_follower, follower_free_grid, p_deg, p_oct = _pedal_follower(
                spec=spec, key=key,
                span_start=tail_onset, span_end=episode_end,
                follower_voice=_pair_other(leader_voices[-1]),
                harmonic_grid=harmonic_grid,
                scoring=scoring, bar_length=bar_length,
            )
            tail_lower_open_deg = p_deg
            tail_lower_open_oct = p_oct
            get_tracer().trace_decision(
                f"L2e Episode bar {int(tail_onset / bar_length) + 1}: "
                f"dominant pedal in voice {_pair_other(leader_voices[-1])} "
                f"(prep zone, free tail)"
            )
        else:
            ft_f_knots: list[EpisodeKnot] = [
                EpisodeKnot(onset=ff_first, degree=lower_open,
                            pitch_level=start_lower_pl),
                EpisodeKnot(
                    onset=ff_last,
                    degree=((lower_open - 1 + target_lower_pl) % 7) + 1,
                    pitch_level=target_lower_pl,
                ),
            ]
            # Register authority (#0111 Stage 2.3): seat the tail follower too,
            # and carry the seat into its stored opening octave (the pedal branch
            # keeps the pedal anchor).
            ftf_seat, ftf_comp_lo, ftf_comp_hi, ftf_allowed = seat_voice(
                base_pos=spec.opening_octave[_pair_other(leader_voices[-1])] * 7
                + (lower_open - 1),
                knots=ft_f_knots,
                capability=scoring.voice_capability(_pair_other(leader_voices[-1])),
                root_pc=root_pc, scale=scale,
            )
            tail_lower_open_oct = tail_lower_open_oct + ftf_seat
            # #0095: thread the leader's free-tail contours so the
            # follower's tail figuration cannot plane against it either.
            ft_f_fig: list[int | None]
            ft_f_anti: list[int | None]
            ft_f_fig, _ft_f_contours, ft_f_anti = _figure_targets(
                knots=ft_f_knots, grid=follower_free_grid,
                harmonic_grid=harmonic_grid, key=key, mode=mode,
                transform_type=tail_f_transform.type,
                phrase_start=TAIL_FIGURE_PHRASE_START,
                phrase_end=TAIL_FIGURE_PHRASE_END,
                cadence_onset=cadence_onset, voice=_pair_other(leader_voices[-1]),
                rep_onset=tail_onset, bar_length=bar_length,
                figure_history=figure_history, bass_voice=bottom_voice,
                leader_contours=ft_l_contours,
            )
            # Escalate the follower's soft-knot window until feasible: a
            # directed free tail anchors only its endpoints, so a wide-enough
            # window (with the last knot soft, the first the continuity seed)
            # always finds a clean realised surface -- deterministic (A005),
            # no downstream repair.
            # Realised anchor for the follower's register frame (#0059); the
            # leader's was resolved with its seat above.
            ft_follower_base_pos: int = (
                spec.opening_octave[_pair_other(leader_voices[-1])] * 7 + (lower_open - 1)
            )
            def _solve_tail_pair(
                ft_window: int,
            ) -> tuple[SolverResult, SolverResult] | None:
                return solve_episode_pair(
                    leader=PairVoiceInput(
                        rhythm_grid=list(leader_free_grid.positions),
                        knots=ft_l_knots, pl_low=pl_lo_u, pl_high=pl_hi_u,
                        opening_degree=upper_open,
                        is_above=(leader_voices[-1] == 0),
                        base_pos=ft_leader_base_pos,
                        leading_tone_per_beat=ft_l_lt, figure_targets=ft_l_fig,
                        comp_pl_low=ftl_comp_lo, comp_pl_high=ftl_comp_hi,
                        allowed_pls=ftl_allowed,
                    ),
                    follower=PairVoiceInput(
                        rhythm_grid=list(follower_free_grid.positions),
                        knots=ft_f_knots, pl_low=pl_lo_l, pl_high=pl_hi_l,
                        opening_degree=lower_open,
                        is_above=(_pair_other(leader_voices[-1]) == top_voice),
                        base_pos=ft_follower_base_pos,
                        figure_targets=ft_f_fig, anti_planing_targets=ft_f_anti,
                        knot_window=ft_window,
                        knot_pull=EPISODE_SOFT_KNOT_PULL,
                        knot_soft_last=True,
                        comp_pl_low=ftf_comp_lo, comp_pl_high=ftf_comp_hi,
                        allowed_pls=ftf_allowed,
                    ),
                    metre=metre, mode=mode,
                    phrase_position_start=0.8, phrase_position_end=1.0,
                )

            escalated_tail: tuple[
                tuple[SolverResult, SolverResult], int
            ] | None = _solve_with_window_escalation(solve=_solve_tail_pair)
            ft_pair: tuple[SolverResult, SolverResult] | None = (
                escalated_tail[0] if escalated_tail is not None else None
            )
            if ft_pair is None:
                # #0069: no clean joint tail solve even at a full-octave
                # follower window. Solve the leader solo, then the follower as
                # leader-aware organum (hard blocks off) so the tail still
                # renders for diagnosis instead of aborting (D015). Mirrors the
                # rep-loop fallback; residual verticals are the checker's.
                ft_leader_fb: SolverResult | None = solve_episode_voice(
                    rhythm_grid=list(leader_free_grid.positions),
                    knots=ft_l_knots, existing_voice=None,
                    pl_low=pl_lo_u, pl_high=pl_hi_u, opening_degree=upper_open,
                    metre=metre, mode=mode, leading_tone_per_beat=ft_l_lt,
                    figure_targets=ft_l_fig,
                    phrase_position_start=0.8, phrase_position_end=1.0,
                    comp_pl_low=ftl_comp_lo, comp_pl_high=ftl_comp_hi,
                    allowed_pls=ftl_allowed,
                )
                if ft_leader_fb is None:
                    # #0069: relax the tail leader too (hard blocks off) rather
                    # than abort on a feasibility fault (D015), mirroring the
                    # rep loop.
                    ft_leader_fb = solve_episode_voice(
                        rhythm_grid=list(leader_free_grid.positions),
                        knots=ft_l_knots, existing_voice=None,
                        pl_low=pl_lo_u, pl_high=pl_hi_u,
                        opening_degree=upper_open,
                        metre=metre, mode=mode, leading_tone_per_beat=ft_l_lt,
                        figure_targets=ft_l_fig,
                        phrase_position_start=0.8, phrase_position_end=1.0,
                        hard_constraints=False,
                        comp_pl_low=ftl_comp_lo, comp_pl_high=ftl_comp_hi,
                        allowed_pls=ftl_allowed,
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
                    f_grid=follower_free_grid, f_knots=ft_f_knots,
                    resampled_degs=ft_resamp_degs,
                    resampled_pls=ft_resamp_pls,
                    leader_opening=upper_open,
                    leader_is_above=(leader_voices[-1] == 0),
                    lower_opening=lower_open,
                    pl_low=pl_lo_l, pl_high=pl_hi_l,
                    f_chord=None, f_fig=ft_f_fig,
                    metre=metre, mode=mode,
                    phrase_start=0.8, phrase_end=1.0,
                )
                assert ft_follower_fb is not None, (
                    "Episode free-tail organum follower solve failed even "
                    "with hard blocks off (#0069)."
                )
                ft_pair = (ft_leader_fb, ft_follower_fb)
                tail_fallback_msg: str = (
                    f"Episode bar {int(tail_onset / bar_length) + 1}: free "
                    f"tail joint solve infeasible even at a full-octave "
                    f"follower window; fell back to leader-aware organum "
                    f"(solo follower, hard blocks off). Residual verticals are "
                    f"left to the checker (#0069/#0054, D015)."
                )
                logger.warning(tail_fallback_msg)
                get_tracer().trace_decision(f"L2e {tail_fallback_msg}")
            ft_leader, ft_follower = ft_pair

        # Carry the interior voice through the directed free tail (#0081): the
        # tail's outer pair is solved and directed toward its target register,
        # so freeze it and layer the middle against it — the same reactive fill
        # the rep path uses as its fallback. Without this the tail bars sound
        # only two voices (the tenor silence at e.g. bars 17-18). Skipped for a
        # two-voice genre (middle_voices empty) and a pedal tail (which keeps
        # its two-voice texture over the held bass).
        ft_mid_v: int | None = None
        ft_mid_result: SolverResult | None = None
        ft_mid_grid: list[tuple[Fraction, Fraction]] | None = None
        ft_mid_open_deg: int | None = None
        ft_mid_open_oct: int | None = None
        if middle_voices and not tail_is_pedal:
            ft_mid_v = middle_voices[0]
            ft_mid_result, ft_mid_grid, ft_mid_open_deg, ft_mid_open_oct = (
                _layer_middle_voice(
                    middle_voice=ft_mid_v, top_voice=top_voice,
                    leader_voice=leader_voices[-1], leader_result=ft_leader,
                    leader_grid=leader_free_grid,
                    leader_base_pos=(
                        spec.opening_octave[leader_voices[-1]] * 7
                        + (upper_open - 1)
                    ),
                    leader_opening_degree=upper_open,
                    follower_voice=_pair_other(leader_voices[-1]),
                    follower_result=ft_follower, follower_grid=follower_free_grid,
                    follower_base_pos=(
                        tail_lower_open_oct * 7 + (tail_lower_open_deg - 1)
                    ),
                    follower_opening_degree=tail_lower_open_deg,
                    spec=spec, key=key, metre=metre, mode=mode,
                    harmonic_grid=harmonic_grid, scoring=scoring,
                    phrase_start=0.8, phrase_end=1.0,
                )
            )

        tail_result: RepetitionResult = RepetitionResult(
            upper_degrees=ft_leader.degrees,
            upper_pitch_levels=ft_leader.pitch_levels,
            lower_degrees=ft_follower.degrees,
            lower_pitch_levels=ft_follower.pitch_levels,
            upper_grid=leader_free_grid.positions,
            lower_grid=follower_free_grid.positions,
            onset_offset=tail_onset,
            total_cost=ft_leader.total_cost + ft_follower.total_cost,
            upper_opening_degree=upper_open,
            upper_opening_octave=spec.opening_octave[leader_voices[-1]] + ftl_seat,
            lower_opening_degree=tail_lower_open_deg,
            lower_opening_octave=tail_lower_open_oct,
            middle_voice=ft_mid_v if ft_mid_result is not None else None,
            middle_degrees=(
                ft_mid_result.degrees if ft_mid_result is not None else None
            ),
            middle_pitch_levels=(
                ft_mid_result.pitch_levels if ft_mid_result is not None else None
            ),
            middle_grid=(
                tuple(ft_mid_grid) if ft_mid_grid is not None else None
            ),
            middle_opening_degree=ft_mid_open_deg,
            middle_opening_octave=ft_mid_open_oct,
        )
        return tail_result
    return None
