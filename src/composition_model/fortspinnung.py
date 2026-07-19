"""The fortspinnung composition_model -- a circle-of-fifths spun-cell Form.

Fortspinnung is a planner-scheduled Form (design v2,
docs/Tier3_Design/fortspinnung_circle_of_fifths.md), a sibling of ``prelude_arch``:
one invariant cell deployed through a Vordersatz head and a descending-fifths WHEEL
body, closed by the single shared terminal cadence. It replaces the retired
self-sizing fortspinnung "tower" (a piece generator) with a normal N-bar Form.

    HEAD -> WHEEL (carrier-swapped soprano->bass) -> [terminal cadence]

- **HEAD** -- the Vordersatz: states the invariant cell over a short tonic
  prolongation (I-IV-V-I), founding the home key and the figure the piece spins.
- **WHEEL** -- the fortspinnung body: the invariant cell over the diatonic
  descending-fifths wheel (I IV vii iii vi ii V), tiled and phase-aligned to DELIVER
  the dominant to the cadence -- the tonic is WITHHELD as the terminal body bar so
  the body never resolves home (no premature tonic / double cadence, design 4.1). The
  wheel is split into two spans that CARRIER-SWAP the figure hand-to-hand.
- **cadence** -- the one load-bearing terminal close (D017), owned by the shared
  cadence stamp; its dominant-prep resolves the wheel's V home.

Unlike ``prelude_arch`` (an inert, subject-free figuration Form drawing its cell from
the mined head pool), fortspinnung draws its cell from the imitative SUBJECT generator:
a piece's subject/cell MUST come from ``subject_source.generate`` (operator LAW
2026-07-13), reduced to the spun ``GestureCell`` by ``cell_from_subject_pair`` (the
kopfmotiv's pitch-level shape). So ``generate_pair`` yields a real pair and
``resolve_knobs`` is SUBJECT-SHAPED (a real subject length), not prelude_arch's inert
``subject_length_bars=1``.

Single home key (design decision 3, one-key wheel): the travel is the wheel's
harmonic-function journey, not key modulation. Determinism (A005): the cell is drawn
once in the planner (``generate_pair``, deterministic on ``brief.seed``) and carried on
the spans; the executor draws no RNG.
"""

from dataclasses import replace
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
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.fortspinnung_subject_draw import draw_seatable_subject
from figuration.figuration_renderer import render_figuration
from figuration.melody_core.head_from_subject import (
    cell_from_subject_pair,
    spin_model_from_subject_pair,
)
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

# Phase bar budgets. A SHORT Vordersatz head frames a long spinning wheel body; the
# wheel takes the remainder up to the terminal cadence (which owns [body_end+1, total]).
_HEAD_BARS: int = 4
_MIN_WHEEL_BARS: int = 4          # the wheel must have room to travel AND to carrier-swap
# The HEAD states the Vordersatz as a tiled statement cell (spun_gesture, unchanged); the
# WHEEL spins the developmental fort zone as a THREADED circle-of-fifths rosalia over an
# active bass (spun_thread, design 4) -- the surface the poor per-bar-re-anchored
# spun_gesture could not produce (design 3).
_HEAD_FAMILY: str = "spun_gesture"
_THREAD_FAMILY: str = "spun_thread"
# The Vordersatz head cell (I-IV-V-I) and the descending-fifths wheel (I IV vii iii vi
# ii V), tiled to each phase's length. The head founds the key; the wheel is the body's
# developmental engine.
_HEAD_CELL: tuple[int, ...] = (1, 4, 5, 1)              # I-IV-V-I (design 3)
_WHEEL_STATIONS: tuple[int, ...] = (1, 4, 7, 3, 6, 2, 5)  # I IV vii iii vi ii V
_DOMINANT_DEGREE: int = 5         # the wheel DELIVERS the dominant to the cadence

# A subject-SHAPED default: a real multi-note subject (contrast prelude_arch's inert
# subject_length_bars=1), so the generated kopfmotiv carries a spinnable cell. A genre
# YAML may override it; validated positive.
_DEFAULT_SUBJECT_LENGTH_BARS: int = 2
_DEFAULT_ARCHETYPE_BIAS: tuple[str, ...] = ("scalar", "triadic")
_INVERSION_DISTANCE: int = 7      # inert here (the cell is the subject's kopfmotiv only)


def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    return tuple(cell[i % len(cell)] for i in range(bars))


def _wheel_progression(bars: int) -> tuple[int, ...]:
    """The descending-fifths wheel over *bars*, phase-aligned so the LAST bar stands on
    the dominant (degree 5): the wheel delivers V to the cadence stamp and never presents
    the tonic as the terminal body bar (no premature resolution / double cadence, design
    4.1). Earlier bars walk the wheel's stations (an interior tonic is the wheel's own
    circle-of-fifths pass, not a cadence)."""
    assert bars >= 1, f"wheel needs >= 1 bar, got {bars}"
    n: int = len(_WHEEL_STATIONS)
    last: int = n - 1  # index of the dominant (degree 5) in _WHEEL_STATIONS
    return tuple(_WHEEL_STATIONS[(i - (bars - 1) + last) % n] for i in range(bars))


