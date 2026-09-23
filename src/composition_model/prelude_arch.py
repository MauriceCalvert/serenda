"""The prelude-arch composition_model -- the WTC prelude's phase-bank grammar, on the VM.

The verified WTC-prelude catalogue (the WTC 846 prelude catalogue (source dossier retired in the canonical.db rebuild, #0269)) shows the
846-family prelude is NOT one figure spun over a loop: it is one invariant cell
*deployed through contrasting phases* over a single tonic-anchored arch -- the phases
are the grammar (form_dossier S3/S4). This Form realises that phase-bank:

    HEAD -> SPIN (carrier-swapped) -> GATHER -> PEDAL -> [terminal cadence]

- **HEAD**   -- states the invariant cell over a short tonic prolongation (I-ii-V-I),
  establishing both the home key and the figure the whole piece spins.
- **SPIN**   -- the body's developmental heart: the invariant cell over a DIATONIC
  descending-fifths sequence with the tonic WITHHELD (no interior cadence), split into
  several spans that CARRIER-SWAP the figure hand-to-hand every few bars (form_dossier S3.2).
- **GATHER** -- the bass gathers onto a held DOMINANT pedal, the figure arpeggiating above:
  the tension arrival that gives the arch a goal (S3.5, register-descent pedal-gathering).
- **PEDAL**  -- a held TONIC pedal, the resolution, before the one terminal cadence (S4:
  846's V-pedal -> I-pedal close).
- **RUPTURE** -- the single terminal cadence (D017: one load-bearing close), owned by the
  shared cadence stamp.

RESTORED 2026-08-16 (vm_migration.md S5.6b) after deletion at `eef62753` -- a ROSTER cull
under M010, never a verdict on the music, which was ear-approved. **The phase-bank PLAN
returns intact; the RENDER seam moves onto the VM.** The budget figure engine is excised
(T10) and the VM is the one figure engine (A002), so `render_model_body` builds a
`ResolvedPlan` over its own frozen spans and drives `realizer.realize_span` per span. That
is what "T9 claims the body" was always meant to be, arriving on a Form already shaped for
it: the spun phases are `spun_dialogue`, which `vm_figure_bars` claims as `state_subject` and
`realize_spun_delegate` renders through the untouched spun stack (D2) -- the lead runs the
figure over a MOVING peer (the corpus peer rhythm), so the follow voice is not a dead drone;
the pedal phases are the `pedal` family, which the VM claims as `F.arpeggio` over the held
companion. **The pedal
phases carry arpeggios because that is `D.pedal`'s policy** -- nothing here authors a
surface.

The invariant cell is drawn per seed from the slice's own MINED cell vocabulary
(`device_schedule_cells.draw_cell`, `cell_source: mined` ->
`data/grammars/device_schedule/preludes_cells.yaml`): a signed interval SHAPE plus its
coupled RHYTHM, spun -- tiled to fill each chord -- through the HEAD and every SPIN span.
Different seeds draw different real Bach openings, so the whole piece differs, not just its
final cadence. "Gestures, not templates" (operator 2026-07-12): the cell is a drawn gesture,
never a hand-authored degree/harmony template. It replaces the deleted `choose_head`, which
was the per-composer head-gesture pool; the mined slice vocabulary is the same idea keyed to
the repertoire this Form composes. Determinism (A005): drawn ONCE in the planner
(`build_spans`, off a salted stream) and carried on the spans; the executor draws no RNG.

Single home key (v1): the travel is the arch's harmonic-function + textural journey, not key
modulation. The dominant is a GOAL inside the grid (the GATHER pedal), never a key area.

**The spun phases are deliberately NOT `elaborate`**, which is the contract `spun_dialogue`
still names them under. That flag is `device_schedule`'s and gates three things at once (the
mined relief-bar draw, the applied-dominant leading-tone exclusion, and the finding-0177
cross-span seam veto). The arch therefore composes with the seam veto off, as the
ear-approved version did; turning it on is a texture change to an ear-approved Form and wants
the operator's ear, not a flag flip. The leading-tone half is inert here either way -- this
model does not pass `applied_dominants` to the grid.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants_phase_bank_arch import (
    DOMINANT_PEDAL_BARS as _GATHER_BARS,
    HEAD_BARS as _HEAD_BARS,
    MIN_SPIN_BARS as _MIN_SPIN_BARS,
    SPIN_SWAP_BARS as _SPIN_SWAP_BARS,
    STATIONS_GATHER as _GATHER_HARMONY,
    STATIONS_HEAD as _HEAD_CELL,
    STATIONS_PEDAL as _PEDAL_HARMONY,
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
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_vm_route import _mined_recipes as mined_recipes
from planner.figure_register_trajectory import stamp_figure_register
from planner.harmonic_planner import plan_harmonic_grid
from common.figure_currency import cell_currency
from planner.peer_rhythm_source import serves_figure, stamp_peer_grammar
from planner.plan_invariants import validate_figuration_invariants
from realizer.realize_plan import ResolvedPlan, build_resolved_plan
from realizer.realize_seam import SpanCarry, empty_carry
from realizer.realize_span import realize_span
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry, next_spun_carry
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# Phase bar budgets (form_dossier S1/S4: a SHORT head and short pedals frame a long
# spinning body). The SPIN takes the remainder; the pedals are the arrival + resolution.
# The two pedals are ASYMMETRIC -- 3 bars of dominant tension resolving to a shorter 2-bar
# tonic (operator 2026-07-12: "3 and then 2 is nicer" -- equal 4+4 drones over-repeat).
# The budgets + station patterns are NORMATIVE, so they live in common.constants_phase_bank_arch
# (L002); imported at the top under this module's historical private names
# (_HEAD_BARS/_GATHER_BARS/_PEDAL_BARS/_MIN_SPIN_BARS/_HEAD_CELL/_SPIN_STATIONS).
_SPUN_FAMILY: str = "spun_dialogue"  # HEAD + the alternating SPIN spans spin the drawn gesture
# over a MOVING peer (spun_dialogue), not a held drone (spun_gesture): the follow voice carries
# the corpus peer rhythm so it is not rhythmically dead under the lead figure (operator ear
# 2026-08-19). Only the second voice differs between the two families; the lead figure, seating,
# rotation and carrier-swap are shared (realizer.spun_gesture.render_spun_span).
_PEDAL_FAMILY: str = "pedal"
_DOMINANT_DEGREE: int = 5        # the GATHER pedal degree (the dominant pedal)
_TONIC_DEGREE: int = 1           # the PEDAL degree (the tonic pedal) and head close
_VM: str = "vm"
# The cell draw's RNG stream salt (same value device_schedule uses, so the draw aligns).
CELL_RNG_SALT: int = 0xCE11


def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    """*cell* repeated to *bars* entries -- the station cycle laid over a span."""
    return tuple(cell[i % len(cell)] for i in range(bars))  # lawcheck: L028 index arithmetic, not a quantity -- both sides are positions in the cycle


def _even_split(*, total: int, parts: int) -> list[int]:
    """*total* bars divided into *parts* contiguous, near-equal segments (the LATER segments take
    the one-bar remainder, so the FIRST carrier swap falls as early as the bar count allows), the
    lengths summing back to *total* exactly."""
    base, extra = divmod(total, parts)  # lawcheck: L028 dividing a BAR count into segment bar counts
    return [base + (1 if i >= parts - extra else 0) for i in range(parts)]  # lawcheck: L028 remainder distribution over segment indices


def _spun_span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_role: str,
) -> FigurationSpec:
    """A HEAD/SPIN span in the spun_dialogue family. ``spun_cell`` is left None here --
    the phase layout is a fixed function of the length (no RNG, so the budget assert is
    testable standalone); the planner draws the mined cell in build_spans (A005) and
    fills it onto every spun span before rendering."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=_SPUN_FAMILY, lead_role=lead_role,
    )


