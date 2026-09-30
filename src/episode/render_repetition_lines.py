"""Leader / follower line realisation for the episode renderer (M008 split).

For one transform pair the back-off first realises the leader (grid, tail knot,
seat, per-gap context, STRICT solo solve -- infeasible means skip this transform),
then -- for a non-prep rep -- builds the follower knots against the pinned
leader (resample, seed-uncross, end-seam veto). The former #0069 hard-blocks-off
relaxation is deleted (L030): a leader that cannot be solved strictly does not
anchor an organum, it drops the transform, and a rep no transform admits is
rejected.
"""
from __future__ import annotations

from dataclasses import dataclass

from checker.piece_checker import is_parallel_perfect_pair
from common.domain import Instrument
from episode.episode_solver import SolverResult
from episode.render_grids import (
    _extend_grid,
    _resample_to_grid,
    seat_voice,
)
from episode.render_knots import (
    PlannedSeed,
    _build_knots,
    _figure_targets,
    _grid_chord_context,
    _grid_leading_tone_context,
    _octave_shift_if_needed,
    _uncrossed_span_knots,
    chord_resolving_tail,
)
from episode.render_follower import _prepare_follower
from episode.render_repetition_boundary import _start_seam_for
from episode.render_repetition_frame import _RepFrame, _RepSlice
from episode.render_seams import (
    _end_seam_chord_tiers,
    _end_seam_follower_knots,
    _pedal_anchor,
    _seam_safe_final_pl,
    prep_zone,
)
from episode.render_types import _EpisodeContext
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)
from episode.solver_infeasibility import SolveDeath
from tracer import Tracer
from theory.harmony import (
    diatonic_pos_to_midi,
    wrap_degree,
)


@dataclass(frozen=True)
class _LeaderLine:
    """The leader's realised line for one transform pair, plus the per-gap
    context the follower selection and joint solve read back. `result` is None
    when the STRICT solo solve is infeasible (the caller then skips this
    transform)."""
    result: SolverResult | None
    grid: TransformedGrid
    knots: object
    chord: object
    lead_tone: object
    figure: object
    contours: object
    seat: int
    comp_lo: int | None
    comp_hi: int | None
    allowed: frozenset[int] | None
    # Where the strict solo solve's search emptied, as the solver reported it (D003, #0377): empty
    # when it solved, read only when `result` is None and the rep is refused.
    deaths: tuple[SolveDeath, ...] = ()


def _leader_tail_knot(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    l_grid: TransformedGrid,
    tracer: Tracer,
) -> tuple[int | None, int | None]:
    """The leader's optional tail knot (degree, pitch-level) for a grid extended
    past the skeleton, with the end-side over-a-pedal seam veto (#0008)
    applied when this last prep rep abuts the next span."""
    spec = ctx.spec
    if len(l_grid.positions) <= len(sl.upper_dur):
        return None, None
    tail_deg: int | None
    tail_pl: int | None
    if spec.transposition_interval != 0:
        # A genuine sequence: the tail continues it (a real directional step, never a repeat).
        tail_deg = wrap_degree(d=sl.upper_deg_t[-1] + spec.transposition_interval)
        tail_pl = sl.upper_pls_t[-1] + spec.transposition_interval
    else:
        # A same-key extension has no sequence direction; the running figure RESOLVES onto a chord
        # tone of its final slot (not a repeat -- padding the extension with the last pitch is the old
        # repeat-fallback, the #0054 reject misread as a blind register seat; the strict leader admits
        # a repeat only where two adjacent hard knots pin it, #0377).
        tail_deg, tail_pl = chord_resolving_tail(
            harmonic_grid=ctx.harmonic_grid, onset=l_grid.positions[-1][0],
            frame_key=ctx.key, last_degree=sl.upper_deg_t[-1], last_pl=sl.upper_pls_t[-1],
        )
    if not (
        frame.is_prep_rep and frame.is_last_rep and not frame.has_free_tail
        and ctx.next_seam is not None
        and frame.leader_voice in ctx.next_seam
        and frame.follower_voice in ctx.next_seam
    ):
        return tail_deg, tail_pl
    return _pedal_seam_tail(
        ctx=ctx, frame=frame, sl=sl, l_grid=l_grid,
        tail_deg=tail_deg, tail_pl=tail_pl, tracer=tracer,
    )


