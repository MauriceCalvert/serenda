"""The figuration composition_model — the prelude (figure over a bass).

All-figuration, no subject: a continuous figure spun over a progression-
driven harmonic spine (prelude_probe.md). Genres: prelude, moto perpetuo,
toccata figuration. This strategy holds the behaviour that used to live
behind `is_figuration` in brief_resolver, formal_planner and driver.
"""

import random
from fractions import Fraction
from pathlib import Path

from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from figuration.figuration_renderer import render_figuration
from planner import key_journey_resolver
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from planner.progression_planner import plan_figuration_progression


def _span(start_bar: int, bars: int, from_key: str) -> FigurationSpec:
    """One figuration span carrying its model-supplied through-composed
    progression — the descending circle of fifths sized to the span
    (progression_planner.plan_figuration_progression). The upper voice (0)
    figures, the lower (1) supports the bass."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=0,
        progression=plan_figuration_progression(span_bars=bars),
    )


def _figuration_spans(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    total_bars: int,
) -> list[FigurationSpec]:
    """The figuration body: maximal runs of non-cadence bars, split at
    key-journey boundaries so each span sounds in ONE local key
    (prelude_probe.md §4.3). Covers every non-cadence bar from bar 1; the
    cadence stamps own the rest. Each span carries its own through-composed
    progression (see _span)."""
    cadence_bars: set[int] = set()
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            cadence_bars.add(b)

    spans: list[FigurationSpec] = []
    start: int | None = None
    span_key: str | None = None
    for bar in range(1, total_bars + 1):
        if bar in cadence_bars:
            if start is not None:
                spans.append(_span(
                    start_bar=start, bars=bar - start, from_key=span_key,
                ))
                start = None
            continue
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if start is None:
            start, span_key = bar, key
        elif key != span_key:
            spans.append(_span(
                start_bar=start, bars=bar - start, from_key=span_key,
            ))
            start, span_key = bar, key
    if start is not None:
        spans.append(_span(
            start_bar=start, bars=total_bars + 1 - start, from_key=span_key,
        ))
    return spans


class FigurationModel(CompositionModel):
    name = "figuration"

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # Figuration omits the imitative knobs; supply inert, schema-valid
        # defaults so the shared ResolvedBrief stays fully typed. None of
        # these is read on the figuration path (no subject is generated).
        return ModelKnobs(
            subject_length_bars=1,
            inversion_distances=[7] * (voice_count - 1),
            stretto="none",
            opening_degree=1,
            codetta="none",
            archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        # A prelude opens cold on figuration (no exposition), so its recipe
        # is never loaded.
        return None

    def journey_labels(
        self,
        *,
        merged: dict,
        mode_key: str,
        tonic: str,
        dominant_label: str,
        answer_interval: int,
        seed: int,
        scope: str,
    ) -> list[str]:
        # Figuration key plan (prelude_probe.md §4): no subject/answer
        # exposition pair — a tonic-framed development route. The route is
        # the genre's development_journey_* if it ships one, else the minimal
        # I -> V -> I prelude arc.
        dev_journey: list[str] = merged.get(
            f"development_journey_{mode_key}", [dominant_label],
        )
        dev_journey = key_journey_resolver.truncate_journey(
            journey=dev_journey, scope=scope,
        )
        return [tonic] + dev_journey + [tonic]

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        return None

    # --- Seam 3a: content ----------------------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: object,
    ) -> GeneratedSubjectPair | None:
        # The figuration model opens cold on figuration: no subject is
        # generated or stated (prelude_probe.md §4, PD-2).
        return None

    # --- Seam 2: plan --------------------------------------------------------

    def build_sections(
        self,
        *,
        brief: ResolvedBrief,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        arc: DramaturgicArc,
        cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]],
        total_bars: int,
        content_rng: "random.Random",  # no surface variety here; the prelude
                                       # renders a figure, not a seed-varying tune
    ) -> PlanSections:
        figurations: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
        )
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=[],
            episodes=[],
            total_bars=total_bars,
            metre=brief.metre,
            figurations=figurations,
        )
        return PlanSections(
            entries=[],
            episodes=[],
            figurations=figurations,
            harmonic_grid=harmonic_grid,
        )

    # --- Seam 3b: render -----------------------------------------------------

    def render_body(
        self,
        *,
        brief: ResolvedBrief,
        plan: FormalPlan,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        bar_length: Fraction,
        tracer: object,
    ) -> list[Note]:
        # The figuration body (prelude_probe.md §4.5, prelude_full.md): figure
        # over a voice-led bass, realised from the progression grid. Each span's
        # rhythm is COMPUTED per bar from a musical budget (finding #0073), so no
        # cross-span cursor is needed — variety emerges from the arc and harmony.
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            figuration_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=brief.figure_family,
            )
            notes.extend(figuration_notes)
            tracer.trace_render_section(spec=fg, notes=figuration_notes, plan=plan)
        return notes
