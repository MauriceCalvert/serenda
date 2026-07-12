"""The prelude-arch composition_model -- the WTC prelude's phase-bank grammar.

The verified WTC-prelude catalogue (docs/Tier3_Design/wtc_prelude_analysis) shows the
846-family prelude is NOT one figure spun over a loop: it is one invariant cell
*deployed through contrasting phases* over a single tonic-anchored arch -- the phases
are the grammar (form_dossier S3/S4). This Form realises that phase-bank:

    HEAD -> SPIN (carrier-swapped) -> GATHER -> PEDAL -> [terminal cadence]

- **HEAD**   -- a short tonic-prolongation cell (arpeggio over I-ii-V-I), establishes home.
- **SPIN**   -- the body's developmental heart: the invariant arpeggio cell over a
  DIATONIC descending-fifths sequence with the tonic WITHHELD (no interior cadence),
  split into two spans that CARRIER-SWAP the figure hand-to-hand (form_dossier S3.2).
- **GATHER** -- the bass gathers onto a held DOMINANT pedal, the figure spinning above:
  the tension arrival that gives the arch a goal (S3.5, register-descent pedal-gathering).
- **PEDAL**  -- a held TONIC pedal, the resolution, before the one terminal cadence (S4:
  846's V-pedal -> I-pedal close).
- **RUPTURE** -- the single terminal cadence (D017: one load-bearing close), owned by the
  shared cadence stamp.

It is the phase-bank on the PROVEN figuration renderers (A007): each phase is a typed
FigurationSpec carrying its own figure family (arpeggio / pedal), harmonic function and
register role, rendered by the shared figuration engine -- the variety comes from the
CONTRAST between phases (the anti-loop the catalogue prescribes), not from re-authoring
note production. Determinism (A005): the phase layout is a fixed function of the length;
no RNG. Single home key (v1): the travel is the arch's harmonic-function + textural
journey, not key modulation.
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
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# Phase bar budgets (form_dossier S1/S4: a SHORT head and short pedals frame a long
# spinning body). The SPIN takes the remainder; the pedals are the arrival + resolution.
# The two pedals are ASYMMETRIC -- 3 bars of dominant tension resolving to a shorter 2-bar
# tonic (operator 2026-07-12: "3 and then 2 is nicer" -- equal 4+4 drones over-repeat).
_HEAD_BARS: int = 4
_GATHER_BARS: int = 3
_PEDAL_BARS: int = 2
_MIN_SPIN_BARS: int = 4          # the body must have room to travel (and to carrier-swap)
_ARPEGGIO_FAMILY: str = "arpeggio"
_PEDAL_FAMILY: str = "pedal"
_DOMINANT_DEGREE: int = 5        # the GATHER pedal degree (the dominant pedal)
_TONIC_DEGREE: int = 1           # the PEDAL degree (the tonic pedal) and head close
# The head's tonic-prolongation cell and the spin's descending-fifths stations (one
# chord/bar), tiled to each phase's length. The spin withholds the tonic (no degree 1)
# so the body never cadences internally (form_dossier S3.10, tonic-withholding).
_HEAD_CELL: tuple[int, ...] = (1, 2, 5, 1)          # I-ii-V-I
_SPIN_STATIONS: tuple[int, ...] = (4, 7, 3, 6, 2)   # IV vii iii vi ii (descending fifths)


def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    return tuple(cell[i % len(cell)] for i in range(bars))


def _arpeggio_span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_role: str,
) -> FigurationSpec:
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=_ARPEGGIO_FAMILY, lead_role=lead_role,
    )


def _pedal_span(
    *, start_bar: int, bars: int, key: str, degree: int,
) -> FigurationSpec:
    """A pedal-arrival span: the figure spins over a HELD pedal on *degree* (5 = the
    GATHER dominant pedal, 1 = the PEDAL tonic close). All-drone (pedal_walk_bars unset)
    -- the bass stops walking, the textural contrast that makes the arch arrive."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=(degree,) * bars, figure_family=_PEDAL_FAMILY,
        lead_role="soprano", pedal_degree=degree,
    )


def _phase_spans(*, home_key: str, body_end: int) -> list[FigurationSpec]:
    """The phase-bank arch over body bars [1, body_end]: HEAD, two carrier-swapped SPIN
    spans, GATHER (dominant pedal), PEDAL (tonic pedal). The terminal cadence owns
    [body_end + 1, total]."""
    spin_total: int = body_end - _HEAD_BARS - _GATHER_BARS - _PEDAL_BARS
    assert spin_total >= _MIN_SPIN_BARS, (
        f"prelude arch: {body_end} body bars leave {spin_total} for the spin (need "
        f">= {_MIN_SPIN_BARS}); ask for more total bars (a WTC prelude wants room to "
        f"travel before it gathers onto the pedals)"
    )
    spin_a: int = spin_total // 2                 # carrier-swap: the figure trades hands
    spin_b: int = spin_total - spin_a
    spans: list[FigurationSpec] = []
    bar: int = 1
    spans.append(_arpeggio_span(
        start_bar=bar, bars=_HEAD_BARS, key=home_key,
        progression=_tiled(_HEAD_CELL, _HEAD_BARS), lead_role="soprano"))
    bar += _HEAD_BARS
    spans.append(_arpeggio_span(
        start_bar=bar, bars=spin_a, key=home_key,
        progression=_tiled(_SPIN_STATIONS, spin_a), lead_role="soprano"))
    bar += spin_a
    spans.append(_arpeggio_span(
        start_bar=bar, bars=spin_b, key=home_key,
        progression=_tiled(_SPIN_STATIONS, spin_b), lead_role="bass"))
    bar += spin_b
    spans.append(_pedal_span(
        start_bar=bar, bars=_GATHER_BARS, key=home_key, degree=_DOMINANT_DEGREE))
    bar += _GATHER_BARS
    spans.append(_pedal_span(
        start_bar=bar, bars=_PEDAL_BARS, key=home_key, degree=_TONIC_DEGREE))
    bar += _PEDAL_BARS
    assert bar == body_end + 1, (
        f"prelude arch: phases covered to bar {bar - 1}, expected {body_end}"
    )
    return spans


class PreludeArchModel(CompositionModel):
    name = "prelude_arch"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # No subject: the same inert, schema-valid defaults the figuration Forms supply.
        return ModelKnobs(
            subject_length_bars=1,
            inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none",
            archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # Single home key (v1): the arch's travel is harmonic-function + textural (the
        # descending-fifths spin, the dominant/tonic pedals), not key modulation. The
        # dominant is a GOAL inside the grid (the GATHER pedal), never a key area.
        return [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        final: CadenceSpec = cadences[-1]
        spans: list[FigurationSpec] = _phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars,
        )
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
        # Each phase renders in its own figure family (arpeggio / pedal) over the shared
        # grid -- the phase CONTRAST is the variety (sectional render pattern, A007).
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
