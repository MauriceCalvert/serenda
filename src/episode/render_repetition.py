"""The per-repetition phase of the episode renderer.

`_render_repetition` realises one episode repetition to a `RepetitionResult`
plus the accumulator updates the caller folds in. It owns the transform
back-off, the pedal/joint-3/pair/organum solve cascade and the seam contracts;
every leaf helper it calls lives in the sibling render_* modules.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from common.constants import (
    EPISODE_SOFT_KNOT_PULL,
    EPISODE_SOFT_KNOT_WINDOW,
)
from common.domain import Instrument
from episode.episode_solver import (
    PairBoundary,
    PairVoiceInput,
    SolverResult,
    solve_episode_pair,
    solve_episode_voice,
)
from episode.render_grids import (
    _compute_pl_range,
    _extend_grid,
    _follower_rep_grid,
    _get_transform,
    _slice_lower_to_span,
    _transpose_voice,
    seat_voice,
)
from episode.render_knots import (
    _build_knots,
    _figure_targets,
    _grid_chord_context,
    _grid_leading_tone_context,
    _octave_shift_if_needed,
    _uncrossed_opening_knots,
)
from episode.render_middle import (
    _layer_middle_voice,
    _organum_follower,
    _prepare_follower,
    _solve_three_voice_joint,
)
from episode.render_seams import (
    _end_seam_chord_tiers,
    _end_seam_follower_knots,
    _pedal_anchor,
    _pedal_follower,
    _seam_safe_final_pl,
    _span_is_dominant_prep,
)
from episode.render_solve import _solve_with_window_escalation
from episode.render_types import (
    RepetitionResult,
    StartSeam,
    _EpisodeContext,
    _RepetitionOutput,
)
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)
from episode.voice_leading import is_crossed
from tracer import get_tracer
from subject_generator.harmony import (
    diatonic_pos_to_midi,
    wrap_degree,
)

logger: logging.Logger = logging.getLogger(__name__)


def _render_repetition(
    ctx: _EpisodeContext,
    r: int,
    cumulative_offset: Fraction,
    figure_history: dict[int, list[str]],
) -> _RepetitionOutput:
    """Render one episode repetition to a `RepetitionResult` plus the
    accumulator updates the caller folds in (the pure-core ruling): the
    resolved `leader_voice` and the cumulative-offset `advance`. Reads only
    the frozen `ctx`, the repetition index `r`, the running
    `cumulative_offset`, and the `figure_history` Rule-of-Three accumulator
    (mutated in place via the figure selectors, then carried forward by the
    caller). No episode-loop state is mutated through closure."""
    spec = ctx.spec
    scoring = ctx.scoring
    bar_length = ctx.bar_length
    metre = ctx.metre
    harmonic_grid = ctx.harmonic_grid
    prev_seam = ctx.prev_seam
    next_seam = ctx.next_seam
    key = ctx.key
    root_pc = ctx.root_pc
    mode = ctx.mode
    scale = ctx.scale
    transforms = ctx.transforms
    cadence_onset = ctx.cadence_onset
    statement_span = ctx.statement_span
    exchange_at = ctx.exchange_at
    episode_onset = ctx.episode_onset
    episode_end = ctx.episode_end
    top_voice = ctx.top_voice
    bottom_voice = ctx.bottom_voice
    middle_voices = ctx.middle_voices
    _pair_other = ctx.pair_other

    # Determine leader for this repetition
    leader_voice: int = (
        spec.lead_voice if r < exchange_at else _pair_other(spec.lead_voice)
    )
    follower_voice: int = _pair_other(leader_voice)

    rep_onset: Fraction = episode_onset + cumulative_offset
    # F4b: the contrapuntal-function row governing the phrase this rep falls in
    # (one function per voice/slot), or None for the keyboard / duet path (no
    # schedule -> the joint solve realises every voice as lead, byte-identical).
    func_row: tuple[str, ...] | None = (
        ctx.function_plan.row_at(rep_onset)
        if ctx.function_plan is not None else None
    )
    is_last_rep: bool = (r == spec.repetition_count - 1)
    has_free_tail: bool = spec.target_pitch_level is not None
    rep_end: Fraction = min(
        episode_end if is_last_rep and not has_free_tail else rep_onset + statement_span,
        episode_end,
    )
    n_notes: int = spec.fragmentation_schedule[r]

    # A repetition lying wholly inside a dominant-prep zone gets a
    # pedal follower (Phase H item 4) — and the pedal belongs in
    # the BASS: when the planned leader is the lower voice, roles
    # swap for this repetition so the sequence material rides above
    # the dominant pedal, not under it.
    is_prep_rep: bool = _span_is_dominant_prep(
        harmonic_grid=harmonic_grid, start=rep_onset, end=rep_end,
    )
    if is_prep_rep and follower_voice != bottom_voice:
        leader_voice, follower_voice = follower_voice, leader_voice

    # --- Normal skeleton-driven repetition ---

    # 1. Fragmentation: slice skeleton
    upper_deg: tuple[int, ...] = spec.skeleton.upper_degrees[:n_notes]
    upper_dur: tuple[Fraction, ...] = spec.skeleton.upper_durations[:n_notes]
    upper_pls: tuple[int, ...] = spec.skeleton.upper_pitch_levels[:n_notes]

    upper_span: Fraction = sum(upper_dur, Fraction(0))
    lower_deg, lower_dur, lower_pls = _slice_lower_to_span(
        skeleton=spec.skeleton, target_span=upper_span,
    )

    # 2. Transpose + register drift
    trans: int = spec.transposition_interval * r + spec.pl_offset
    upper_deg_t, upper_pls_t = _transpose_voice(
        degrees=upper_deg, pitch_levels=upper_pls, diatonic_steps=trans,
    )
    lower_deg_t, lower_pls_t = _transpose_voice(
        degrees=lower_deg, pitch_levels=lower_pls, diatonic_steps=trans,
    )

    # 3. Rhythm transforms from planner-provided schedules.
    leader_transform: TransformSpec = _get_transform(
        name=spec.transform_schedule[r], transforms=transforms,
    )
    follower_transform: TransformSpec = _get_transform(
        name=spec.follower_transform_schedule[r], transforms=transforms,
    )
    original_transform: TransformSpec = _get_transform(
        name="original", transforms=transforms,
    )

    # 4. Pitch-level ranges (independent of transform)
    upper_opening = upper_deg_t[0]
    lower_opening = lower_deg_t[0]
    pl_low_upper, pl_high_upper = _compute_pl_range(
        spec=spec, voice=leader_voice,
        opening_degree=upper_opening, key=key,
        instrument_range=(
            scoring.assignments[leader_voice].sounding_low,
            scoring.assignments[leader_voice].sounding_high,
        ),
    )
    pl_low_lower, pl_high_lower = _compute_pl_range(
        spec=spec, voice=follower_voice,
        opening_degree=lower_opening, key=key,
        instrument_range=(
            scoring.assignments[follower_voice].sounding_low,
            scoring.assignments[follower_voice].sounding_high,
        ),
    )
    phrase_start = r / max(spec.repetition_count, 1)
    phrase_end = (r + 1) / max(spec.repetition_count, 1)

    # Seam contract anchors (#0008): the boundary vetoes convert
    # pitch levels with the same anchors _degrees_to_notes uses
    # (spec.opening_octave), so the vetoed verticals are the
    # naturals that will actually sound.
    # The planner's opening octave is the UNSEATED anchor (the seam/boundary
    # vetoes below run in this frame). The capability-first REGISTER AUTHORITY
    # (#0111 Stage 2.3) seats each outer voice ONCE on its built knots further
    # below (`_seat_voice`), after the knots and seams are fixed: the whole-octave
    # seat moves from the post-solve emit (`_anchor_pos_in_compass`, now a read)
    # to this single pre-solve decision, so the solver bound, the realised line
    # and the stored octave all share ONE seated frame. Keyboard: the wide
    # body-union compass already contains the line, so the seat is a zero shift
    # and the anchor is unchanged (byte-identical).
    leader_base_pos: int = (
        spec.opening_octave[leader_voice] * 7 + (upper_opening - 1)
    )
    follower_base_pos: int = (
        spec.opening_octave[follower_voice] * 7 + (lower_opening - 1)
    )
    leader_cap = scoring.voice_capability(leader_voice)
    follower_cap = scoring.voice_capability(follower_voice)
    # A consort scores each voice on its OWN physical body (distinct compasses);
    # a keyboard rides ONE body (both hands share the harpsichord). The
    # capability-first register authority (#0111) owns register on a consort, so
    # the keyboard-era seed-uncross corrector (`_uncrossed_opening_knots`) is
    # skipped there -- on a narrow body its whole-octave seed shift drove the
    # line off-compass (the bar-10 dive). On the keyboard (single body) it is
    # KEPT verbatim: its per-seed shifts are load-bearing and the wide compass
    # absorbs them, so the keyboard stays byte-identical ("reduce to identity
    # when forces is None", #0111 / phasea.md).
    is_consort: bool = len(set(scoring.voice_bodies().values())) > 1
    # Seat / capability-bound defaults (#0111 Stage 2.3): 0 / None = unseated,
    # unbounded -- the byte-identical fallback the pedal / organum paths keep
    # (their held-bass / solo-fallback lines are not skeleton sequences the
    # register authority reshapes). The main skeleton path overwrites these once
    # each voice's knots are built.
    l_seat: int = 0
    f_seat: int = 0
    l_comp_lo: int | None = None
    l_comp_hi: int | None = None
    l_allowed: frozenset[int] | None = None
    f_comp_lo: int | None = None
    f_comp_hi: int | None = None
    f_allowed: frozenset[int] | None = None

    # Cross-rep boundary (#0023, prevention at source): the next rep's
    # opening is the transposed skeleton, fixed and outside this rep's
    # grid, so the per-rep joint solve cannot see a trailing figure that
    # parallels into it. Compute that opening's realised pitch (same
    # base_pos + pl formula the renderer realises with) and hand it to the
    # solve, which vetoes a final vertical that would parallel into it.
    # Skipped when this rep is a pedal rep or the NEXT rep swaps
    # leader/follower roles (a dominant-prep rep) -- the voice alignment
    # would differ; those rarer boundaries fall to the checker.
    boundary: PairBoundary | None = None
    if not is_prep_rep and r < spec.repetition_count - 1:
        next_onset: Fraction = rep_onset + (
            statement_span * 2 if leader_transform.type == "augment"
            else statement_span
        )
        next_prep: bool = _span_is_dominant_prep(
            harmonic_grid=harmonic_grid,
            start=next_onset, end=next_onset + statement_span,
        )
        if not (next_prep and follower_voice != bottom_voice):
            next_trans: int = spec.transposition_interval * (r + 1) + spec.pl_offset
            n_up_deg, n_up_pls = _transpose_voice(
                degrees=upper_deg, pitch_levels=upper_pls,
                diatonic_steps=next_trans,
            )
            n_lo_deg, n_lo_pls = _transpose_voice(
                degrees=lower_deg, pitch_levels=lower_pls,
                diatonic_steps=next_trans,
            )
            boundary = PairBoundary(
                next_leader_midi=diatonic_pos_to_midi(
                    pos=spec.opening_octave[leader_voice] * 7
                    + (n_up_deg[0] - 1) + n_up_pls[0],
                    root_pc=root_pc, scale=scale,
                ),
                next_follower_midi=diatonic_pos_to_midi(
                    pos=spec.opening_octave[follower_voice] * 7
                    + (n_lo_deg[0] - 1) + n_lo_pls[0],
                    root_pc=root_pc, scale=scale,
                ),
                leader_base_pos=leader_base_pos,
                follower_base_pos=follower_base_pos,
                root_pc=root_pc, scale=scale,
            )
    elif (
        is_last_rep and not has_free_tail and next_seam is not None
        and not is_prep_rep
        and leader_voice in next_seam and follower_voice in next_seam
    ):
        # The last repetition abuts the NEXT SECTION; its opening
        # (next_seam) is the fixed boundary the final vertical must not
        # parallel into (#0008). The joint solve's soft last knot would
        # otherwise undo the end-seam knot veto.
        boundary = PairBoundary(
            next_leader_midi=next_seam[leader_voice],
            next_follower_midi=next_seam[follower_voice],
            leader_base_pos=leader_base_pos,
            follower_base_pos=follower_base_pos,
            root_pc=root_pc, scale=scale,
        )

    def _start_seam_for(leader_res: SolverResult) -> StartSeam | None:
        """Start-side contract: only the episode's FIRST repetition
        abuts the previous section. Skipped when the previous section
        did not sound both voices of this pair (e.g. a voice that has
        not yet entered): there is no vertical to parallel against."""
        if (
            r != 0 or prev_seam is None
            or leader_voice not in prev_seam
            or follower_voice not in prev_seam
        ):
            return None
        return StartSeam(
            prev_leader_midi=prev_seam[leader_voice],
            prev_follower_midi=prev_seam[follower_voice],
            leader_first_midi=diatonic_pos_to_midi(
                pos=leader_base_pos + leader_res.pitch_levels[0],
                root_pc=root_pc, scale=scale,
            ),
            follower_base_pos=follower_base_pos,
        )

    # 5. Solve both voices.  If either fails, back off both to original.
    pedal_opening: tuple[int, int] | None = None
    transform_pairs: list[tuple[TransformSpec, TransformSpec]] = [
        (leader_transform, follower_transform),
        (original_transform, original_transform),
    ]
    leader_result = None
    follower_result = None
    leader_grid: TransformedGrid | None = None
    follower_grid: TransformedGrid | None = None
    # #0069: the organum fallback captured from the first feasible-leader
    # transform whose joint solve fails, applied only if EVERY transform
    # pair fails (a clean joint solve on any pair still wins).
    organum: tuple[
        SolverResult, SolverResult, TransformedGrid, TransformedGrid
    ] | None = None
    # Approach A (#0081): when this rep solves three co-equal voices the
    # joint solve produces the middle line here; the post-loop layering is
    # then skipped. None => 2-voice rep, or the joint was infeasible and
    # fell back to the pair + reactive layer.
    joint_middle: tuple[
        int, SolverResult, list[tuple[Fraction, Fraction]], int, int
    ] | None = None

    for l_t, f_t in transform_pairs:
        # Leader
        l_grid: TransformedGrid = apply_transform(
            base_durations=upper_dur, transform=l_t,
            onset_offset=rep_onset,
        )
        l_grid = _extend_grid(grid=l_grid, target_end=rep_end, metre=metre)
        tail_deg: int | None = None
        tail_pl: int | None = None
        if len(l_grid.positions) > len(upper_dur):
            tail_deg = wrap_degree(d=upper_deg_t[-1] + spec.transposition_interval)
            tail_pl = upper_pls_t[-1] + spec.transposition_interval
            if (
                is_prep_rep and is_last_rep and not has_free_tail
                and next_seam is not None
                and leader_voice in next_seam and follower_voice in next_seam
            ):
                # End-side seam contract over a pedal (#0008): the
                # lower pitch is the fixed pedal, so the leader's
                # tail knot is the only veto point at this seam.
                p_deg_a, p_oct_a = _pedal_anchor(
                    spec=spec, key=key, span_start=rep_onset,
                    follower_voice=follower_voice,
                    harmonic_grid=harmonic_grid, scoring=scoring,
                )
                pedal_midi: int = diatonic_pos_to_midi(
                    pos=p_oct_a * 7 + (p_deg_a - 1),
                    root_pc=root_pc, scale=scale,
                )
                tail_midi: int = diatonic_pos_to_midi(
                    pos=leader_base_pos + tail_pl,
                    root_pc=root_pc, scale=scale,
                )
                if is_parallel_perfect_pair(
                    a1=tail_midi, b1=pedal_midi,
                    a2=next_seam[leader_voice],
                    b2=next_seam[follower_voice],
                ):
                    safe_tail: int | None = _seam_safe_final_pl(
                        base_pl=tail_pl,
                        opening_degree=upper_opening,
                        base_pos=leader_base_pos,
                        other_final_midi=pedal_midi,
                        next_self_midi=next_seam[leader_voice],
                        next_other_midi=next_seam[follower_voice],
                        chord_tiers=_end_seam_chord_tiers(
                            harmonic_grid=harmonic_grid,
                            onset=l_grid.positions[-1][0],
                            frame_key=key,
                        ),
                        pl_bounds=(pl_low_upper, pl_high_upper),
                        root_pc=root_pc, scale=scale,
                    )
                    bar_no: int = int(rep_onset / bar_length) + 1
                    if safe_tail is not None:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {bar_no}: leader tail "
                            f"knot pl {tail_pl} -> {safe_tail} vetoes "
                            f"the seam parallel over the pedal (#0008)"
                        )
                        tail_pl = safe_tail
                        tail_deg = ((upper_opening - 1 + safe_tail) % 7) + 1
                    else:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {bar_no}: end-seam veto "
                            f"unresolved over the pedal; left to the "
                            f"checker (#0008)"
                        )
        l_knots = _build_knots(
            degrees=upper_deg_t, pitch_levels=upper_pls_t, grid=l_grid,
            final_degree=tail_deg, final_pl=tail_pl,
        )
        _, l_knots = _octave_shift_if_needed(
            pitch_levels=upper_pls_t, knots=l_knots,
            pl_low=pl_low_upper, pl_high=pl_high_upper,
        )
        # Register authority (#0111 Stage 2.3): seat the leader ONCE on its built
        # knots and derive its capability bound in the seated frame. The seat is
        # the whole-octave placement the (now-collapsed) emit seat used to apply
        # post-solve; here it is decided once, fed to the solver enumeration (the
        # free notes are filtered to l_comp_*) and the stored octave. Keyboard:
        # seat == 0, the band covers the whole line -> inert (byte-identical).
        l_seat, l_comp_lo, l_comp_hi, l_allowed = seat_voice(
            base_pos=leader_base_pos, knots=l_knots, capability=leader_cap,
            root_pc=root_pc, scale=scale,
        )
        l_chord: list[frozenset[int]] | None = _grid_chord_context(
            grid=l_grid, harmonic_grid=harmonic_grid, frame_key=key,
        )
        l_lt: list[int | None] = _grid_leading_tone_context(
            grid=l_grid, harmonic_grid=harmonic_grid, frame_key=key,
        )
        l_fig: list[int | None]
        l_contours: dict[Fraction, tuple[int, ...]]
        # The leader has no leader to plane against, so its anti-planing
        # channel is always empty; discard it.
        l_fig, l_contours, _l_anti = _figure_targets(
            knots=l_knots, grid=l_grid, harmonic_grid=harmonic_grid,
            key=key, mode=mode, transform_type=l_t.type,
            phrase_start=phrase_start, phrase_end=phrase_end,
            cadence_onset=cadence_onset, voice=leader_voice,
            rep_onset=rep_onset, bar_length=bar_length,
            figure_history=figure_history, bass_voice=bottom_voice,
        )
        l_result: SolverResult | None = solve_episode_voice(
            rhythm_grid=list(l_grid.positions),
            knots=l_knots, existing_voice=None,
            pl_low=pl_low_upper, pl_high=pl_high_upper,
            opening_degree=upper_opening,
            metre=metre, mode=mode,
            chord_tones_per_beat=l_chord,
            leading_tone_per_beat=l_lt,
            figure_targets=l_fig,
            phrase_position_start=phrase_start,
            phrase_position_end=phrase_end,
            comp_pl_low=l_comp_lo, comp_pl_high=l_comp_hi, allowed_pls=l_allowed,
        )
        if l_result is None:
            # #0069: the leader's own line is infeasible under hard
            # constraints for this transform. A clean result is then
            # impossible (the joint solve only ADDS the follower's
            # constraints), but the subject must still render for
            # diagnosis (D015). Relax the leader to the guaranteed-feasible
            # single-voice solve (hard blocks off) so this rep can fall
            # back to organum below; the joint solve, re-solving the leader
            # from the same knots under hard constraints, will still fail,
            # so a relaxed leader only ever contributes the fallback, never
            # a clean win on this or a later transform.
            l_result = solve_episode_voice(
                rhythm_grid=list(l_grid.positions),
                knots=l_knots, existing_voice=None,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
                opening_degree=upper_opening,
                metre=metre, mode=mode,
                chord_tones_per_beat=l_chord,
                leading_tone_per_beat=l_lt,
                figure_targets=l_fig,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
                hard_constraints=False,
                comp_pl_low=l_comp_lo, comp_pl_high=l_comp_hi, allowed_pls=l_allowed,
            )
        if l_result is None:
            continue

        if is_prep_rep:
            p_result, p_grid, p_degree, p_octave = _pedal_follower(
                spec=spec, key=key,
                span_start=rep_onset, span_end=rep_end,
                follower_voice=follower_voice,
                harmonic_grid=harmonic_grid,
                scoring=scoring, bar_length=bar_length,
            )
            leader_result = l_result
            leader_grid = l_grid
            follower_result = p_result
            follower_grid = p_grid
            pedal_opening = (p_degree, p_octave)
            get_tracer().trace_decision(
                f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
                f"dominant pedal in voice {follower_voice} "
                f"(prep zone, rep {r})"
            )
            break

        # Follower
        f_grid: TransformedGrid = _follower_rep_grid(
            base_durations=lower_dur, transform=f_t,
            rep_onset=rep_onset, rep_end=rep_end,
            extend=is_last_rep and not has_free_tail, metre=metre,
        )
        f_knots, resampled_degs, resampled_pls = _prepare_follower(
            lower_deg_t=lower_deg_t, lower_pls_t=lower_pls_t,
            f_grid=f_grid, leader_result=l_result, leader_grid=l_grid,
            pl_low=pl_low_lower, pl_high=pl_high_lower,
            lower_opening=lower_opening,
            follower_is_above=(follower_voice == 0),
            harmonic_grid=harmonic_grid,
            key=key, metre=metre, rep_onset=rep_onset,
            bar_length=bar_length,
            start_seam=_start_seam_for(leader_res=l_result),
        )
        # Seed-uncross (#0060), KEYBOARD ONLY (#0111 Stage 3). On a consort the
        # capability-first register authority (`seat_voice`) owns register, and
        # this whole-octave seed shift would drag a narrow voice off-compass (the
        # bar-10 dive); a residual seed crossing is the checker's to flag there
        # (D015). On the keyboard (single wide body) the shift is load-bearing
        # and harmless, so it is KEPT verbatim -> byte-identical.
        if not is_consort:
            follower_inst: Instrument = scoring.assignments[follower_voice]
            pre_open_pos: int = follower_base_pos + f_knots[0].pitch_level
            # voice 0 is the top voice, so `follower_voice == 0` is "the follower
            # should sit above". The shared crossing predicate (#0090) decides
            # the wrong-side test; this site keeps its own logging policy.
            was_crossed: bool = is_crossed(
                pos=pre_open_pos,
                other_pos=leader_base_pos + l_result.pitch_levels[0],
                pos_is_above=(follower_voice == 0),
            )
            f_knots, open_shift = _uncrossed_opening_knots(
                f_knots=f_knots,
                leader_open_pos=leader_base_pos + l_result.pitch_levels[0],
                follower_base_pos=follower_base_pos,
                follower_is_above=(follower_voice == 0),
                root_pc=root_pc, scale=scale,
                ceiling_midi=follower_inst.planning_high(),
                floor_midi=follower_inst.planning_low(),
            )
            if open_shift != 0:
                get_tracer().trace_decision(
                    f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
                    f"follower opening shifted {open_shift:+d} to uncross the "
                    f"rep seed vertical (upper-role voice not below lower, "
                    f"R014/#0060)"
                )
            elif was_crossed:
                get_tracer().trace_decision(
                    f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
                    f"rep seed vertical left crossed -- every uncrossing octave "
                    f"shift would breach the follower tessitura ceiling "
                    f"({follower_inst.planning_high()}); accepting the soft "
                    f"crossing (#0059) over an off-instrument note (#0066)"
                )
        if (
            is_last_rep and not has_free_tail and next_seam is not None
            and leader_voice in next_seam and follower_voice in next_seam
        ):
            f_knots = _end_seam_follower_knots(
                f_knots=f_knots,
                leader_final_midi=diatonic_pos_to_midi(
                    pos=leader_base_pos + l_result.pitch_levels[-1],
                    root_pc=root_pc, scale=scale,
                ),
                next_leader_midi=next_seam[leader_voice],
                next_follower_midi=next_seam[follower_voice],
                lower_opening=lower_opening,
                follower_base_pos=follower_base_pos,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                harmonic_grid=harmonic_grid, frame_key=key,
                bar_length=bar_length,
            )
        # Register authority (#0111 Stage 2.3): seat the follower ONCE on its
        # final knots (post uncross + end-seam) and derive its capability bound
        # in the seated frame, exactly as the leader above. Keyboard: seat == 0,
        # the band covers the line -> inert (byte-identical).
        f_seat, f_comp_lo, f_comp_hi, f_allowed = seat_voice(
            base_pos=follower_base_pos, knots=f_knots, capability=follower_cap,
            root_pc=root_pc, scale=scale,
        )
        f_chord: list[frozenset[int]] | None = _grid_chord_context(
            grid=f_grid, harmonic_grid=harmonic_grid, frame_key=key,
        )
        # #0095 (D010 PREVENT): the follower's figure selection is made
        # aware of the leader's per-gap contours, so a follower figure that
        # would share the leader's attack grid AND its direction across a
        # co-aligned gap (organum) is refused in favour of a direction-
        # independent figure; where the only span-fitting figure planes, the
        # selector substitutes its mirror on the anti-planing channel, which
        # the pair/joint solve pulls toward strongly enough to break the
        # parallel motion.
        f_fig: list[int | None]
        f_anti: list[int | None]
        f_fig, _f_contours, f_anti = _figure_targets(
            knots=f_knots, grid=f_grid, harmonic_grid=harmonic_grid,
            key=key, mode=mode, transform_type=f_t.type,
            phrase_start=phrase_start, phrase_end=phrase_end,
            cadence_onset=cadence_onset, voice=follower_voice,
            rep_onset=rep_onset, bar_length=bar_length,
            figure_history=figure_history, bass_voice=bottom_voice,
            leader_contours=l_contours,
        )
        # Approach A (OD-1, #0081): a three-voice rep co-optimises all
        # three voices jointly — the interior voice is a co-equal contender,
        # not the reactive layer that falls silent. Gated on a real interior
        # voice (middle_voices) and a non-pedal rep (a pedal rep keeps its
        # two-voice sequence over the held bass). On joint infeasibility the
        # block falls through to the pair solve + reactive layer (D015), so
        # the two-voice corpus is byte-identical (it never enters here) and
        # a 3-voice rep always renders.
        if middle_voices and pedal_opening is None:
            three: tuple[
                SolverResult, SolverResult, SolverResult,
                list[tuple[Fraction, Fraction]], int, int,
            ] | None = _solve_three_voice_joint(
                leader_input=PairVoiceInput(
                    rhythm_grid=list(l_grid.positions), knots=l_knots,
                    pl_low=pl_low_upper, pl_high=pl_high_upper,
                    opening_degree=upper_opening,
                    is_above=(leader_voice == top_voice),
                    base_pos=leader_base_pos, chord_tones_per_beat=l_chord,
                    leading_tone_per_beat=l_lt, figure_targets=l_fig,
                    comp_pl_low=l_comp_lo, comp_pl_high=l_comp_hi,
                    allowed_pls=l_allowed,
                ),
                follower_input=PairVoiceInput(
                    rhythm_grid=list(f_grid.positions), knots=f_knots,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    opening_degree=lower_opening,
                    is_above=(follower_voice == top_voice),
                    base_pos=follower_base_pos, chord_tones_per_beat=f_chord,
                    figure_targets=f_fig, anti_planing_targets=f_anti,
                    knot_window=EPISODE_SOFT_KNOT_WINDOW,
                    knot_pull=EPISODE_SOFT_KNOT_PULL, knot_soft_last=True,
                    comp_pl_low=f_comp_lo, comp_pl_high=f_comp_hi,
                    allowed_pls=f_allowed,
                ),
                leader_voice=leader_voice, follower_voice=follower_voice,
                middle_voice=middle_voices[0], top_voice=top_voice,
                leader_grid=l_grid, follower_grid=f_grid,
                spec=spec, key=key, metre=metre, mode=mode,
                harmonic_grid=harmonic_grid, scoring=scoring,
                phrase_start=phrase_start, phrase_end=phrase_end,
                func_row=func_row,
            )
            if three is not None:
                (leader_result, follower_result, _mid_res,
                 _mid_grid, _mid_od, _mid_oo) = three
                leader_grid = l_grid
                follower_grid = f_grid
                joint_middle = (
                    middle_voices[0], _mid_res, _mid_grid, _mid_od, _mid_oo,
                )
                break
        # Joint pair solve (#0057) with soft-knot escalation: co-optimise
        # both voices on the merged grid so realised parallel perfects
        # (D013) and pre-cadential strong dissonances (R015) are infeasible
        # by construction (D008/D010), preventing the defect rather than
        # repairing it. The solo leader solve above builds the follower
        # knots only (decouple/seam, #0017/#0008). The follower's interior
        # and last knots are soft (#0054); the window widens (2 -> 4 -> 7)
        # until feasible -- a wide-enough follower always finds a clean
        # surface against the pinned leader -- so no downstream repair is
        # needed. The first knot stays the hard opening anchor.
        def _solve_rep_pair(
            f_window: int,
        ) -> tuple[SolverResult, SolverResult] | None:
            return solve_episode_pair(
                leader=PairVoiceInput(
                    rhythm_grid=list(l_grid.positions), knots=l_knots,
                    pl_low=pl_low_upper, pl_high=pl_high_upper,
                    opening_degree=upper_opening,
                    is_above=(leader_voice == 0),
                    base_pos=leader_base_pos,
                    chord_tones_per_beat=l_chord,
                    leading_tone_per_beat=l_lt, figure_targets=l_fig,
                    comp_pl_low=l_comp_lo, comp_pl_high=l_comp_hi,
                    allowed_pls=l_allowed,
                ),
                follower=PairVoiceInput(
                    rhythm_grid=list(f_grid.positions), knots=f_knots,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    opening_degree=lower_opening,
                    is_above=(follower_voice == 0),
                    base_pos=follower_base_pos,
                    chord_tones_per_beat=f_chord, figure_targets=f_fig,
                    anti_planing_targets=f_anti,
                    knot_window=f_window, knot_pull=EPISODE_SOFT_KNOT_PULL,
                    knot_soft_last=True,
                    comp_pl_low=f_comp_lo, comp_pl_high=f_comp_hi,
                    allowed_pls=f_allowed,
                ),
                metre=metre, mode=mode,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
                boundary=boundary,
            )

        escalated_pair: tuple[
            tuple[SolverResult, SolverResult], int
        ] | None = _solve_with_window_escalation(solve=_solve_rep_pair)
        if escalated_pair is not None:
            pair, f_window = escalated_pair
            if f_window > EPISODE_SOFT_KNOT_WINDOW:
                get_tracer().trace_decision(
                    f"L2e Episode bar "
                    f"{int(rep_onset / bar_length) + 1}: joint pair "
                    f"solve widened follower knot window to {f_window} "
                    f"to clear a pinned conflict (#0054)"
                )
        else:
            pair = None
        if pair is not None:
            leader_result, follower_result = pair
            leader_grid = l_grid
            follower_grid = f_grid
            break
        # #0069: this transform pair's joint solve is infeasible at every
        # follower window. Remember a guaranteed-feasible organum fallback
        # (computed once, from the first pair with a feasible leader) so a
        # statement-clean but episode-infeasible subject still renders for
        # diagnosis instead of aborting (D015). A clean joint solve on a
        # later transform pair still overrides this.
        if organum is None:
            f_solo: SolverResult | None = _organum_follower(
                f_grid=f_grid, f_knots=f_knots,
                resampled_degs=resampled_degs,
                resampled_pls=resampled_pls,
                leader_opening=upper_opening,
                leader_is_above=(leader_voice == 0),
                lower_opening=lower_opening,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                f_chord=f_chord, f_fig=f_fig,
                metre=metre, mode=mode,
                phrase_start=phrase_start, phrase_end=phrase_end,
            )
            if f_solo is not None:
                organum = (l_result, f_solo, l_grid, f_grid)

    if leader_result is None and organum is not None:
        leader_result, follower_result, leader_grid, follower_grid = organum
        fallback_msg: str = (
            f"Episode bar {int(rep_onset / bar_length) + 1}: no transform "
            f"pair admits a clean joint solve against the pinned leader "
            f"even at a full-octave follower window; fell back to "
            f"leader-aware organum (solo follower, hard blocks off). "
            f"Residual verticals are left to the checker "
            f"(#0069/#0054, D015)."
        )
        logger.warning(fallback_msg)
        get_tracer().trace_decision(f"L2e {fallback_msg}")

    assert leader_result is not None and follower_result is not None, (
        f"Episode rep {r}: the leader solo solve failed for every "
        f"transform, so there is no leader to anchor a follower against "
        f"-- an unstable solve state, not a feasibility fault (#0069)."
    )
    assert leader_grid is not None and follower_grid is not None

    # 7. Store. The stored opening octave is the SEATED one (#0111 Stage 2.3:
    # planner octave + the register authority's whole-octave seat), the single
    # frame the emit reads (`_anchor_pos_in_compass` is now a read). Keyboard:
    # seat == 0 -> the planner octave, byte-identical.
    leader_open_oct = spec.opening_octave[leader_voice] + l_seat
    if pedal_opening is not None:
        # The pedal's anchor IS its pitch (all pitch levels zero); a held bass
        # is placed in range by the pedal planner, not the sequence seat.
        lower_open_deg, follower_open_oct = pedal_opening
    else:
        lower_open_deg = lower_opening
        follower_open_oct = spec.opening_octave[follower_voice] + f_seat

    # 7b. The interior voice. Inert for two-voice genres (middle_voices
    # empty). When the joint-3 solve handled this rep (approach A, #0081)
    # the co-equal middle is already solved — use it. Otherwise layer it
    # reactively against the now-frozen outer pair (approach B, the
    # fallback: a pedal rep, or a joint-infeasible rep). The outer voices
    # are framed by the SAME anchors stored below, so the middle is solved
    # against the pitches that will actually sound.
    mid_v: int | None = None
    mid_result: SolverResult | None = None
    mid_grid_positions: list[tuple[Fraction, Fraction]] | None = None
    mid_open_deg: int | None = None
    mid_open_oct: int | None = None
    if joint_middle is not None:
        mid_v, mid_result, mid_grid_positions, mid_open_deg, mid_open_oct = (
            joint_middle
        )
    elif middle_voices and pedal_opening is None:
        mid_v = middle_voices[0]
        mid_result, mid_grid_positions, mid_open_deg, mid_open_oct = (
            _layer_middle_voice(
                middle_voice=mid_v, top_voice=top_voice,
                leader_voice=leader_voice, leader_result=leader_result,
                leader_grid=leader_grid,
                leader_base_pos=leader_open_oct * 7 + (upper_opening - 1),
                leader_opening_degree=upper_opening,
                follower_voice=follower_voice,
                follower_result=follower_result, follower_grid=follower_grid,
                follower_base_pos=follower_open_oct * 7 + (lower_open_deg - 1),
                follower_opening_degree=lower_open_deg,
                spec=spec, key=key, metre=metre, mode=mode,
                harmonic_grid=harmonic_grid, scoring=scoring,
                phrase_start=phrase_start, phrase_end=phrase_end,
            )
        )

    # An outer voice scheduled walking / filler (F4b) realises a heterogeneous
    # grid (FD-10), carried on the result; the renderer must zip its degrees /
    # pitch_levels against THAT grid. A thematic outer voice (lead / follower),
    # the pair-solve path, and the whole functions=None corpus leave result.grid
    # None, so the input grid is used -- byte-identical.
    upper_grid: tuple[tuple[Fraction, Fraction], ...] = (
        leader_result.grid if leader_result.grid is not None
        else leader_grid.positions
    )
    lower_grid: tuple[tuple[Fraction, Fraction], ...] = (
        follower_result.grid if follower_result.grid is not None
        else follower_grid.positions
    )
    rep_result: RepetitionResult = RepetitionResult(
        upper_degrees=leader_result.degrees,
        upper_pitch_levels=leader_result.pitch_levels,
        lower_degrees=follower_result.degrees,
        lower_pitch_levels=follower_result.pitch_levels,
        upper_grid=upper_grid,
        lower_grid=lower_grid,
        onset_offset=rep_onset,
        total_cost=leader_result.total_cost + follower_result.total_cost,
        upper_opening_degree=upper_opening,
        upper_opening_octave=leader_open_oct,
        lower_opening_degree=lower_open_deg,
        lower_opening_octave=follower_open_oct,
        middle_voice=mid_v if mid_result is not None else None,
        middle_degrees=mid_result.degrees if mid_result is not None else None,
        middle_pitch_levels=(
            mid_result.pitch_levels if mid_result is not None else None
        ),
        middle_grid=(
            tuple(mid_grid_positions) if mid_grid_positions is not None else None
        ),
        middle_opening_degree=mid_open_deg,
        middle_opening_octave=mid_open_oct,
    )

    # 12. Advance by statement_span (beat-aligned)
    advance: Fraction = (
        statement_span * 2 if leader_transform.type == "augment"
        else statement_span
    )
    return _RepetitionOutput(
        result=rep_result, leader_voice=leader_voice, advance=advance,
    )
