"""Plan the Arch's sequence approaches and light phrase articulations."""

from dataclasses import replace

from common.constants import SPUN_FIGURE_FAMILIES
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, ResolvedBrief
from common.domain_breath_plan import BreathPlan
from common.constants_breath import BREATH_KIND_SEAM, BREATH_KIND_SPIN_END
from planner.cell_transforms import retrograde_cell
from planner.phrase_breath_ends import arch_phrase_ends
from planner.phrase_breath_plan import plan_breaths
from planner.relief_schedule import relieved_bar_statable
from theory.cell_attack import attacks_every_chord
from theory.metre import bar_length
from tracer import Tracer


def arch_spun_material(
    *, phases: list[tuple[str, FigurationSpec]], cell: GestureCell, climax_bar: int, tracer: Tracer,
) -> list[FigurationSpec]:
    """Sequence the cell on SPIN approaches to key arrivals and GATHER."""
    spans: list[FigurationSpec] = []
    for (phase, span), (next_phase, following) in zip(phases, phases[1:]):
        if span.figure_family not in SPUN_FIGURE_FAMILIES:
            spans.append(span)
            continue
        develop: str | None = None
        if phase == "SPIN" and (span.from_key != following.from_key or next_phase == "GATHER"):
            develop = "ascend" if following.start_bar <= climax_bar and next_phase != "GATHER" else "descend"
            tracer.trace_decision(f"L2p Arch sequence {develop}: bar {span.start_bar} toward bar {following.start_bar}")
        spans.append(replace(span, spun_cell=cell, spun_develop=develop))
    return [*spans, phases[-1][1]]


def arch_climax_material(
    *, spans: list[FigurationSpec], phases: list[tuple[str, FigurationSpec]], climax_bar: int,
    grid: HarmonicGrid, metre: tuple[int, int], tracer: Tracer,
) -> list[FigurationSpec]:
    """Reverse the head's contour and rhythm on the SPIN turn carrying the crest."""
    for i, ((phase, _), span) in enumerate(zip(phases, spans, strict=True)):
        if phase != "SPIN" or not span.start_bar <= climax_bar < span.start_bar + span.bars:
            continue
        cell = span.spun_cell
        assert cell is not None, f"Arch SPIN bar {span.start_bar} needs its source cell before development"
        developed = retrograde_cell(cell=cell)
        bl = bar_length(metre=metre)
        if developed == cell or not all(
            attacks_every_chord(cell=developed, bar=bar, bar_length=bl, grid=grid)
            for bar in range(span.start_bar, span.start_bar + span.bars)
        ):
            return spans
        tracer.trace_decision(f"L2p Arch crest development: retrograde cell at bar {span.start_bar}")
        return [*spans[:i], replace(span, spun_cell=developed), *spans[i + 1:]]
    return spans


def _phrase_relief(
    *, spans: list[FigurationSpec], ends: dict[int, frozenset[str]],
    grid: HarmonicGrid, metre: tuple[int, int],
) -> list[FigurationSpec]:
    """Augment the figure at feasible SPIN phrase ends over the existing harmony."""
    return [
        replace(span, relief_bars=frozenset(
            bar for bar in range(span.start_bar, span.start_bar + span.bars)
            if ends.get(bar, frozenset()) & {BREATH_KIND_SEAM, BREATH_KIND_SPIN_END}
            and relieved_bar_statable(span=span, bar=bar, grid=grid, metre=metre)
        )) if span.figure_family in SPUN_FIGURE_FAMILIES else span
        for span in spans
    ]


def arch_phrase_treatment(
    *, spans: list[FigurationSpec], phases: list[tuple[str, FigurationSpec]],
    grid: HarmonicGrid, brief: ResolvedBrief, tracer: Tracer,
) -> tuple[list[FigurationSpec], BreathPlan]:
    """Stamp the relief and breath plan before laying out the player's line."""
    ends = arch_phrase_ends(
        figurations=spans, head=next(span for phase, span in phases if phase == "HEAD"),
        spin=tuple(span for phase, span in phases if phase == "SPIN"))
    spans = _phrase_relief(spans=spans, ends=ends, grid=grid, metre=brief.metre)
    tracer.trace_decision(f"L2p Arch phrase relief bars: {sorted(b for span in spans for b in span.relief_bars or ())}")
    breath = plan_breaths(ends=ends, figurations=spans, harmonic_grid=grid,
                          metre=brief.metre, tempo_bpm=brief.tempo_bpm, tracer=tracer)
    return spans, breath
