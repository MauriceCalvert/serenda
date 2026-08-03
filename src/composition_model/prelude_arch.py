"""The prelude-arch composition_model -- the WTC prelude's phase-bank grammar.

The verified WTC-prelude catalogue (docs/Tier3_Design/wtc_prelude_analysis) shows the
846-family prelude is NOT one figure spun over a loop: it is one invariant cell
*deployed through contrasting phases* over a single tonic-anchored arch -- the phases
are the grammar (form_dossier S3/S4). This Form realises that phase-bank:

    HEAD -> SPIN (carrier-swapped) -> GATHER -> PEDAL -> [terminal cadence]

- **HEAD**   -- states the invariant cell over a short tonic prolongation (I-ii-V-I),
  establishing both the home key and the figure the whole piece spins.
- **SPIN**   -- the body's developmental heart: the invariant cell over a DIATONIC
  descending-fifths sequence with the tonic WITHHELD (no interior cadence), split into
  two spans that CARRIER-SWAP the figure hand-to-hand (form_dossier S3.2).
- **GATHER** -- the bass gathers onto a held DOMINANT pedal, the figure spinning above:
  the tension arrival that gives the arch a goal (S3.5, register-descent pedal-gathering).
- **PEDAL**  -- a held TONIC pedal, the resolution, before the one terminal cadence (S4:
  846's V-pedal -> I-pedal close).
- **RUPTURE** -- the single terminal cadence (D017: one load-bearing close), owned by the
  shared cadence stamp.

It is the phase-bank on the PROVEN figuration renderers (A007): each phase is a typed
FigurationSpec carrying its own figure family (spun_gesture / pedal), harmonic function
and register role, rendered by the shared figuration engine -- the variety comes from the
CONTRAST between phases (the anti-loop the catalogue prescribes), not from re-authoring
note production.

The invariant cell is a MINED head gesture drawn per seed (choose_head, the per-composer
mined vocabulary): a signed interval SHAPE plus its coupled RHYTHM, spun -- tiled to fill
each chord -- through the HEAD and the two SPIN spans (the spun_gesture family). Different
seeds draw different real Bach openings, so the whole piece differs, not just its final
cadence (the seed-near-determinism the earlier fixed arpeggio left). "Gestures, not
templates" (operator 2026-07-12): the cell is a drawn gesture, never a hand-authored
degree/harmony template. Determinism (A005): the gesture is drawn ONCE in the planner
(build_spans, off content_rng) and carried on the spans; the executor draws no RNG.
Single home key (v1): the travel is the arch's harmonic-function + textural journey, not
key modulation.
"""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants import VALID_FIGURE_FAMILIES
from common.constants_prelude import (
    DOMINANT_PEDAL_BARS as _GATHER_BARS,
    HEAD_BARS as _HEAD_BARS,
    MIN_SPIN_BARS as _MIN_SPIN_BARS,
    STATIONS_HEAD as _HEAD_CELL,
    STATIONS_SPIN as _SPIN_STATIONS,
    TONIC_PEDAL_BARS as _PEDAL_BARS,
)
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
from composition_model.pedal_surface import draw_pedal_scale_bars
from figuration.figuration_renderer import render_figuration
from figuration.melody_core.melody_head import (
    DEFAULT_GESTURE_VOCAB, GestureVocab, choose_head,
)
from planner.figure_register_trajectory import stamp_figure_register
from planner.harmonic_grammar import OPEN_CLOSE, plan_grammar_progression
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from theory.gestures import GestureSeed
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

# Phase bar budgets (form_dossier S1/S4: a SHORT head and short pedals frame a long
# spinning body). The SPIN takes the remainder; the pedals are the arrival + resolution.
# The two pedals are ASYMMETRIC -- 3 bars of dominant tension resolving to a shorter 2-bar
# tonic (operator 2026-07-12: "3 and then 2 is nicer" -- equal 4+4 drones over-repeat).
# The budgets + station patterns are NORMATIVE, so they live in common.constants_prelude
# (L002); imported at the top under this module's historical private names
# (_HEAD_BARS/_GATHER_BARS/_PEDAL_BARS/_MIN_SPIN_BARS/_HEAD_CELL/_SPIN_STATIONS).
_SPUN_FAMILY: str = "spun_gesture"   # HEAD + the two SPIN spans spin the drawn gesture
_PEDAL_FAMILY: str = "pedal"
_DOMINANT_DEGREE: int = 5        # the GATHER pedal degree (the dominant pedal)
_TONIC_DEGREE: int = 1           # the PEDAL degree (the tonic pedal) and head close
# The SPIN departs from the subdominant -- the HEAD has just closed I-ii-V-I, so the body opens by
# leaving the tonic it established rather than restating it. It is `STATIONS_SPIN`'s own first
# degree, kept when the tiling behind it was replaced by the grammar.
_SPIN_OPENING_DEGREE: int = 4