def _pedal_seam_tail(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    l_grid: TransformedGrid,
    tail_deg: int,
    tail_pl: int,
    tracer: Tracer,
) -> tuple[int | None, int | None]:
    """End-side seam contract over a pedal (#0008): the lower pitch is the fixed
    pedal, so the leader's tail knot is the only veto point at this seam.

    The anchor is read at the ZONE's opening, exactly as the rendered pedal reads it
    (#0465). A per-rep anchor here would predict a pitch the pedal does not sound
    wherever the build-up spans slots in two local keys, and then veto the wrong seam."""
    next_seam = ctx.next_seam
    assert next_seam is not None
    p_deg_a, p_oct_a = _pedal_anchor(
        spec=ctx.spec, key=ctx.key,
        span_start=prep_zone(
            harmonic_grid=ctx.harmonic_grid, onset=frame.rep_onset,
            lo=ctx.episode_onset, hi=ctx.episode_end,
        )[0],
        follower_voice=frame.follower_voice,
        harmonic_grid=ctx.harmonic_grid, scoring=ctx.scoring,
    )
    pedal_midi: int = diatonic_pos_to_midi(
        pos=p_oct_a * 7 + (p_deg_a - 1),
        root_pc=ctx.root_pc, scale=ctx.scale,
    )
    tail_midi: int = diatonic_pos_to_midi(
        pos=sl.leader_base_pos + tail_pl,
        root_pc=ctx.root_pc, scale=ctx.scale,
    )
    if not is_parallel_perfect_pair(
        a1=tail_midi, b1=pedal_midi,
        a2=next_seam[frame.leader_voice],
        b2=next_seam[frame.follower_voice],
    ):
        return tail_deg, tail_pl
    safe_tail: int | None = _seam_safe_final_pl(
        base_pl=tail_pl,
        opening_degree=sl.upper_opening,
        base_pos=sl.leader_base_pos,
        other_final_midi=pedal_midi,
        next_self_midi=next_seam[frame.leader_voice],
        next_other_midi=next_seam[frame.follower_voice],
        chord_tiers=_end_seam_chord_tiers(
            harmonic_grid=ctx.harmonic_grid,
            onset=l_grid.positions[-1][0],
            frame_key=ctx.key,
        ),
        pl_bounds=(sl.pl_low_upper, sl.pl_high_upper),
        root_pc=ctx.root_pc, scale=ctx.scale,
    )
    bar_no: int = int(frame.rep_onset / ctx.bar_length) + 1
    if safe_tail is not None:
        tracer.trace_decision(
            f"L2e Episode bar {bar_no}: leader tail "
            f"knot pl {tail_pl} -> {safe_tail} vetoes "
            f"the seam parallel over the pedal (#0008)"
        )
        return wrap_degree(d=sl.upper_opening + safe_tail), safe_tail
    tracer.trace_decision(
        f"L2e Episode bar {bar_no}: end-seam veto "
        f"unresolved over the pedal; left to the "
        f"checker (#0008)"
    )
    return tail_deg, tail_pl


