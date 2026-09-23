"""The directed free-tail phase of the episode renderer.

`_render_free_tail` decorates the outer pair toward the target register after
the sequential repetitions, applies the end-seam contract, and layers the
interior voice against the directed tail (#0081). It orchestrates the leaf
helpers in the sibling render_free_tail_* modules (setup / seam / voices) and
every render_* module; the cohesive blocks were extracted for M008, so this
module is a thin facade and the extracted helpers hold the logic.
"""
from __future__ import annotations

from fractions import Fraction

from episode.render_free_tail_prep import (
    _free_tail_grids,
    _free_tail_openings,
    _free_tail_snap_targets,
)
from episode.render_free_tail_seam import _free_tail_seam_targets
from episode.render_free_tail_voices import (
    _free_tail_follower_setup,
    _free_tail_leader_setup,
    _free_tail_pair_voices,
    _free_tail_pedal_voices,
)
from episode.render_seams import _span_is_dominant_prep
from episode.render_types import (
    RepetitionResult,
    _EpisodeContext,
)
from tracer import NULL_TRACER, Tracer


def _render_free_tail(
    ctx: _EpisodeContext,
    cumulative_offset: Fraction,
    results: list[RepetitionResult],
    leader_voices: list[int],
    figure_history: dict[int, list[str]],
    tracer: Tracer = NULL_TRACER,
) -> RepetitionResult | None:
    """Render the directed free tail to one `RepetitionResult`, or None when
    the episode has no free tail (no `target_pitch_level`, no remaining time,
    or no prior repetition to extend). The tail decorates the outer pair and
    directs it at the pitch each voice OPENS ON in the next stamp (`ctx.departure`,
    #0435), then layers the interior voice against it (#0081). Reads `results[-1]` / `leader_voices[-1]` for the
    handoff state and the `figure_history` Rule-of-Three accumulator (mutated
    in place); appends nothing -- the caller folds the returned result and the
    carried-forward leader voice into the episode accumulators."""
    spec = ctx.spec
    # 13. Free tail: if target_pitch_level is set and there's remaining
    #     time after the sequential content, fill it with directed
    #     voice-leading toward the target register.
    tail_onset: Fraction = ctx.episode_onset + cumulative_offset
    if not (spec.target_pitch_level is not None
            and tail_onset < ctx.episode_end and results):
        return None
    leader_voice: int = leader_voices[-1]
    follower_voice: int = ctx.pair_other(leader_voice)
    openings = _free_tail_openings(
        spec=spec, scoring=ctx.scoring, results=results,
        leader_voice=leader_voice, pair_other=follower_voice, key=ctx.key,
        departure=ctx.departure, root_pc=ctx.root_pc, scale=ctx.scale,
    )
    grids = _free_tail_grids(
        spec=spec, transforms=ctx.transforms,
        tail_onset=tail_onset, episode_end=ctx.episode_end,
    )

    # Functional targets at the joint (Phase H item 3): snap the directed
    # tail's endpoints to the grid's chord at the episode end -- the nearest
    # chord tone each voice can PLAY in the frame the tail inherits.
    target_upper_pl, target_lower_pl, end_slot, end_chord_degrees = (
        _free_tail_snap_targets(
            harmonic_grid=ctx.harmonic_grid, lf_last=grids.lf_last,
            key=ctx.key, target_upper_pl=openings.target_upper_pl,
            target_lower_pl=openings.target_lower_pl,
            upper_open=openings.upper_open, lower_open=openings.lower_open,
            compass_u=openings.compass_u, compass_l=openings.compass_l,
        )
    )

    # End-side seam contract (#0008): the tail's final vertical must not
    # complete a D013 parallel into the next stamp's opening. Over a pedal
    # only the upper target moves; the checker stays the authority.
    tail_is_pedal: bool = _span_is_dominant_prep(
        harmonic_grid=ctx.harmonic_grid, start=tail_onset,
        end=ctx.episode_end,
    )
    next_seam = ctx.next_seam
    if (
        next_seam is not None
        and leader_voice in next_seam
        and follower_voice in next_seam
    ):
        target_upper_pl, target_lower_pl = _free_tail_seam_targets(
            spec=spec, key=ctx.key, root_pc=ctx.root_pc, scale=ctx.scale,
            ft_lead_v=leader_voice, pair_other=follower_voice,
            upper_open=openings.upper_open, lower_open=openings.lower_open,
            upper_open_oct=openings.prev.upper_opening_octave,
            lower_open_oct=openings.prev.lower_opening_octave,
            target_upper_pl=target_upper_pl, target_lower_pl=target_lower_pl,
            end_slot=end_slot, end_chord_degrees=end_chord_degrees,
            tail_onset=tail_onset,
            bar_length=ctx.bar_length, tail_is_pedal=tail_is_pedal,
            next_seam=next_seam, harmonic_grid=ctx.harmonic_grid,
            scoring=ctx.scoring,
            pl_lo_u=openings.pl_lo_u, pl_hi_u=openings.pl_hi_u,
            pl_lo_l=openings.pl_lo_l, pl_hi_l=openings.pl_hi_l,
            tracer=tracer,
        )

    leader = _free_tail_leader_setup(
        spec=spec, compass=openings.compass_u, harmonic_grid=ctx.harmonic_grid,
        leader_free_grid=grids.leader_free_grid,
        tail_l_transform=grids.tail_l_transform,
        leader_voice=leader_voice, bottom_voice=ctx.bottom_voice,
        key=ctx.key, mode=ctx.mode, root_pc=ctx.root_pc, scale=ctx.scale,
        upper_open=openings.upper_open, upper_open_oct=openings.prev.upper_opening_octave,
        start_upper_pl=openings.start_upper_pl,
        target_upper_pl=target_upper_pl, lf_first=grids.lf_first,
        lf_last=grids.lf_last, cadence_onset=ctx.cadence_onset,
        tail_onset=tail_onset, bar_length=ctx.bar_length,
        figure_history=figure_history, tracer=tracer,
    )

    if tail_is_pedal:
        voices = _free_tail_pedal_voices(
            ctx_solver=ctx.solver, ctx_config=ctx.config, spec=spec,
            scoring=ctx.scoring, harmonic_grid=ctx.harmonic_grid,
            leader=leader, leader_free_grid=grids.leader_free_grid,
            follower_voice=follower_voice, key=ctx.key, mode=ctx.mode,
            metre=ctx.metre, upper_open=openings.upper_open,
            lower_open=openings.lower_open,
            pl_lo_u=openings.pl_lo_u, pl_hi_u=openings.pl_hi_u,
            tail_onset=tail_onset, episode_end=ctx.episode_end,
            bar_length=ctx.bar_length, tracer=tracer,
        )
        ft_leader = voices.ft_leader
        ft_follower = voices.ft_follower
        follower_free_grid = voices.follower_free_grid
        tail_lower_open_deg = voices.tail_lower_open_deg
        tail_lower_open_oct = voices.tail_lower_open_oct
    else:
        follower = _free_tail_follower_setup(
            compass=openings.compass_l, harmonic_grid=ctx.harmonic_grid,
            follower_free_grid=grids.follower_free_grid,
            tail_f_transform=grids.tail_f_transform, leader=leader,
            follower_voice=follower_voice, bottom_voice=ctx.bottom_voice,
            key=ctx.key, mode=ctx.mode, root_pc=ctx.root_pc, scale=ctx.scale,
            lower_open=openings.lower_open,
            lower_open_oct=openings.prev.lower_opening_octave,
            start_lower_pl=openings.start_lower_pl,
            target_lower_pl=target_lower_pl, ff_first=grids.ff_first,
            ff_last=grids.ff_last, cadence_onset=ctx.cadence_onset,
            tail_onset=tail_onset, bar_length=ctx.bar_length,
            figure_history=figure_history, tracer=tracer,
        )
        ft_leader, ft_follower = _free_tail_pair_voices(
            ctx_solver=ctx.solver, ctx_config=ctx.config,
            leader=leader, follower=follower,
            leader_free_grid=grids.leader_free_grid,
            follower_free_grid=grids.follower_free_grid,
            leader_voice=leader_voice, follower_voice=follower_voice,
            top_voice=ctx.top_voice, key=ctx.key, mode=ctx.mode,
            metre=ctx.metre, upper_open=openings.upper_open,
            lower_open=openings.lower_open,
            pl_lo_u=openings.pl_lo_u, pl_hi_u=openings.pl_hi_u,
            pl_lo_l=openings.pl_lo_l, pl_hi_l=openings.pl_hi_l,
            tail_onset=tail_onset, bar_length=ctx.bar_length,
            enforce_no_cross=(
                ctx.scoring.voice_bodies()[leader_voice]
                == ctx.scoring.voice_bodies()[follower_voice]
            ),
            tracer=tracer,
        )
        follower_free_grid = grids.follower_free_grid
        tail_lower_open_deg = openings.lower_open
        tail_lower_open_oct = openings.prev.lower_opening_octave
        tracer.trace_decision(
            f"L2e Episode bar {int(tail_onset / ctx.bar_length) + 1}: free tail keeps "
            f"the rep's frame, leader v{leader_voice} oct "
            f"{openings.prev.upper_opening_octave}, follower v{follower_voice} oct "
            f"{openings.prev.lower_opening_octave} (never re-seated, #0472)"
            f"; walks to v{leader_voice} pl {target_upper_pl} "
            f"(arrival {ctx.departure.get(leader_voice, '-')}), "
            f"v{follower_voice} pl {target_lower_pl} "
            f"(arrival {ctx.departure.get(follower_voice, '-')}) [#0435]"
        )

    return RepetitionResult(
        upper_degrees=ft_leader.degrees,
        upper_pitch_levels=ft_leader.pitch_levels,
        lower_degrees=ft_follower.degrees,
        lower_pitch_levels=ft_follower.pitch_levels,
        upper_grid=grids.leader_free_grid.positions,
        lower_grid=follower_free_grid.positions,
        onset_offset=tail_onset,
        total_cost=ft_leader.total_cost + ft_follower.total_cost,
        upper_opening_degree=openings.upper_open,
        upper_opening_octave=openings.prev.upper_opening_octave,
        lower_opening_degree=tail_lower_open_deg,
        lower_opening_octave=tail_lower_open_oct,
        # A tail over a prep span holds the same pedal the repetitions before it held, so
        # it carries the same zone and the emit path joins them into one note (#0465). The
        # zone IS the tail's own span here: `tail_is_pedal` is true only when every slot
        # from `tail_onset` to the episode end is prep, and R016 bounds it there.
        lower_pedal_zone=(tail_onset, ctx.episode_end) if tail_is_pedal else None,
    )