def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    return tuple(cell[i % len(cell)] for i in range(bars))


def _spun_span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_role: str,
) -> FigurationSpec:
    """A HEAD/SPIN span in the spun_gesture family. ``spun_cell`` is left None here --
    the phase layout is a fixed function of the length (no RNG, so the budget assert is
    testable standalone); the planner draws the mined cell in build_spans (A005) and
    fills it onto every spun span before rendering."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=_SPUN_FAMILY, lead_role=lead_role,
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


def _phase_spans(
    *, home_key: str, body_end: int, content_rng: "RngSource",
) -> list[FigurationSpec]:
    """The phase-bank arch over body bars [1, body_end]: HEAD, two carrier-swapped SPIN
    spans, GATHER (dominant pedal), PEDAL (tonic pedal). The terminal cadence owns
    [body_end + 1, total].

    The SPIN's roots come from the grammar now, not from `STATIONS_SPIN` tiled
    (harmonic_grammar_campaign step 3). Measured over the 36-piece sweep, the tiled cycle took a
    fifth on 0.598 of this genre's barlines against Bach's 0.178 and ran a mean chain of 2.42
    bars against his 1.39. What the tiling asserted is kept as an explicit CONTRACT rather than
    as a side effect of the constant: the spin withholds the TONIC for its whole length (so the
    arch has somewhere to arrive) and closes nothing (it hands to the dominant PEDAL, not to a
    cadence). The HEAD keeps its authored cadential cell -- a tonic prolongation is a structural
    anchor, and prolongation is first-class in the corpus (0.147) rather than something the
    fabric should be asked to rediscover.

    **The spin is deliberately NOT phrased** (campaign step 3b), and the reason is the arch's own
    form rather than a limitation of the phrase plan. It was wired to `plan_phrased_body` and
    measured, and it was wrong on all three counts:

    * The spin WITHHOLDS the tonic, so the only legal closes are the two half closes and both end
      on degree 5. Every phrase therefore lands on the same chord, which makes the dominant an
      attractor: `same` rose to 0.195 of barlines and hard `literal_repeat` faults went 3 -> 21
      over the 18-piece sweep (the spun families tile one invariant cell per chord, so a repeated
      root is a repeated bar).
    * It bought NO interior arrival. The measured V -> I count per piece was 2 before and 2 after
      -- the HEAD's own cadential cell and the GATHER -> PEDAL resolution, both structural.
    * And it works against the form. Four dominant arrivals before the GATHER devalue the GATHER,
      which IS this piece's dominant arrival. The arch already departs and returns; its carrier is
      the phase bank (HEAD establishes, SPIN withholds, GATHER arrives, PEDAL resolves), not a
      phrase sequence. Phrasing a tonic-withheld span can only ever add dominants to a span whose
      job is to postpone one.

    Phrasing belongs where the tonic is free and the body is otherwise undifferentiated: the
    device-schedule preludes and the fortspinnung wheel."""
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
    spans.append(_spun_span(
        start_bar=bar, bars=_HEAD_BARS, key=home_key,
        progression=_tiled(_HEAD_CELL, _HEAD_BARS), lead_role="soprano"))
    bar += _HEAD_BARS
    # ONE walk over the whole spin, sliced across the carrier swap, so the harmony runs straight
    # through the hand-trade instead of restarting at it. Unphrased -- see the docstring.
    spin: tuple[int, ...] = plan_grammar_progression(
        bars=spin_a + spin_b, key=home_key, rng=content_rng,
        opening_degree=_SPIN_OPENING_DEGREE, close=OPEN_CLOSE,
        avoid=frozenset({_TONIC_DEGREE}),
    )
    spans.append(_spun_span(
        start_bar=bar, bars=spin_a, key=home_key,
        progression=spin[:spin_a], lead_role="soprano"))
    bar += spin_a
    spans.append(_spun_span(
        start_bar=bar, bars=spin_b, key=home_key,
        progression=spin[spin_a:], lead_role="bass"))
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

    def __init__(self, *, vocab: GestureVocab = DEFAULT_GESTURE_VOCAB,
                 spun_family: str = _SPUN_FAMILY) -> None:
        """The head-gesture pool this model draws its invariant cell from, and the
        second-voice TEXTURE its HEAD/SPIN spans render in.

        `spun_family` selects which spun family renders those spans. The default is the
        shipped one (`spun_gesture`: the figure over a HELD strong-beat support), so
        every existing prelude is byte-unchanged. The siblings share this model's whole
        span geometry and differ ONLY in the second voice
        (figuration_spun_gesture's own contract), so the choice is a texture, not a
        different piece: `spun_dialogue` gives the follower a moving peer counter-line
        instead of two held chord tones a bar.

        Held support is not a defect -- it is the BWV 846 prelude this model was built
        for. It becomes wrong only when the pinned material comes from a prelude whose
        two hands both run (BWV 847), which is a mismatch between specimen and model,
        not a fault in either.

        Injected exactly as ``choose_head`` already takes it and as
        ``generate_pair`` takes a ``SubjectSource`` -- a parameter with a
        production default, never a global. The registry keeps constructing
        the singleton with the default, so the composed result is unchanged;
        a caller wanting a PINNED cell (the Bach-vs-engine divergence study
        pins BWV 847's opening figure) constructs its own model with its own
        vocab and hands it to ``driver.compose``.

        This does not make the model stateful in the sense base.py forbids: a
        vocabulary provider is a read-only dependency resolved once at
        construction, not per-piece state carried between compositions.
        """
        assert spun_family in VALID_FIGURE_FAMILIES, (
            f"unknown spun_family {spun_family!r}; known: "
            f"{sorted(VALID_FIGURE_FAMILIES)}")
        self._vocab: GestureVocab = vocab
        self._spun_family: str = spun_family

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

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        final: CadenceSpec = cadences[-1]
        spans: list[FigurationSpec] = _phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars,
            content_rng=content_rng,
        )
        # Draw the piece's INVARIANT cell here in the planner (A005): one mined head
        # gesture (choose_head -- the per-composer mined vocabulary, mode-congruent),
        # spun -- shape AND coupled rhythm -- through every HEAD/SPIN chord. A different
        # seed draws a different real Bach opening, so the whole piece differs, not just
        # its final cadence (the seed-variety gap the fixed arpeggio left). Filled onto
        # the spun_gesture spans; the pedal/cadence phases are untouched. "Gestures, not
        # templates" (operator 2026-07-12).
        head: GestureSeed = choose_head(
            brief=brief, span_bars=total_bars, bl=bar_length(metre=brief.metre),
            rng=content_rng, vocab=self._vocab,
        )
        cell: GestureCell = GestureCell(
            intervals=head.intervals, durations=head.durations,
        )
        # The pedal phases' upper SURFACE (#0165, and the arch's own #0246): which of the
        # all-drone GATHER/PEDAL bars run a stepwise cascade rather than the three-tone
        # broken chord. Drawn here in the planner (A005). The arch's pedal arrival stated
        # three pitches per two-bar unit, which is what blind evaluators heard as the piece
        # running out rather than arriving.
        scale_bars: frozenset[int] = draw_pedal_scale_bars(
            spans=[fg for fg in spans if fg.figure_family == _PEDAL_FAMILY],
            rng=content_rng,
        )
        spans = [
            replace(fg, spun_cell=cell, figure_family=self._spun_family)
            if fg.figure_family == _SPUN_FAMILY
            else replace(fg, pedal_scale_bars=scale_bars)
            for fg in spans
        ]
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=spans, tracer=tracer,
        )
        # The per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure
        # sits in. The arch's own carrier swap is where it earns its keep -- SPIN-b hands the
        # figure to the bass, so the register HOME moves (64 -> 52) and the trajectory makes
        # that one deliberate octave event instead of a per-bar argmin's accident.
        spans = stamp_figure_register(
            figurations=spans, harmonic_grid=harmonic_grid, scoring=scoring,
            metre=brief.metre, total_bars=total_bars,
        )
        return PlanSpans(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
        )

    def render_model_body(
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
            tracer.trace_render_span(spec=fg, notes=phase_notes, plan=plan)
        return notes