def _leader_line(
    *,
    ctx: _EpisodeContext,
    r: int,
    frame: _RepFrame,
    sl: _RepSlice,
    l_t: TransformSpec,
    figure_history: dict[int, list[str]],
    tracer: Tracer,
) -> _LeaderLine:
    """Realise the leader for one transform pair: build its grid and tail knot,
    seat it, gather its per-gap context, and STRICT solo-solve (None means this
    transform is infeasible and is skipped -- no organum follows, L030)."""
    l_grid: TransformedGrid = apply_transform(
        base_durations=sl.upper_dur, transform=l_t,
        onset_offset=frame.rep_onset,
    )
    l_grid = _extend_grid(grid=l_grid, target_end=frame.rep_end, metre=ctx.metre)
    tail_deg, tail_pl = _leader_tail_knot(
        ctx=ctx, frame=frame, sl=sl, l_grid=l_grid, tracer=tracer,
    )
    l_knots = _build_knots(
        degrees=sl.upper_deg_t, pitch_levels=sl.upper_pls_t, grid=l_grid,
        final_degree=tail_deg, final_pl=tail_pl,
    )
    # The leader's knots are pinned hard and the follower is then seated against THEM, so its
    # octave shift may not carry its opening across the follower's planned one -- on a shared
    # body, where a crossing is refused (a consort may cross, L004).
    _, l_knots = _octave_shift_if_needed(
        pitch_levels=sl.upper_pls_t, knots=l_knots,
        pl_low=sl.pl_low_upper, pl_high=sl.pl_high_upper,
        seed=None if sl.is_consort else PlannedSeed(
            base_pos=sl.leader_base_pos, partner_pos=sl.follower_base_pos + sl.lower_pls_t[0],
            partner_above=ctx.is_above(frame.follower_voice),
        ),
    )
    l_seat, l_comp_lo, l_comp_hi, l_allowed = seat_voice(
        base_pos=sl.leader_base_pos, knots=l_knots, capability=sl.leader_cap,
        root_pc=ctx.root_pc, scale=ctx.scale,
    )
    l_chord: list[frozenset[int]] | None = _grid_chord_context(
        grid=l_grid, harmonic_grid=ctx.harmonic_grid, frame_key=ctx.key,
    )
    l_lt: list[int | None] = _grid_leading_tone_context(
        grid=l_grid, harmonic_grid=ctx.harmonic_grid, frame_key=ctx.key,
    )
    l_fig, l_contours, _l_anti = _figure_targets(
        knots=l_knots, grid=l_grid, harmonic_grid=ctx.harmonic_grid,
        key=ctx.key, mode=ctx.mode, transform_type=l_t.type,
        phrase_start=sl.phrase_start, phrase_end=sl.phrase_end,
        cadence_onset=ctx.cadence_onset, voice=frame.leader_voice,
        rep_onset=frame.rep_onset, bar_length=ctx.bar_length,
        figure_history=figure_history, bass_voice=ctx.bottom_voice,
        tracer=tracer,
    )
    deaths: list[SolveDeath] = []
    l_result: SolverResult | None = _solve_leader(
        ctx=ctx, sl=sl, l_grid=l_grid, l_knots=l_knots,
        l_chord=l_chord, l_lt=l_lt, l_fig=l_fig,
        l_comp_lo=l_comp_lo, l_comp_hi=l_comp_hi, l_allowed=l_allowed,
        infeasible_out=deaths,
    )
    return _LeaderLine(
        result=l_result, grid=l_grid, knots=l_knots, chord=l_chord,
        lead_tone=l_lt, figure=l_fig, contours=l_contours, seat=l_seat,
        comp_lo=l_comp_lo, comp_hi=l_comp_hi, allowed=l_allowed, deaths=tuple(deaths),
    )


def _solve_leader(
    *,
    ctx: _EpisodeContext,
    sl: _RepSlice,
    l_grid: TransformedGrid,
    l_knots: object,
    l_chord: object,
    l_lt: object,
    l_fig: object,
    l_comp_lo: int | None,
    l_comp_hi: int | None,
    l_allowed: frozenset[int] | None,
    infeasible_out: list[SolveDeath],
) -> SolverResult | None:
    """The leader solo solve, STRICT (hard constraints on). None when the leader
    itself is infeasible for this transform -- the caller then skips to the next
    transform, and if none admits a clean two-voice realisation the rep is
    rejected (L030). The former hard-blocks-off relaxation, which let an
    infeasible leader anchor the organum fallback, is deleted. Where the search
    emptied is appended to *infeasible_out*, for the rejection to name."""
    return ctx.solver.solve_voice(
        config=ctx.config,
        rhythm_grid=list(l_grid.positions),
        knots=l_knots, existing_voice=None,
        pl_low=sl.pl_low_upper, pl_high=sl.pl_high_upper,
        opening_degree=sl.upper_opening,
        metre=ctx.metre, mode=ctx.mode,
        chord_tones_per_beat=l_chord,
        leading_tone_per_beat=l_lt,
        figure_targets=l_fig,
        phrase_position_start=sl.phrase_start,
        phrase_position_end=sl.phrase_end,
        comp_pl_low=l_comp_lo, comp_pl_high=l_comp_hi, allowed_pls=l_allowed,
        infeasible_out=infeasible_out,
    )


