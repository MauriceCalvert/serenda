"""Shared per-piece figuration variety draw (seed_must_vary_everything).

FigurationModel and SectionalModel both realise a figure over a bass from a
progression-driven harmonic grid; without a seed-driven CHOICE their content is a
pure function of key + length, so two seeds sound the same melody -- a defect
under the operator ruling of 2026-07-20 ("all compositions must change everything
according to the seed"). This module owns the ONE planner-side variety draw both
models share (A007), mirroring the proven periodic gait draw
(periodic.py:390-425):

  - a HARMONIC progression cycle (GAIT_PROGRESSION_CYCLES) -> the harmony itself
    changes per seed, so every figure pitch changes (not only the surface);
  - a FIGURE-shape variant index -> a genuinely different broken-chord shape
    (figuration_arpeggio reads FIGURATION_FIGURE_SHAPES[variant % count]);
  - a per-bar REGISTER-contour trajectory -> the figure's height traces one
    seed-chosen shape instead of a fixed centre.

A005: the RNG lives here in the planner; the renderers stay deterministic given
these frozen inputs. Index 0 of the cycle repertoire is the historical
descending-fifths default and figure_variant 0 is today's shape, so a caller that
does NOT draw (never stamps these) is byte-identical to the pre-variety engine.
"""

from dataclasses import dataclass

from common.constants import (
    GAIT_CONTOURS,
    GAIT_PROGRESSION_CYCLES,
    GAIT_REGISTER_OFFSETS,
    GAIT_VARIANT_RANK_SPACE,
)
from common.domain import GaitVariant, Scoring
from figuration.melody_core.melody_skeleton import head_reach, melody_register_band
from figuration.melody_core.melody_skeleton_contour import plan_register_trajectory
from planner.figure_register_trajectory import register_carrier
from rng import RngSource


@dataclass(frozen=True)
class FigurationVariety:
    """One piece's seed-drawn figuration identity, stamped on every span so the
    whole piece keeps a single identity yet differs from another seed's.

    *cycle* is the root-degree progression cycle (fed to plan_figuration_progression
    per span); *figure_variant* is a wide rank each figure family maps onto its own
    shape table with ``% len``; *contour_carrier* is a GaitVariant whose ONLY
    load-bearing field is ``register_targets`` (the per-bar figure register
    trajectory) -- reused (A007) rather than a new FigurationSpec field, so the
    figure families read the contour through the existing
    figuration_span_frame.fig_register_target seam. A model stamps it on a span to
    turn the register contour ON; a model that leaves it off (e.g. the sectional
    model, whose mixed textures would leap at a seam) keeps the family's fixed
    register."""
    cycle:            tuple[int, ...]
    figure_variant:   int
    contour_carrier:  GaitVariant


def draw_figuration_variety(
    *,
    content_rng: RngSource,
    scoring: Scoring,
    lead_voice: int,
    total_bars: int,
) -> FigurationVariety:
    """Draw the per-piece figuration variety off *content_rng* in a FIXED order
    (cycle, figure_variant, contour, register_offset) so a seed replays
    deterministically (A005). The register targets trace the drawn contour within
    the figure instrument's realizable band (no head cell here, so the head reach
    is empty -- the figure sequences off the bar's register base, not a motif)."""
    cycle: tuple[int, ...] = content_rng.choice(GAIT_PROGRESSION_CYCLES)
    figure_variant: int = content_rng.randrange(GAIT_VARIANT_RANK_SPACE)
    contour: str = content_rng.choice(GAIT_CONTOURS)
    register_offset: int = content_rng.choice(GAIT_REGISTER_OFFSETS)
    fig_inst = scoring.assignments[lead_voice]
    head_up, head_down = head_reach(intervals=())
    lo, hi = melody_register_band(
        sounding_low=fig_inst.sounding_low, sounding_high=fig_inst.sounding_high,
        head_up=head_up, head_down=head_down,
    )
    register_targets: tuple[int, ...] = plan_register_trajectory(
        contour=contour, register_offset=register_offset, n=total_bars, lo=lo, hi=hi,
    )
    # Carry the register trajectory on a GaitVariant (A007: reuse its register_targets
    # field rather than grow FigurationSpec). The other ranks are inert -- the figure
    # families read only register_targets, via fig_register_target. ONE constructor, shared
    # with the spun models' own trajectory (figure_register_trajectory), so the two carriers
    # can never disagree about which GaitVariant fields are load-bearing.
    return FigurationVariety(
        cycle=cycle,
        figure_variant=figure_variant,
        contour_carrier=register_carrier(targets=register_targets),
    )