def _pedal_span(
    *, start_bar: int, bars: int, key: str, pedal_degree: int, harmony: tuple[int, ...],
) -> FigurationSpec:
    """A pedal-arrival span: the bass HOLDS *pedal_degree* (5 = the GATHER dominant pedal, 1 = the
    PEDAL tonic close) while the upper voice arpeggiates a CHANGING *harmony* tiled over it. The bass
    stops walking -- the textural contrast that makes the arch arrive -- and the VM gives the upper
    voice `F.arpeggio` for every bar (`realize_plan.vm_figure_bars`).

    The harmony MOVES bar to bar (the pedal-point idiom: the dominant pedal arpeggiates the dominant
    triad I(6/4)->iii->V so its peaks ascend G-B-D, the tonic pedal is the plagal I->IV), so the held
    bars do not read as one static block and their arpeggio peaks do not fixate on one top note
    (operator ear 2026-08-19). Every chord keeps *pedal_degree* a chord tone, so the held bass is
    consonant and the harmony checker is clean; the bass pitch is the pedal, decoupled from the
    changing chord roots (`realize_span` seats it once from `pedal_degree`, the upper arpeggio from
    each bar's own slot)."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=_tiled(harmony, bars), figure_family=_PEDAL_FAMILY,
        lead_role="soprano", pedal_degree=pedal_degree,
    )


def _phase_spans(*, home_key: str, body_end: int) -> list[tuple[str, FigurationSpec]]:
    """The phase-bank arch over body bars [1, body_end], each span labelled with its PHASE:
    HEAD, the alternating carrier-swapped SPIN spans, GATHER (dominant pedal), PEDAL (tonic
    pedal). The terminal cadence owns [body_end + 1, total].

    **The SPIN's roots are `STATIONS_SPIN` tiled** -- `(4, 7, 3, 6, 2)`, a diatonic
    descending-fifths circle that withholds the tonic AND the dominant for its whole length,
    so the arch has somewhere to arrive and closes nothing (it hands to the dominant PEDAL,
    not to a cadence). This is the model's own declared circle device, restored at S5.6b D4
    over the `plan_grammar_progression` walk that replaced it under
    `harmonic_grammar_campaign` step 3 -- a campaign whose direction vm_migration.md S5
    supersedes, and whose substitution is precisely what removes the descending fifths this
    Form exists to state.

    That does not re-open the campaign's measurement. What it killed was an UNDECLARED shared
    cursor that took a fifth on 1.000 of every prelude's barlines; a DECLARED circle device is
    explicitly permitted (the circle-of-fifths minuet is on the ear-approved list). **The
    fifths do not leak outside SPIN**: the HEAD tiles `STATIONS_HEAD` (I-ii-V-I -- a tonic
    prolongation is a structural anchor, and prolongation is first-class in the corpus at
    0.147), and GATHER and PEDAL hold a single PEDAL degree in the bass while the upper voice
    arpeggiates the pedal-point idiom above it (`STATIONS_GATHER` I(6/4)-iii-V, peaks ascending
    G-B-D; `STATIONS_PEDAL` I-IV) -- a fixed bass, not a walking fifths cursor.

    **The spin is deliberately NOT phrased** (campaign step 3b), and the reason is the arch's
    own form rather than a limitation of the phrase plan. It was wired to `plan_phrased_body`
    and measured, and it was wrong on all three counts: the spin withholds the tonic, so every
    legal close lands on degree 5 and the dominant becomes an attractor (hard `literal_repeat`
    faults went 3 -> 21 over an 18-piece sweep); it bought NO interior arrival (2 V->I per
    piece before and after); and four dominant arrivals before the GATHER devalue the GATHER,
    which IS this piece's dominant arrival. Phrasing a tonic-withheld span can only add
    dominants to a span whose job is to postpone one."""
    spin_total: int = body_end - _HEAD_BARS - _GATHER_BARS - _PEDAL_BARS
    assert spin_total >= _MIN_SPIN_BARS, (
        f"prelude arch: {body_end} body bars leave {spin_total} for the spin (need "
        f">= {_MIN_SPIN_BARS}); ask for more total bars (a WTC prelude wants room to "
        f"travel before it gathers onto the pedals)"
    )
    # The carrier swap: the figure trades hands about every _SPIN_SWAP_BARS bars (operator ear
    # 2026-08-19), alternating soprano-led / bass-led, instead of one swap at the spin's midpoint
    # (which fell ~13 bars in). ONE circle over the whole spin, SLICED across every swap, so the
    # descending-fifths harmony runs straight through each hand-trade instead of restarting at it.
    spin: tuple[int, ...] = _tiled(_SPIN_STATIONS, spin_total)
    swaps: int = max(2, round(spin_total / _SPIN_SWAP_BARS))  # >= 2: the spin always trades hands
    seg_lens: list[int] = _even_split(total=spin_total, parts=swaps)
    spans: list[tuple[str, FigurationSpec]] = []
    bar: int = 1
    spans.append(("HEAD", _spun_span(
        start_bar=bar, bars=_HEAD_BARS, key=home_key,
        progression=_tiled(_HEAD_CELL, _HEAD_BARS), lead_role="soprano")))
    bar += _HEAD_BARS
    pos: int = 0
    for i, seg in enumerate(seg_lens):
        role: str = "soprano" if i % 2 == 0 else "bass"  # lawcheck: L028 alternation index, not a quantity
        spans.append(("SPIN", _spun_span(
            start_bar=bar, bars=seg, key=home_key,
            progression=spin[pos:pos + seg], lead_role=role)))
        bar += seg
        pos += seg
    spans.append(("GATHER", _pedal_span(
        start_bar=bar, bars=_GATHER_BARS, key=home_key,
        pedal_degree=_DOMINANT_DEGREE, harmony=_GATHER_HARMONY)))
    bar += _GATHER_BARS
    spans.append(("PEDAL", _pedal_span(
        start_bar=bar, bars=_PEDAL_BARS, key=home_key,
        pedal_degree=_TONIC_DEGREE, harmony=_PEDAL_HARMONY)))
    bar += _PEDAL_BARS
    assert bar == body_end + 1, (
        f"prelude arch: phases covered to bar {bar - 1}, expected {body_end}"
    )
    return spans


def _trace_phases(
    *, phases: list[tuple[str, FigurationSpec]], cell: GestureCell, tracer: Tracer,
) -> None:
    """State the PHASE BANK in the run's own explanation (D003: a decision the listener is
    meant to hear is one the trace must state). The phase is the grammar here, and it is
    otherwise invisible -- a span carries its family and its roots, never its phase name."""
    for phase, fg in phases:
        tracer.trace_decision(
            f"L2p Phase {phase}: bars {fg.start_bar}-{fg.start_bar + fg.bars - 1} in "
            f"{fg.from_key} roots {list(fg.progression)} "
            f"({fg.figure_family}, {fg.lead_role}-led)"
        )
    tracer.trace_decision(
        f"L2p Prelude arch: invariant cell {list(cell.intervals)} spun through HEAD + SPIN; "
        f"GATHER on degree {_DOMINANT_DEGREE} and PEDAL on degree {_TONIC_DEGREE} arpeggiate "
        f"over a held pedal"
    )


class PreludeArchModel(CompositionModel):
    name = "prelude_arch"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # No subject: the same inert, schema-valid defaults the other non-imitative Forms
        # supply. NOT musical decisions -- this Form states no subject and reads no knob on
        # its path; they exist so the shared ResolvedBrief stays fully typed (base.ModelKnobs).
        # lawcheck: L029 inert subject geometry -- no knob here is read on a Form with no subject
        return ModelKnobs(
            subject_length_bars=1,  # lawcheck: L029 inert -- this Form states no subject, nothing reads it
            inversion_distances=[7] * (voice_count - 1),  # lawcheck: L029 inert -- no subject to invert
            stretto="none", opening_degree=1,  # lawcheck: L029 inert -- no exposition to place
            archetype_bias=["scalar"],  # lawcheck: L029 inert -- the cell is drawn from the mine, not biased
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

    # --- Seam 2b: spans (the phase bank; the cell drawn once, here) ----------------------

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        final: CadenceSpec = cadences[-1]
        phases: list[tuple[str, FigurationSpec]] = _phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars,
        )
        # The piece's INVARIANT cell, drawn here in the planner (A005) from the slice's own
        # soprano-mined vocabulary and spun -- shape AND coupled rhythm -- through every
        # HEAD/SPIN chord. `prefer_contour="arpeggio"` because the WTC 846 arch is a
        # broken-chord Form by definition: it asks the draw for an arpeggio-shaped figure
        # (846's own), where the density ranking would bury that calm figure under a denser
        # cell. Its own salted stream so a different cell does not re-order the other draws.
        # Filled onto the spun spans; the pedal phases are untouched -- their figure is
        # `F.arpeggio` (the VM pedal policy), not the cell. The spin spans are moving-peer dialogue,
        # so the cell must be in a currency no operator ruling refuses in this metre
        # (`serves_figure`, 2026-09-23: never 8ths in 3/8) -- a gate, not a preference, applied after
        # the shuffle so every cell it admits is drawn exactly as before.
        cell: GestureCell = draw_cell(
            brief=brief, rng=random.Random(brief.seed + CELL_RNG_SALT),
            prefer_contour="arpeggio",
            seats=lambda c: serves_figure(
                spans=[fg for _phase, fg in phases], metre=brief.metre, currency=cell_currency(c)),
        )
        _trace_phases(phases=phases, cell=cell, tracer=tracer)
        spans: list[FigurationSpec] = [
            replace(fg, spun_cell=cell) if fg.figure_family == _SPUN_FAMILY else fg
            for _phase, fg in phases
        ]
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=spans, tracer=tracer,
        )
        # The per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure
        # sits in. The arch's own carrier swaps are where it earns its keep -- each SPIN span
        # hands the figure between soprano and bass, so the register HOME moves with it and the
        # trajectory makes those deliberate octave events instead of a per-bar argmin's accident.
        spans = stamp_figure_register(
            figurations=spans, harmonic_grid=harmonic_grid, scoring=scoring,
            metre=brief.metre, total_bars=total_bars,
        )
        # The moving PEER rhythm for the follow voice (peer_rhythm_grammar.md), drawn once here on
        # its own salt and stamped onto every spun_dialogue span (A005). This is what the shipped
        # `prelude` genre stamps too, so the arch's follow is now as alive as the device walk's --
        # the metre always has a peer profile, since the metre palette is gated on exactly that.
        spans = stamp_peer_grammar(
            spans=spans, seed=brief.seed, metre=brief.metre, total_bars=total_bars,
        )
        return PlanSpans(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
        )

    # --- Seam 3b: render (the VM, one span at a time) ------------------------------------

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        """Realize every phase through the VM. The phase CONTRAST is the variety: the spun
        phases delegate whole to the spun engine (`state_subject`), the pedal phases run
        `F.arpeggio` over the held companion -- one engine, two claims, decided by the family
        the plan stamped."""
        resolved: ResolvedPlan = self._resolved_plan(brief=brief, plan=plan)
        notes: list[Note] = []
        carry: SpanCarry = empty_carry()
        spun: SpunCarry = EMPTY_SPUN_CARRY
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            assert fg.start_bar in resolved.span_recipes, (
                f"prelude arch span at bar {fg.start_bar} (figure_family "
                f"{fg.figure_family!r}) has no VM SpanRecipe: every phase must be "
                f"VM-eligible. vm_figure_bars claims the pedal family and the spun "
                f"families; a span outside them cannot render (the terminal cadence is a "
                f"CadenceSpec, not a FigurationSpec, so it never reaches here)."
            )
            span_notes, carry = realize_span(
                spec=fg, resolved=resolved, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid, carry=carry,
                spun_carry=spun, tracer=tracer,
            )
            spun = next_spun_carry(notes=span_notes, spec=fg)
            notes.extend(span_notes)
            tracer.trace_render_span(spec=fg, notes=span_notes, plan=plan)
        return notes

    def _resolved_plan(self, *, brief: ResolvedBrief, plan: FormalPlan) -> ResolvedPlan:
        """The VM plan over this piece's frozen phases.

        Built here rather than through `device_schedule_vm_route.resolved_plan`, whose asserts
        speak for the device-schedule Form and whose `None` branch is a legacy route this Form
        never had. The recipe SOURCE is shared, so both Forms answer #0292 with one assert.

        `realizer: vm` is REQUIRED, and the requirement is not decorative (vm_migration.md
        S5.6b D2): the declaration is what arms the unmined-genre refusal at brief resolution,
        and a Form that reached `realize_span` without it would compose on whatever overlay
        resolved, unasked."""
        assert brief.realizer == _VM, (
            f"prelude_arch composes only under `realizer: vm` (brief.realizer is "
            f"{brief.realizer!r}). The budget figure engine is excised (T10), so the VM is "
            f"the only figure engine this Form can render through -- and the declaration is "
            f"what arms the #0292 refusal at brief resolution. Set `realizer: vm` in "
            f"data/genres/{brief.genre}.yaml."
        )
        return build_resolved_plan(
            figurations=tuple(plan.figurations),
            recipes=mined_recipes(
                schedule_type=brief.schedule_type, occasion=brief.occasion,
                borrowed=bool(brief.borrow_mine),
            ),
            base_subdivision=brief.base_subdivision,
        )