def _follower_knots(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    f_grid: TransformedGrid,
    tracer: Tracer,
) -> tuple[object, tuple[int, ...], tuple[int, ...]]:
    """Build the follower knots against the pinned leader (#0017/#0008): resample
    to its grid, seed-uncross on a keyboard (#0060), and apply the end-seam
    follower knot veto (#0008) when this last rep abuts the next span. The follower's
    side is the planned pair's orientation (`ctx.is_above`, `Formation.partner_side`)."""
    f_knots, resampled_degs, resampled_pls = _prepare_follower(
        lower_deg_t=sl.lower_deg_t, lower_pls_t=sl.lower_pls_t,
        f_grid=f_grid, leader_result=lead.result, leader_grid=lead.grid,
        pl_low=sl.pl_low_lower, pl_high=sl.pl_high_lower,
        lower_opening=sl.lower_opening,
        follower_is_above=ctx.is_above(frame.follower_voice),
        harmonic_grid=ctx.harmonic_grid,
        key=ctx.key, metre=ctx.metre, rep_onset=frame.rep_onset,
        bar_length=ctx.bar_length,
        transposition_interval=ctx.spec.transposition_interval,
        start_seam=_start_seam_for(
            ctx=ctx, frame=frame, sl=sl, leader_res=lead.result,
        ),
        tracer=tracer,
    )
    if not sl.is_consort:
        f_knots = _seed_uncross(
            ctx=ctx, frame=frame, sl=sl, lead=lead,
            f_knots=f_knots, tracer=tracer,
        )
    if (
        frame.is_last_rep and not frame.has_free_tail and ctx.next_seam is not None
        and frame.leader_voice in ctx.next_seam
        and frame.follower_voice in ctx.next_seam
    ):
        f_knots = _end_seam_follower_knots(
            f_knots=f_knots,
            leader_final_midi=diatonic_pos_to_midi(
                pos=sl.leader_base_pos + lead.result.pitch_levels[-1],
                root_pc=ctx.root_pc, scale=ctx.scale,
            ),
            next_leader_midi=ctx.next_seam[frame.leader_voice],
            next_follower_midi=ctx.next_seam[frame.follower_voice],
            lower_opening=sl.lower_opening,
            follower_base_pos=sl.follower_base_pos,
            pl_low=sl.pl_low_lower, pl_high=sl.pl_high_lower,
            harmonic_grid=ctx.harmonic_grid, frame_key=ctx.key,
            bar_length=ctx.bar_length, tracer=tracer,
        )
    return f_knots, resampled_degs, resampled_pls


def _seed_uncross(
    *,
    ctx: _EpisodeContext,
    frame: _RepFrame,
    sl: _RepSlice,
    lead: _LeaderLine,
    f_knots: object,
    tracer: Tracer,
) -> object:
    """Span-uncross (#0060/#0144), KEYBOARD ONLY (#0111 Stage 3): shift the
    follower by whole octaves so it is not crossed with the leader at ANY knot
    across the rep span (not just the opening -- a clean downbeat can hide a
    mid-figure crossing that the ear hears as a tight second), unless every
    shift would breach the follower tessitura (then keep the soft crossing,
    #0059, over an off-instrument note, #0066)."""
    follower_inst: Instrument = ctx.scoring.assignments[frame.follower_voice]
    follower_is_above: bool = ctx.is_above(frame.follower_voice)
    # The leader's REALISED position at each follower-knot onset (the note it
    # sounds there) -- so the uncross tests the whole span, not just the seed
    # (#0144): a clean downbeat can still hide a mid-figure crossing.
    _, leader_pls = _resample_to_grid(
        result=lead.result,
        source_grid=list(lead.grid.positions),
        target_grid=[(k.onset, k.onset) for k in f_knots],
    )
    leader_positions: list[int] = [sl.leader_base_pos + pl for pl in leader_pls]
    # Whole-octave PRE-SEAT of the follower onto its side of the leader (a
    # register move, not a repair): it keeps the downstream pair solve feasible
    # so the DP's hard non-crossing veto rarely has to route around a crossing.
    # A residual crossing at shift==0 is NOT accepted here (the #0059/#0066
    # accept-soft branch is gone, L030): the pair solve's veto refuses a crossed
    # realisation, and the emit gate proves none survives.
    f_knots, shift = _uncrossed_span_knots(
        f_knots=f_knots,
        leader_positions=leader_positions,
        follower_base_pos=sl.follower_base_pos,
        follower_is_above=follower_is_above,
        root_pc=ctx.root_pc, scale=ctx.scale,
        ceiling_midi=follower_inst.planning_high(),
        floor_midi=follower_inst.planning_low(),
    )
    if shift != 0:
        bar_no: int = int(frame.rep_onset / ctx.bar_length) + 1
        tracer.trace_decision(
            f"L2e Episode bar {bar_no}: "
            f"follower pre-seated {shift:+d} onto its side of the leader "
            f"(register move upstream of the pair-solve veto, R014/#0060/#0144)"
        )
    return f_knots
