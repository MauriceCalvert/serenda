"""The derivation-prelude composition model -- whole-piece-aware planning.

Operator ruling 2026-07-21: the planner must borrow and transform previous ideas into
related new ones -- a per-bar derivation ledger with memory -- NOT tile textures and NOT
transcribe one exemplar's order. The schedule grammar (regions, novelty gate, economy
floor, reprise, diminution close) is mined from five little preludes; the chain itself
is composed per seed by ``planner.derivation_scheduler``. Material comes from the
SUBJECT GENERATOR (standing law): the head (kopfmotiv) and tail (kadenz) zones are the
piece's root ideas, every other bar a named transform of an earlier entry.

Rendering is the existing spun engine: one 1-bar FigurationSpec per ledger entry, each
carrying its own derived cell (A007 -- no new note production). Single home key, ONE
final cadence (D017: a continuous prelude stamps no interior close). Feasibility is
fixed at the draw (L021): the subject re-draws deterministically until the zones seat,
every derived cell's reach fits the spun seat, and every bar's figure seat is born in
compass against the real grid.
"""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from cadence.cadence_policy import CadencePolicy, load_policy
from common.constants import CADENCE_POLICY_PATH, CADENCE_SLOT_FINAL
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import ModelKnobs, PlanSections
from composition_model.figuration import FigurationModel
from composition_model.fortspinnung_subject_draw import draw_seatable_subject
from figuration.figuration_spun_gesture import cell_seats_spans
from figuration.melody_core.head_from_subject import (
    cell_from_subject_pair,
    cell_reach_ok,
    cs_body_cell_from_subject_pair,
    cs_body_seats,
    kopfmotiv_seats,
)
from planner import arc_planner, cadence_planner
from planner.derivation_scheduler import build_derivation_ledger, derivation_regions
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant
from planner.material_ledger import LedgerEntry, ledger_to_specs, trace_ledger
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

# Corpus default (189 Bach preludes, 2026-07-21): the little-prelude class runs 16-48
# bars; the operator wants the generational tree to flesh out to ~40 bars with no
# unintended repetition. 40 gives the pool room to reach gen 3-4. --bars still wins.
_DERIVATION_DEFAULT_BARS: int = 40
# Subject-SHAPED knob defaults (this model's own choice, mirroring the fortspinnung
# Form's rationale): a 2-bar subject widens the kopfmotiv duration cap so curated km
# rhythm templates fit (a length-1 subject leaves the cap too small and the generator
# throws "No km rhythm ... at this metre"), and a scalar/triadic bias suits a spun
# prelude figure. A genre YAML may override both.
_DEFAULT_SUBJECT_LENGTH_BARS: int = 2
_DEFAULT_ARCHETYPE_BIAS: tuple[str, ...] = ("scalar", "triadic")
_INVERSION_DISTANCE: int = 7      # inert (the answer/CS are generated but unused)


