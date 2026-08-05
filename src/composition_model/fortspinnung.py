"""The fortspinnung composition_model -- a circle-of-fifths spun-cell Form.

Fortspinnung is a planner-scheduled Form (design v2,
docs/Tier3_Design/fortspinnung_circle_of_fifths.md), a sibling of ``prelude_arch``:
one invariant cell deployed through a Vordersatz head and a descending-fifths WHEEL
body, closed by the single shared terminal cadence. It replaces the retired
self-sizing fortspinnung "tower" (a piece generator) with a normal N-bar Form.

    HEAD -> WHEEL (key-aligned carrier-swap spans) -> [terminal cadence]

- **HEAD** -- the Vordersatz: states the invariant cell over a short tonic
  prolongation (I-IV-V-I), founding the home key and the figure the piece spins.
- **WHEEL** -- the fortspinnung body: the invariant figure over the diatonic
  descending-fifths wheel (I IV vii iii vi ii V), phase-aligned to DELIVER the dominant
  to the cadence -- the tonic is WITHHELD as the terminal body bar so the body never
  resolves home (no premature tonic / double cadence, design 4.1). The wheel is split
  into key-aligned SPANS following the modulating key journey, carrier-swapped
  hand-to-hand; one interior span is a sustained-pedal RELIEF when the pedal_leap
  idiom is on (fortspinnung_rework.md).
- **cadence** -- the one load-bearing terminal close (D017), owned by the shared
  cadence stamp; its dominant-prep resolves the wheel's V home.

Unlike ``prelude_arch`` (an inert, subject-free figuration Form drawing its cell from
the mined head pool), fortspinnung draws its cell from the imitative SUBJECT generator:
an imitative piece's SUBJECT/cell MUST come from ``subject_source.generate`` (operator
LAW 2026-07-13, rescoped 2026-08-04 to subject material only -- a FIGURE cell is mined,
see ``composition_model.device_schedule_cells``), reduced to the spun ``GestureCell``
by ``cell_from_subject_pair`` (the
kopfmotiv's pitch-level shape). So ``generate_pair`` yields a real pair and
``resolve_knobs`` is SUBJECT-SHAPED (a real subject length), not prelude_arch's inert
``subject_length_bars=1``.

Modulating binary key arch (fortspinnung_rework.md fix 1, reversing the former one-key
wheel of design decision 3): the journey travels tonic -> DOMINANT -> home (the corpus
moto-perpetuo binary); the WHEEL spans are key-aligned to it so each sounds in its own
local key while the invariant figure rides the modulating grid. Determinism (A005): the
cell is drawn once in the planner (``generate_pair``, deterministic on ``brief.seed``) and
carried on the spans; the spanning is a pure function of the key journey; the executor
draws no RNG.
"""

from fractions import Fraction
from pathlib import Path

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
from composition_model.fortspinnung_layout import fill_material, phase_spans
from composition_model.fortspinnung_reseat import (closing_verticals,
                                                   reseat_span_seam)
from composition_model.fortspinnung_subject_draw import draw_seatable_subject
from figuration.figuration_renderer import render_figuration
from figuration.figuration_spun_carry import (
    EMPTY_SPUN_CARRY,
    SpunCarry as SpunSeamCarry,
    next_spun_carry,
)
from figuration.melody_core.head_from_subject import (
    cell_from_subject_pair,
    kopfmotiv_seats,
    spin_model_from_subject_pair,
    spin_model_seats,
)
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


# A subject-SHAPED default: a real multi-note subject (contrast prelude_arch's inert
# subject_length_bars=1), so the generated kopfmotiv carries a spinnable cell. A genre
# YAML may override it; validated positive.
_DEFAULT_SUBJECT_LENGTH_BARS: int = 2
_DEFAULT_ARCHETYPE_BIAS: tuple[str, ...] = ("scalar", "triadic")
_INVERSION_DISTANCE: int = 7      # inert here (the cell is the subject's kopfmotiv only)