def _span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_role: str, family: str,
) -> FigurationSpec:
    """A HEAD (spun_gesture) or WHEEL (spun_thread) span. The subject-derived material
    (``spun_cell`` for the HEAD, ``spin_model`` for the WHEEL) is left None here -- the
    planner draws it in build_sections (A005) and fills it before rendering."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=family, lead_role=lead_role,
    )


def _fill_material(
    fg: FigurationSpec, *, cell: GestureCell, spin_model: GestureCell,
) -> FigurationSpec:
    """Fill a phase span with its subject-derived material: the WHEEL (spun_thread) carries
    the fort ``spin_model``; the HEAD (spun_gesture) carries the kopfmotiv ``spun_cell``.
    Early-return dispatch (A001) -- _phase_spans emits only these two families."""
    if fg.figure_family == _THREAD_FAMILY:
        return replace(fg, spin_model=spin_model)
    return replace(fg, spun_cell=cell)


def _phase_spans(*, home_key: str, body_end: int) -> list[FigurationSpec]:
    """The phase-bank over body bars [1, body_end]: HEAD (Vordersatz) then two
    carrier-swapped WHEEL spans. The terminal cadence owns [body_end + 1, total]."""
    wheel_total: int = body_end - _HEAD_BARS
    assert wheel_total >= _MIN_WHEEL_BARS, (
        f"fortspinnung: {body_end} body bars leave {wheel_total} for the wheel (need "
        f">= {_MIN_WHEEL_BARS}); ask for more total bars (the wheel needs room to spin "
        f"the descending fifths and to carrier-swap before the cadence)"
    )
    wheel: tuple[int, ...] = _wheel_progression(wheel_total)
    wheel_a: int = wheel_total // 2               # carrier-swap: the figure trades hands
    wheel_b: int = wheel_total - wheel_a
    spans: list[FigurationSpec] = []
    bar: int = 1
    spans.append(_span(
        start_bar=bar, bars=_HEAD_BARS, key=home_key,
        progression=_tiled(_HEAD_CELL, _HEAD_BARS), lead_role="soprano",
        family=_HEAD_FAMILY))
    bar += _HEAD_BARS
    spans.append(_span(
        start_bar=bar, bars=wheel_a, key=home_key,
        progression=wheel[:wheel_a], lead_role="soprano", family=_THREAD_FAMILY))
    bar += wheel_a
    spans.append(_span(
        start_bar=bar, bars=wheel_b, key=home_key,
        progression=wheel[wheel_a:], lead_role="bass", family=_THREAD_FAMILY))
    bar += wheel_b
    assert bar == body_end + 1, (
        f"fortspinnung: phases covered to bar {bar - 1}, expected {body_end}"
    )
    return spans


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
        # One-key wheel (design decision 3): the travel is the wheel's harmonic-function
        # journey, not key modulation -- so the subject stays in home (no answer key).
        return [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        # The piece's cell MUST come from the subject generator (operator LAW
        # 2026-07-13), deterministic on brief.seed. Only the subject's kopfmotiv is used
        # (via cell_from_subject_pair); the answer/countersubject are generated but unused.
        # The HEAD seats the kopfmotiv as a spun_gesture whose seat reserves the cell's
        # reach; a subject whose kopfmotiv over-reaches would abort the Form, so draw the
        # subject whose kopfmotiv SEATS -- deterministic re-draw on the ~10% that don't (#0164).
        return draw_seatable_subject(
            brief=brief, subject_source=subject_source, tracer=tracer,
        )

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        assert pair is not None, "the fortspinnung model needs a subject pair for its cell"
        final: CadenceSpec = cadences[-1]
        spans: list[FigurationSpec] = _phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars,
        )
        # Two subject-derived materials, drawn from the RIGHT zones (design 4.1): the HEAD's
        # statement cell is the KOPFMOTIV (cell_from_subject_pair); the WHEEL's spin model is
        # the FORTSPINNUNG zone (spin_model_from_subject_pair) -- spun-forth material, so the
        # wheel is no longer reduced to a near-fixed tiny incipit. Determinism (A005): both
        # drawn off the seed (generate_pair), reduced here, carried on the spans; the executor
        # draws no RNG.
        cell: GestureCell = cell_from_subject_pair(pair)
        spin_model: GestureCell = spin_model_from_subject_pair(pair)
        spans = [_fill_material(fg, cell=cell, spin_model=spin_model) for fg in spans]
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=spans, tracer=tracer,
        )
        return PlanSections(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
        )

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        # Each phase renders in its own figure family over the shared grid -- the phase
        # CONTRAST is the variety (sectional render pattern, A007).
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            phase_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=family, tracer=tracer,
            )
            notes.extend(phase_notes)
            tracer.trace_render_section(spec=fg, notes=phase_notes, plan=plan)
        return notes
