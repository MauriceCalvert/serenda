"""Plan the Arch's sequence approaches and light phrase articulations."""

from dataclasses import replace

from common.constants import SPUN_FIGURE_FAMILIES, VALID_DURATIONS
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, ResolvedBrief
from common.domain_breath_plan import BreathPlan
from common.constants_breath import BREATH_KIND_SEAM, BREATH_KIND_SPIN_END
from planner.cell_transforms import retrograde_cell, step_run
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


def _head_fragments(cell: GestureCell) -> tuple[GestureCell, ...]:
    """Keep the opening attacks and sustain the last across the deleted tail."""
    return tuple(
        GestureCell(intervals=cell.intervals[:count - 1],
                    durations=(*cell.durations[:count - 1], sum(cell.durations[count - 1:])))
        for count in range(2, len(cell.durations))
        if sum(cell.durations[count - 1:]) in VALID_DURATIONS
    )


def arch_development_material(
    *, spans: list[FigurationSpec], phases: list[tuple[str, FigurationSpec]], climax_bar: int,
    grid: HarmonicGrid, metre: tuple[int, int], tracer: Tracer,
) -> list[FigurationSpec]:
    """Fragment the head on the ascent, turn it at the crest, then unwind in steps."""
    output: list[FigurationSpec] = []
    bl = bar_length(metre=metre)
    for (phase, _), span in zip(phases, spans, strict=True):
        if phase != "SPIN":
            output.append(span)
            continue
        cell = span.spun_cell
        assert cell is not None, f"Arch SPIN bar {span.start_bar} needs its source cell before development"
        fragment = next((candidate for candidate in _head_fragments(cell) if all(
            attacks_every_chord(cell=candidate, bar=bar, bar_length=bl, grid=grid)
            for bar in range(span.start_bar, span.start_bar + span.bars)
        )), cell)
        if span.start_bar + span.bars <= climax_bar:
            material, treatment = (fragment, "head fragment") if fragment != cell else (
                step_run(cell=cell, direction=1), "ascending steps")
        elif span.start_bar <= climax_bar:
            reversed_cell = retrograde_cell(cell=cell)
            material, treatment = (reversed_cell, "retrograde") if all(
                attacks_every_chord(cell=reversed_cell, bar=bar, bar_length=bl, grid=grid)
                for bar in range(span.start_bar, span.start_bar + span.bars)
            ) else (step_run(cell=fragment, direction=-1), "descending steps")
        else:
            material, treatment = step_run(cell=fragment, direction=-1), "descending steps"
        tracer.trace_decision(f"L2p Arch development bar {span.start_bar}: {treatment}, {len(material.durations)} attacks per cell")
        output.append(replace(span, spun_cell=material))
    return output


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