class FortspinnungModel(CompositionModel):
    name = "fortspinnung"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # SUBJECT-SHAPED knobs (design 5.1): a real subject length so generate() yields
        # a kopfmotiv with a spinnable cell -- NOT prelude_arch's inert length 1. The
        # imitative subject knobs beyond the length are inert here (only the subject's
        # kopfmotiv is used, never its answer/countersubject/stretto).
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

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # The timid binary KEY arch (fortspinnung_rework.md fix 1, reversing the former
        # one-key wheel of design decision 3): tonic -> DOMINANT -> home, the moto-perpetuo
        # binary the corpus travels (rameau_clavecin form_dossier S4, "modulate, don't
        # transform"). The base plan_spine anchors it per bar (allocate_key_bars, last
        # arrival late); brief.continuous_flow keeps ONE final cadence (no medial stamp).
        # The invariant spun figure rides the modulating grid (the grid keys each bar from
        # key_at_bar, and the spun_thread figure reads slot.local_key), so the surface is
        # unchanged while the key travels -- the anti-stall the one-key wheel lacked.
        return [tonic, dominant_label, tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        # This Form's cell is a SUBJECT, so it MUST come from the subject generator
        # (operator LAW 2026-07-13, rescoped 2026-08-04 to subject material -- a figure
        # cell is mined instead), deterministic on brief.seed. Only the kopfmotiv is used
        # (via cell_from_subject_pair); the answer/countersubject are generated but unused.
        # The HEAD seats the kopfmotiv as a spun_gesture whose seat reserves the cell's
        # reach; a subject whose kopfmotiv over-reaches would abort the Form, so draw the
        # subject whose kopfmotiv SEATS -- deterministic re-draw on the ~10% that don't (#0164).
        return draw_seatable_subject(
            brief=brief, subject_source=subject_source, tracer=tracer,
            seats=lambda pair: kopfmotiv_seats(pair=pair) and spin_model_seats(pair=pair),
            what="fortspinnung: kopfmotiv + fort-zone spin model",
        )

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        assert pair is not None, "the fortspinnung model needs a subject pair for its cell"
        final: CadenceSpec = cadences[-1]
        spans: list[FigurationSpec] = phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars,
            key_journey=key_journey, bass_idiom=brief.bass_idiom,
            content_rng=content_rng,
        )
        # Two subject-derived materials, drawn from the RIGHT zones (design 4.1): the HEAD's
        # statement cell is the KOPFMOTIV (cell_from_subject_pair); the WHEEL's spin model is
        # the FORTSPINNUNG zone (spin_model_from_subject_pair) -- spun-forth material, so the
        # wheel is no longer reduced to a near-fixed tiny incipit. Determinism (A005): both
        # drawn off the seed (generate_pair), reduced here, carried on the spans; the executor
        # draws no RNG.
        cell: GestureCell = cell_from_subject_pair(pair)
        spin_model: GestureCell = spin_model_from_subject_pair(pair)
        spans = [fill_material(fg, cell=cell, spin_model=spin_model) for fg in spans]
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=spans, tracer=tracer,
        )
        return PlanSpans(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
        )

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        # Each phase renders in its own figure family over the shared grid -- the phase
        # CONTRAST is the variety (sectional render pattern, A007). A carrier-swap seam trades
        # the two hands' registers, so each span is octave-reseated to reach its predecessor
        # within the physical leap ceiling (below).
        voice_max_leap: dict[int, int | None] = {
            v: cap.max_leap for v, cap in scoring.voice_capabilities().items()
        }
        compass: dict[int, tuple[int, int]] = scoring.voice_compass()
        notes: list[Note] = []
        prev_close: dict[int, int] = {}
        # The previous span's closing notes, so the WHEEL's thread OPENS out of them instead of
        # at its role target. `reseat_span_seam` below still runs and is still the net -- but it
        # can only move what it is handed, and a seam it cannot close (both stages compass-blocked)
        # is a leap it must leave. Constructing the seam reachable is the fix; reseating it is the
        # guard (D008/D010).
        carry: SpunSeamCarry = EMPTY_SPUN_CARRY
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            phase_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=family, tracer=tracer, spun_carry=carry,
            )
            phase_notes = reseat_span_seam(
                phase_notes=phase_notes, prev_close=prev_close,
                voice_max_leap=voice_max_leap, compass=compass, tracer=tracer,
                start_bar=fg.start_bar,
            )
            notes.extend(phase_notes)
            carry = next_spun_carry(notes=phase_notes, spec=fg)
            for voice, pitch in closing_verticals(phase_notes).items():
                prev_close[voice] = pitch
            tracer.trace_render_span(spec=fg, notes=phase_notes, plan=plan)
        return notes
