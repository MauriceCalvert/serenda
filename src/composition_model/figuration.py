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
from common.constants import FORTSPINNUNG_IDIOM
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.fortspinnung_model import FortspinnungModel
from composition_model.fortspinnung_render import render_continuous_section
from figuration.figuration_renderer import render_figuration
from planner import key_journey_resolver
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from planner.progression_planner import plan_figuration_progression, plan_prelude_arc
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
    harmonic_shape: str = "cycle",
) -> FigurationSpec:
    """One figuration span carrying its model-supplied through-composed
    progression. *harmonic_shape* selects it: "cycle" (default) is the per-span
    descending circle of fifths sized to the span
    (progression_planner.plan_figuration_progression); "wtc_arc" is the whole-body 846
    arc (plan_prelude_arc) -- prolongation head, directed excursion, dominant pedal,
    tonic close -- used when the WTC prelude runs the whole body as ONE home-key span.
    *lead_role* selects which register runs the figure this span (finding #0072):
    "soprano" (the default, figure high over a slow line below) or "bass" (figure low
    under a slow line above). The voice INDEX each maps to is owned by the renderer
    (voice 0 stays above voice 1)."""
    progression: tuple[int, ...] = (
        plan_prelude_arc(span_bars=bars) if harmonic_shape == "wtc_arc"
        else plan_figuration_progression(span_bars=bars)
    )
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=0,
        progression=progression, lead_role=lead_role,
        # 846 held inner voice PARKED: it needs the voice-layout unify (#0156) to render
        # (the 3-voice bass-rhythm guard stalls on the held fill until then). Re-enable by
        # setting this to (harmonic_shape == "wtc_arc") + wtc_prelude voice_count 3.
        held_inner=False,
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
    harmonic_shape: str = "cycle",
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
        _span(start_bar=s, bars=b, from_key=k, lead_role=role,
              harmonic_shape=harmonic_shape)
        for (s, b, k), role in zip(placements, lead_roles)
    ]


class FigurationModel(CompositionModel):
    name = "figuration"

    # --- Idiom dispatch (genre_taxonomy.md S3, Phase 1) ----------------------
    # The figuration Form hosts several surface idioms. Every "figure" idiom
    # (broken_chord, chromatic, walking_bass, scalar) renders through the shared
    # figure engine below, parametrised by figure_family -- the historical
    # figuration behaviour, byte-identical. The `fortspinnung` idiom re-homes the
    # self-contained tower (genre_pluralism.md S6): it owns a whole content
    # generator (its own emergent length, modulating spine and event stream), so
    # its PLANNING seams delegate to the tower strategy (kept as an object but
    # REMOVED from the MODELS registry -- no `form: fortspinnung`). #0152
    # convergence: the RENDER no longer diverges -- the tower's through-composed
    # body is ONE first-class CONTINUOUS FigurationSpec that the shared render_body
    # below renders (render_continuous_section), so the two figuration idioms share
    # one render path. The chord-grained tour / engine / head-rider planner stays
    # the idiom's native content behind that boundary (the remaining debt, S7).
    _fortspinnung: FortspinnungModel = FortspinnungModel()

    def _idiom_delegate(self, idiom: str | None) -> CompositionModel | None:
        """The idiom's own content-generation strategy, or None for the shared
        figure path. Only fortspinnung diverges from the figure engine."""
        return self._fortspinnung if idiom == FORTSPINNUNG_IDIOM else None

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
        delegate = self._idiom_delegate(merged.get("idiom"))
        if delegate is not None:
            return delegate.journey_labels(
                merged=merged, mode_key=mode_key, tonic=tonic,
                dominant_label=dominant_label, answer_interval=answer_interval,
                seed=seed, scope=scope,
            )
        # The WTC arc keeps the WHOLE body in the home key (846): the dominant is a
        # harmonic GOAL (a V pedal in plan_prelude_arc's grid), never a key area, so the
        # body is ONE span the arc spans. No I -> V -> I key modulation.
        if merged.get("harmonic_shape") == "wtc_arc":
            return [tonic]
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
        # generated or stated (prelude_probe.md S4, PD-2). The fortspinnung idiom
        # also states no subject, so this is idiom-agnostic.
        return None

    # --- Seam 2 (pre): length ------------------------------------------------

    def resolve_total_bars(
        self, *, brief: ResolvedBrief, requested: int | None,
    ) -> int | None:
        # The fortspinnung idiom self-sizes to its spun tour (delegate); every
        # figure idiom honours the requested length (the base identity).
        delegate = self._idiom_delegate(brief.idiom)
        if delegate is not None:
            return delegate.resolve_total_bars(brief=brief, requested=requested)
        return super().resolve_total_bars(brief=brief, requested=requested)

    # --- Seam 2a: spine ------------------------------------------------------

    def plan_spine(
        self,
        *,
        brief: ResolvedBrief,
        total_bars: int,
        jitter_rng: "RngSource | None",
        arc: DramaturgicArc,
        scoring: Scoring,
        metre: tuple[int, int],
        templates_path: Path,
        inversion_interval: int,
        cadence_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        # The fortspinnung idiom owns a modulating tour spine with no shared
        # cadence (delegate); every figure idiom uses the shared allocate+
        # plan_cadences spine (the base default) -- byte-identical.
        delegate = self._idiom_delegate(brief.idiom)
        if delegate is not None:
            return delegate.plan_spine(
                brief=brief, total_bars=total_bars, jitter_rng=jitter_rng,
                arc=arc, scoring=scoring, metre=metre,
                templates_path=templates_path, inversion_interval=inversion_interval,
                cadence_rng=cadence_rng, tracer=tracer,
            )
        return super().plan_spine(
            brief=brief, total_bars=total_bars, jitter_rng=jitter_rng, arc=arc,
            scoring=scoring, metre=metre, templates_path=templates_path,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            tracer=tracer,
        )

    # --- Seam 2b: sections ---------------------------------------------------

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
        delegate = self._idiom_delegate(brief.idiom)
        if delegate is not None:
            return delegate.build_sections(
                brief=brief, pair=pair, scoring=scoring, arc=arc,
                cadences=cadences, key_journey=key_journey, total_bars=total_bars,
                content_rng=content_rng, tracer=tracer,
            )
        figurations: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
            figure_trading=brief.figure_trading, harmonic_shape=brief.harmonic_shape,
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
        # The figuration body (prelude_probe.md S4.5, prelude_full.md): figure over a
        # voice-led bass, realised from the progression grid. Idiom-AGNOSTIC (#0152):
        # the render seam no longer delegates. A CONTINUOUS span -- the fortspinnung
        # tower's through-composed body, whose harmony lives in the modulating grid --
        # renders via render_continuous_section (the tower events over that grid); a
        # bar-tiled span renders via the shared figure engine, parametrised by
        # figure_family. Both share this one loop and its tracing. Each figure span's
        # rhythm is COMPUTED per bar from a musical budget (finding #0073), so no
        # cross-span cursor is needed -- variety emerges from the arc and harmony.
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            if fg.continuous:
                span_notes: list[Note] = render_continuous_section(
                    brief=brief, grid=plan.harmonic_grid,
                )
            else:
                span_notes = render_figuration(
                    spec=fg, scoring=scoring, bar_length=bar_length,
                    metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                    figure_family=brief.figure_family, tracer=tracer,
                )
            notes.extend(span_notes)
            tracer.trace_render_section(spec=fg, notes=span_notes, plan=plan)
        return notes
