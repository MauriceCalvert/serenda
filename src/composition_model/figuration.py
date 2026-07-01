"""The figuration composition_model -- the prelude (figure over a bass).

All-figuration, no subject: a continuous figure spun over a progression-
driven harmonic spine (prelude_probe.md). Genres: prelude, moto perpetuo,
toccata figuration. This strategy holds the behaviour that used to live
behind `is_figuration` in brief_resolver, formal_planner and driver.
"""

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
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# A span must be at least this many bars to host a figure trade (finding
# #0072): a running passage that passes to the other hand needs room, so a
# one-bar span inherits the prior register role rather than flipping for a
# single bar. Module-private (only the figuration model's lead-role planner
# reads it), so it lives here at minimal scope.
_MIN_TRADE_SPAN_BARS: int = 2


def _span(
    start_bar: int, bars: int, from_key: str, lead_role: str,
) -> FigurationSpec:
    """One figuration span carrying its model-supplied through-composed
    progression -- the descending circle of fifths sized to the span
    (progression_planner.plan_figuration_progression). *lead_role* selects which
    register runs the figure this span (finding #0072): "soprano" (the default,
    figure high over a slow line below) or "bass" (figure low under a slow line
    above). The voice INDEX each maps to is owned by the renderer (voice 0 stays
    above voice 1)."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=0,
        progression=plan_figuration_progression(span_bars=bars),
        lead_role=lead_role,
    )


def _assign_lead_roles(
    spans: list[tuple[int, int, str]], figure_trading: bool,
) -> list[str]:
    """The per-span register lead role (finding #0072). With trading OFF every
    span leads from the soprano (byte-identical to the pre-trade engine). With
    trading ON the figure TRADES between the hands across sections: the prelude
    opens in the bright soprano register and the lead flips at each span that is
    long enough to host a real running passage (a trade needs room -- a one-bar
    span inherits the prior role rather than flipping for a single bar, so the
    placement follows the section BUDGET, not a blind per-index toggle, D005).

    *spans* is the (start_bar, bars, key) list in playing order."""
    if not figure_trading:
        return ["soprano"] * len(spans)
    roles: list[str] = []
    current: str = "soprano"  # the prelude opens bright (the historical register)
    for i, (_start, bars, _key) in enumerate(spans):
        if i == 0:
            roles.append(current)
            continue
        # A span long enough to carry a running figure flips the lead; a
        # too-short span (no room for a trade) holds the previous role.
        if bars >= _MIN_TRADE_SPAN_BARS:
            current = "bass" if current == "soprano" else "soprano"
        roles.append(current)
    return roles


def _figuration_spans(
    cadences: list[CadenceSpec],
    key_journey: list[tuple[int, str]],
    total_bars: int,
    figure_trading: bool = False,
) -> list[FigurationSpec]:
    """The figuration body: maximal runs of non-cadence bars, split at
    key-journey boundaries so each span sounds in ONE local key
    (prelude_probe.md S4.3). Covers every non-cadence bar from bar 1; the
    cadence stamps own the rest. *figure_trading* defaults False (no trade) so
    the shared callers -- the periodic gait model reuses this span-splitter -- stay
    byte-identical; only the prelude opts in. Each span carries its own
    through-composed
    progression (see _span) and its register lead role (see _assign_lead_roles,
    finding #0072)."""
    cadence_bars: set[int] = set()
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            cadence_bars.add(b)

    placements: list[tuple[int, int, str]] = []
    start: int | None = None
    span_key: str | None = None
    for bar in range(1, total_bars + 1):
        if bar in cadence_bars:
            if start is not None:
                placements.append((start, bar - start, span_key))
                start = None
            continue
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if start is None:
            start, span_key = bar, key
        elif key != span_key:
            placements.append((start, bar - start, span_key))
            start, span_key = bar, key
    if start is not None:
        placements.append((start, total_bars + 1 - start, span_key))

    lead_roles: list[str] = _assign_lead_roles(
        spans=placements, figure_trading=figure_trading,
    )
    return [
        _span(start_bar=s, bars=b, from_key=k, lead_role=role)
        for (s, b, k), role in zip(placements, lead_roles)
    ]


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
        # Figuration key plan (prelude_probe.md S4): no subject/answer
        # exposition pair -- a tonic-framed development route. The route is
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
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        # The figuration model opens cold on figuration: no subject is
        # generated or stated (prelude_probe.md S4, PD-2).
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
        content_rng: "RngSource",  # no surface variety here; the prelude
                                       # renders a figure, not a seed-varying tune
        tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        figurations: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
            figure_trading=brief.figure_trading,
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
            tracer=tracer,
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
        tracer: Tracer,
    ) -> list[Note]:
        # The figuration body (prelude_probe.md S4.5, prelude_full.md): figure
        # over a voice-led bass, realised from the progression grid. Each span's
        # rhythm is COMPUTED per bar from a musical budget (finding #0073), so no
        # cross-span cursor is needed -- variety emerges from the arc and harmony.
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            figuration_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=brief.figure_family, tracer=tracer,
            )
            notes.extend(figuration_notes)
            tracer.trace_render_section(spec=fg, notes=figuration_notes, plan=plan)
        return notes
