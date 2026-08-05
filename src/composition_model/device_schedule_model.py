"""The device-schedule composition_model (operator 2026-07-14; VM rework 2026-07-15).

The mined-grammar composer: a per-TYPE device grammar.yaml (full-empirical schedule) is WALKED
with the length knob R and the fidelity dial lambda into a device PLAN (the FORM). The shared
figure/device/rule VOCABULARY lives in ONE data file (base_recipes.yaml -- except each device's
``span_bars``, which a span-mined slice states for itself in its own grammar) and drives a three-ISA VM
(figure_isa / device_isa / device_rules): each device is EXPANDED through its policy into figuration
spans, so the executor is data-driven (A002 one engine, A003 rules-are-data, A008 pure core), not
a hardcoded if-ladder. Each device leaves a signature recoverable from the notes (the round-trip
gate, device_schedule_roundtrip_test.py):

  sequence.down/up : SPIN the invariant cell down/up the fifths (a descending/ascending rosalia)
  trade            : CARRIER-SWAP -- the figure hands between the voices (alternating lead_role)
  pedal            : a real HELD pedal degree (bass sustains while the upper arpeggiates)
  solo             : a SINGLE unaccompanied voice (the bass is tacet)
  modulate         : a real KEY CHANGE (the schedule-driven key journey steps here)
  close            : the final cadence (shared cadence planner)

ONE executor (this model); the TYPE is the loaded schedule grammar. This module owns the SEAMS --
what each stage of the pipeline asks the model for -- and delegates the parts that are not the
model's own decision: the walk/tiling/journey geometry every seam re-derives
(device_schedule_geometry), the harmonic-necessity texture choice (device_schedule_texture), the
seat draw (device_schedule_seat), the realizer route (device_schedule_vm_route) and the run's own
explanation (device_schedule_tree). See docs/Tier3_Design/device_schedule_executor.md.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction
from pathlib import Path

import tracer as _tracer                          # module: the live TRACE_ENABLED flag (PEP 562)
from common.constants import CADENCE_TELL_TRILL
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    GestureCell,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.device_schedule_geometry import (
    INTRO_BARS,
    plan_devices,
    recipes,
    solo_bars,
    span_bars_of,
    tiled_blocks,
)
# Aliased: ``build_spans`` receives the resolved journey as a parameter of the same name,
# so the DERIVATION keeps a distinct name and the two can never be confused at a call site.
from composition_model.device_schedule_geometry import key_journey as derive_key_journey
from composition_model.device_schedule_seat import seat_spun_cell
from composition_model.device_schedule_texture import auto_texture_sequences
from composition_model.device_schedule_tree import emit_plan_tree, voice_counts
from subject_generator.spun_cell import generate_subject_cell
from device_schedule.device_isa import realise_device
from planner.cadence_planner import plan_cadences
from planner.cell_transforms import augment_cell, can_augment, can_diminish, diminish_cell
from planner.climax_placement import climax_block, liquidation_block
from planner.figure_register_trajectory import stamp_figure_register
from planner.harmonic_grammar import TONIC_CLOSE
from planner.harmonic_planner import plan_harmonic_grid
from planner.phrase_plan import Phrase, plan_phrased_body
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from composition_model.device_schedule_vm_route import render_one_span, resolved_plan
from figuration.figuration_spun_carry import (
    EMPTY_SPUN_CARRY,
    SpunCarry as SpunSeamCarry,
    next_spun_carry,
)
from realizer.realize_seam import SpanCarry, empty_carry
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The floor on emergent length: matches the device_schedule form geometry. A very short walk (a
# cadential miniature at low R) pads up to this so cadence planning has room. R (via span_bars) is
# the sole length source above this floor (S1.2).
_MIN_TOTAL_BARS: int = 8
_CELL_RNG_SALT: int = 0xCE11        # the mined-cell stream (separate so the walk and cell don't collide)

# The piece ends on the final V->I PERFECT AUTHENTIC CADENCE (operator ear 2026-07-15: the earlier
# plagal IV->I "amen" tag after the PAC did not work and was removed). The shared cadence is the
# ending gesture; the cadential-trill tell is dropped (_drop_trill) so the arrival is clean rather
# than a long trill.

_INTRO_FAMILY: str = "head_descent"     # a minim-rest anacrusis + descending quaver tetrachord


class DeviceScheduleModel(CompositionModel):
    name = "device_schedule"

    # --- Seam 1: resolve (inert -- no subject geometry) ----------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        return ModelKnobs(
            subject_length_bars=1, inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none", archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # Inert placeholder: plan_spine owns the real (schedule-driven) key journey. Kept
        # single-key so brief.subject_key_path is well-formed for any incidental consumer.
        return [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    # --- Seam 3a: content (no stated subject pair; the cell is drawn in build_spans) --

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2 (pre): length is a REQUEST (--bars -> brief.schedule_bars, length-targeted walk)
    #     or, with no request, EMERGENT from the walk (S1.2: R the length knob) ---

    def resolve_total_bars(self, *, brief: ResolvedBrief, requested: int | None) -> int | None:
        # A requested length (--bars, stamped onto brief.schedule_bars) is HONORED exactly: the
        # length-targeted walk fills it and the tiling distributes the devices across exactly this many
        # bars, so the seed varies the content and the request fixes the length (any seed -> N bars).
        if brief.schedule_bars is not None:
            return max(_MIN_TOTAL_BARS + INTRO_BARS, brief.schedule_bars)
        # No request -> length is EMERGENT: Sigma span_bars over the R-walked chain (data) + the
        # opening head (1 bar); the piece ends on the walk's final PAC. Floor guards R->0.
        chain = plan_devices(brief=brief)
        bars_of = span_bars_of(brief=brief)
        total = sum(bars_of(dev) for dev in chain) + INTRO_BARS
        return max(_MIN_TOTAL_BARS + INTRO_BARS, total)

    # --- Seam 2a: spine (schedule-driven key journey) ------------------------------------

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int, jitter_rng: "RngSource | None",
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path,
        inversion_interval: int, cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        home: str = brief.home_key
        # continuous_flow -> only the FINAL cadence, in the home key regardless of the interior
        # journey, so a home-anchored provisional journey suffices to place it. The V->I arrival is
        # the piece's ending gesture (lands on the last bar); the cadential trill is dropped so the
        # arrival is clean rather than a long trill.
        arrival_bar: int = total_bars
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=[(1, home)], arc=arc, total_bars=arrival_bar, metre=metre, scoring=scoring,
            templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, continuous=brief.continuous_flow, tracer=tracer,
        )
        cadences = [_drop_trill(c) for c in cadences]
        cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        blocks = tiled_blocks(brief=brief, total_bars=total_bars, cadence_bars=cadence_bars)
        journey = derive_key_journey(blocks=blocks, home=home, cadences=cadences)
        return journey, cadences

    # --- Seam 2b: spans (walk -> per-device figuration spans, expanded by the device ISA) ---

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        blocks = tiled_blocks(brief=brief, total_bars=total_bars, cadence_bars=cadence_bars)
        probe: GestureCell = generate_subject_cell(
            brief=brief, rng=random.Random(brief.seed + _CELL_RNG_SALT),
        )
        # The body's ROOTS, planned once for the whole walk and sliced per device
        # (harmonic_grammar_campaign.md step 3). This replaced a shared descending-fifths cursor
        # that every device advanced for itself, which is why this path took a fifth on 1.000 of
        # its barlines and ran a mean circle chain of 10.71 bars against Bach's 1.39. The skeleton
        # comes first and the devices spend it -- the inverse of the cycle being the generator.
        # Planned here in the planner off the seeded content stream (A005).
        #
        # The walk is now PHRASED (campaign step 3b): it is cut into phrases that each close in a
        # named key, because the fabric alone gave a piece that moves correctly bar to bar and
        # never departs or returns -- one walk from the tonic with one close at the very end. The
        # closes are root degrees only; nothing is stamped on the surface (D017), and the walk
        # runs straight through every phrase seam. The terminal contract is unchanged: the last
        # phrase still resolves home so the handoff to the cadence stamp cannot retrogress
        # (#0053). The body is contiguous by construction -- `tiled_blocks` reserves the opening
        # head at the front and the cadence at the back -- so its first block's bar is its start.
        body_bars: int = sum(bars for _s, bars, _d in blocks)
        body_roots: tuple[int, ...] = ()
        phrases: tuple[Phrase, ...] = ()
        if body_bars:
            body_roots, phrases = plan_phrased_body(
                start_bar=blocks[0][0], bars=body_bars, key_journey=key_journey,
                rng=content_rng, terminal_close=TONIC_CLOSE,
            )
            _trace_phrases(phrases=phrases, tracer=tracer)
        figurations: list[FigurationSpec] = [_head_intro_spec(home=brief.home_key)]
        spent: int = 0
        # The DIMINUTION WAVE at the tonal far point (the slice's mined climax law -- see
        # planner.climax_placement). One block's cell spins at half its durations, so the surface
        # currency halves for that panel and returns: the corpus's "diminution wave", which is one
        # of the three interchangeable devices it places at or just after the far point, and the
        # only one this engine can state today. The cell is transformed HERE, in the planner, and
        # the renderer is untouched -- figuration sits below planner and must not reach up into the
        # transform vocabulary. `can_diminish` is the vocabulary guard (a cell already at the grid
        # unit cannot halve without composing off-grid values), and refusing it simply leaves the
        # piece at one uniform currency, which is what most of the fifteen do.
        climax: "int | None" = (
            climax_block(blocks=blocks, key_journey=key_journey, home=brief.home_key,
                         total_bars=total_bars)
            if can_diminish(cell=probe) else None
        )
        # The TERMINAL LIQUIDATION, the slice's one universal contract (15/15): the final bars
        # collapse in density -- 2-5x to the piece minimum -- so the sole cadence is audible as
        # texture before it is audible as harmony. Augmenting the cell IS that collapse: the same
        # figure at twice the note length, so half as many notes fill the bar. This is the only
        # sanctioned deceleration in the piece, and it is a DENSITY ritard, not a slower prevailing
        # currency (operator ear 2026-08-05: the close "needs to slow down into the cadence").
        # It owns the last block outright -- a climax cannot also be the close (the mined climax
        # ends by 0.75 of the span), so `liquidation` is tested first and `climax` cannot reach it.
        liquidation: "int | None" = (
            liquidation_block(blocks=blocks) if can_augment(cell=probe) else None
        )
        for i, (start, bars, dev) in enumerate(blocks):
            key = key_at_bar(key_journey=key_journey, bar=start)
            block_cell: GestureCell = probe
            if i == liquidation:
                block_cell = augment_cell(cell=probe)
            elif i == climax:
                block_cell = diminish_cell(cell=probe)
            figurations.extend(realise_device(
                recipe=recipes().device(dev), start_bar=start, bars=bars, key=key,
                cell=block_cell, progression=body_roots[spent:spent + bars],
                total_bars=total_bars,
            ))
            spent += bars
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        # applied_dominants: bloom the descending-fifths sequence's V/V (corpus-sparse enrichment,
        # 2026-07-20); device_schedule only, so every other genre's grid is byte-identical.
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figurations, tracer=tracer,
            applied_dominants=True,
        )
        # Auto-texture: a parallel-sixth sequence span that carries a V/V upgrades to a held support
        # (the locked shadow cannot spin the raised leading tone); a V/V-free span keeps parallel 6ths.
        figurations = auto_texture_sequences(
            figurations=figurations, harmonic_grid=harmonic_grid, metre=brief.metre, tracer=tracer,
        )
        figurations = seat_spun_cell(
            brief=brief, figurations=figurations, harmonic_grid=harmonic_grid,
            scoring=scoring, probe=probe, cell_rng_salt=_CELL_RNG_SALT,
        )
        # The per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure
        # sits in, decided here against the FINAL cell and the real grid. Last, because the seat
        # window is a function of the cell's reach and the chord roots are the grid's. It also
        # carries the develop opening lift, which used to be a +-12 inside the seat.
        figurations = stamp_figure_register(
            figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring,
            metre=brief.metre, total_bars=total_bars,
        )
        return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid)

    # --- Seam 3b: render (shared figure engine; solo drops the bass voice; emit the trace tree) ---

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        solo = solo_bars(brief=brief, plan=plan)
        resolved = resolved_plan(brief=brief, plan=plan)         # None unless realizer=="vm"
        notes: list[Note] = []
        counts: dict[int, tuple[int, ...]] = {}
        carry: SpanCarry = empty_carry()
        # The legacy route's seam context: the previous span's closing notes per VOICE, so the next
        # spun span's opening bar is parallel-vetoed against what actually sounded (finding 0177).
        # Taken AFTER the solo drop, so it carries the surface the checker will read.
        spun: SpunSeamCarry = EMPTY_SPUN_CARRY
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            span_notes, carry = render_one_span(
                fg=fg, brief=brief, plan=plan, scoring=scoring, bar_length=bar_length,
                resolved=resolved, carry=carry, spun_carry=spun, tracer=tracer,
            )
            if fg.start_bar in solo:                   # a solo device: drop the bass voice
                span_notes = [n for n in span_notes if n.voice == 0]
            spun = next_spun_carry(notes=span_notes, spec=fg)
            notes.extend(span_notes)
            counts[fg.start_bar] = voice_counts(notes=span_notes, voice_count=plan.voice_count)
            tracer.trace_render_span(spec=fg, notes=span_notes, plan=plan)
        if _tracer.TRACE_ENABLED:                      # build the tree only when tracing (S13)
            emit_plan_tree(
                brief=brief, plan=plan, counts=counts, bar_length=bar_length, tracer=tracer,
            )
        return notes


# --- module helpers -------------------------------------------------------------------------

def _trace_phrases(*, phrases: tuple[Phrase, ...], tracer: Tracer) -> None:
    """Say where the harmony is planned to ARRIVE, and how (D003: a decision the listener is meant
    to hear is a decision the run's own explanation must state). A phrase close adds nothing to
    the surface, so the trace is the only place it is visible before the notes exist."""
    for p in phrases:
        tracer.trace_decision(
            f"L2h Phrase: bars {p.start_bar}-{p.start_bar + p.bars - 1} in {p.key} "
            f"close {p.close_name} {p.close}"
        )


def _head_intro_spec(*, home: str) -> FigurationSpec:
    """The opening head: a minim-rest anacrusis then a descending quaver tetrachord over the first
    ``INTRO_BARS`` bars, in the home key (operator ear 2026-07-15). Announces the descending gesture
    before the spin engages -- a model-authored curtain-up (block-authored, not a walked device)."""
    return FigurationSpec(
        start_bar=1, bars=INTRO_BARS, from_key=home, lead_voice=0,
        progression=(1,) * INTRO_BARS, figure_family=_INTRO_FAMILY, lead_role="soprano",
    )


def _drop_trill(cadence: CadenceSpec) -> CadenceSpec:
    """Drop the cadential-trill tell so the final V->I arrival is clean rather than a long trill
    (operator ear 2026-07-15: the trill was too long)."""
    return dataclasses.replace(
        cadence, tells=tuple(t for t in cadence.tells if t != CADENCE_TELL_TRILL))