class PreludeDerivationModel(FigurationModel):
    name = "prelude_derivation"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # Real subject knobs (NOT figuration's inert length-1 defaults): this Form
        # draws a generated pair and spins its head AND tail zones, so the subject
        # must be long enough to carry both a spinnable kopfmotiv and a kadenz tail.
        length: object = merged.get("subject_length_bars", _DEFAULT_SUBJECT_LENGTH_BARS)
        assert isinstance(length, int) and not isinstance(length, bool) and length >= 1, (
            f"subject_length_bars must be a positive integer, got {length!r}"
        )
        bias: object = merged.get("archetype_bias", list(_DEFAULT_ARCHETYPE_BIAS))
        assert isinstance(bias, list) and bias, (
            f"archetype_bias must be a non-empty list, got {bias!r}"
        )
        return ModelKnobs(
            subject_length_bars=length,
            inversion_distances=[_INVERSION_DISTANCE] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none",
            archetype_bias=list(bias),
        )

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # Home -> dominant -> home: an audible passing key journey (Task 2, corpus-grounded --
        # the D-minor little preludes bach.db 926/935/940 tour the dominant and return home
        # ~0.80, no interior cadence). plan_spine anchors the bar boundaries to the derivation
        # REGIONS (region-aligned, not blind-proportional, so the tonal return coincides with
        # the thematic reprise), and keeps the single final cadence (D017: one close). This
        # label list also fills brief.subject_key_path for any incidental consumer.
        return [tonic, dominant_label, tonic]

    def resolve_total_bars(
        self, *, brief: ResolvedBrief, requested: int | None,
    ) -> int | None:
        return requested if requested is not None else _DERIVATION_DEFAULT_BARS

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        # The pair is drawn inside build_sections' seat loop: the gate needs the ledger
        # and the real grid, neither of which exists at this seam.
        return None

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int, jitter_rng: object,
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int],
        templates_path: Path, inversion_interval: int, cadence_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        # A continuous prelude with an audible passing key journey (Task 2): home ->
        # dominant -> home, ONE final cadence (D017). The single explicit final cadence (home)
        # keeps the no-interior-cadence flow; the journey re-keys the grid bar-by-bar
        # (plan_harmonic_grid uses key_at_bar) so the figure travels to the dominant and back
        # without any medial stamp.
        policy: CadencePolicy = load_policy(CADENCE_POLICY_PATH)
        cadences: list[CadenceSpec] = [
            cadence_planner.build_cadence_spec(
                bar=total_bars, slot=CADENCE_SLOT_FINAL, local_key=brief.home_key,
                tension=arc_planner.tension_at(arc=arc, bar=total_bars),
                arc=arc, scoring=scoring, total_bars=total_bars, metre=metre,
                templates_path=templates_path, policy=policy,
                inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            ),
        ]
        # Anchor the key boundaries to the derivation REGIONS (shared source of truth with
        # build_derivation_ledger, so the tonal plan and the derivation plan cannot drift):
        # depart into the dominant mid-development, RETURN home at the reprise start -- so the
        # thematic reprise and the tonal return coincide (a modal v->i home). No jitter: the
        # boundaries must land exactly on the region bars.
        body_end: int = total_bars - cadences[-1].bars
        regions = derivation_regions(body_end=body_end)
        home: str = brief.home_key
        dom: str = dominant(key=home)
        key_journey: list[tuple[int, str]] = [
            (1, home), (regions.dom_start, dom), (regions.reprise_start, home),
        ]
        return key_journey, cadences

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        final: CadenceSpec = cadences[-1]
        body_end: int = total_bars - final.bars
        bl: Fraction = bar_length(metre=brief.metre)
        found: dict = {}

        def seats(candidate: GeneratedSubjectPair) -> bool:
            # The full feasibility gate, run per draw (L021 -- fixed at source): zone
            # seats, ledger built, every derived reach in budget, every bar's figure
            # seat born in compass against the real grid.
            if not (kopfmotiv_seats(pair=candidate) and cs_body_seats(pair=candidate)):
                return False
            entries: list[LedgerEntry] = build_derivation_ledger(
                head=cell_from_subject_pair(pair=candidate),
                cs_body=cs_body_cell_from_subject_pair(pair=candidate),
                body_end=body_end, key_journey=key_journey, content_rng=content_rng,
            )
            if not all(cell_reach_ok(cell=e.cell) for e in entries):
                return False
            specs: list[FigurationSpec] = ledger_to_specs(
                entries=entries, key_journey=key_journey,
            )
            grid: HarmonicGrid = plan_harmonic_grid(
                key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
                total_bars=total_bars, metre=brief.metre, figurations=specs,
                tracer=tracer,
            )
            if not all(
                cell_seats_spans(cell=s.spun_cell, figurations=[s], harmonic_grid=grid,
                                 scoring=scoring, bar_length=bl)
                for s in specs
            ):
                return False
            found.update(entries=entries, specs=specs, grid=grid)
            return True

        draw_seatable_subject(
            brief=brief, subject_source=DEFAULT_SUBJECT_SOURCE, tracer=tracer,
            seats=seats,
            what="derivation prelude: head+CS-body roots, derived-cell reaches, per-bar grid seats",
        )
        trace_ledger(entries=found["entries"], key_journey=key_journey, tracer=tracer)
        validate_figuration_invariants(
            figurations=found["specs"], cadences=cadences, total_bars=total_bars,
        )
        return PlanSections(
            entries=[], episodes=[], figurations=found["specs"],
            harmonic_grid=found["grid"],
        )
