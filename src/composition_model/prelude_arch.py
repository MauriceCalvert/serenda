"""The prelude-arch composition_model -- the WTC prelude's phase-bank grammar, on the VM.

The verified WTC-prelude catalogue (the WTC 846 prelude catalogue (source dossier retired in the canonical.db rebuild, #0269)) shows the
846-family prelude is NOT one figure spun over a loop: it is one opening cell
*deployed through contrasting phases* over a single tonic-anchored arch -- the phases
are the grammar (form_dossier S3/S4). This Form realises that phase-bank:

    HEAD -> SPIN (carrier-swapped) -> GATHER -> PEDAL -> [terminal cadence]

- **HEAD**   -- states the full opening cell over a short tonic prolongation (I-ii-V-I),
  establishing both the home key and the figure the whole piece spins.
- **SPIN**   -- the body's developmental heart: fragments and transformations of the opening cell over a descending-fifths
  sequence with the tonic WITHHELD (no interior cadence), split into several spans that
  CARRIER-SWAP the figure hand-to-hand every few bars (form_dossier S3.2), and TRAVELLING the
  planned key journey (harmonic_journey_spine.md S9): each span sounds the circle in its key.
- **GATHER** -- the bass gathers onto a held DOMINANT pedal, the figure arpeggiating above:
  the tension arrival that gives the arch a goal (S3.5, register-descent pedal-gathering).
- **PEDAL**  -- a held TONIC pedal, the resolution, before the one terminal cadence (S4:
  846's V-pedal -> I-pedal close).
- **RUPTURE** -- the single terminal cadence (D017: one load-bearing close), owned by the
  shared cadence stamp.

RESTORED 2026-08-16 (vm_migration.md S5.6b) after deletion at `eef62753` -- a ROSTER cull
under M010, never a verdict on the music, which was ear-approved. **The phase-bank PLAN
returns intact; the RENDER seam moves onto the VM.** The budget figure engine is excised
(T10) and the VM is the one figure engine (A002), so `render_model_body` renders its own frozen
spans through the span-render loop it shares with device_schedule (`realizer.span_render_loop`,
which drives `realizer.realize_span` per span). That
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
coupled RHYTHM, spun -- tiled to fill each chord -- through the HEAD and SPIN, with head fragments on the ascent, a reversal at the crest, and a stepwise descent into GATHER.
Different seeds draw different real Bach openings, so the whole piece differs, not just its
final cadence. "Gestures, not templates" (operator 2026-07-12): the cell is a drawn gesture,
never a hand-authored degree/harmony template. It replaces the deleted `choose_head`, which
was the per-composer head-gesture pool; the mined slice vocabulary is the same idea keyed to
the repertoire this Form composes. Determinism (A005): drawn ONCE in the planner
(`build_spans`, off a salted stream) and carried on the spans; the executor draws no RNG.

The KEY JOURNEY (harmonic_journey_spine.md S9, the 2026-08-14 ruling the prelude took first): the
prelude's planned journey over the slice's mined alphabet, its interior laid on the SPIN's turns
(`phase_bank_journey`); HEAD and both pedals stay home. Each key arrival opens on its own tonic
after its own planned applied dominant (`secondaries`), and each diatonic chord draws its triad or diatonic seventh from the mined
quality table (`quality`), as the prelude's grid does. The dominant stays a GOAL inside the grid (the
GATHER pedal), never a key area.

**The spun phases are deliberately NOT `elaborate`**: that flag is `device_schedule`'s runner
elaboration (the mined relief-bar draw, the strong-beat snap, the weave). The Arch plans
its own relief at feasible SPIN phrase ends, using the same rhythmic augmentation without
changing interior harmony or cadence strength. SPIN approaches to key arrivals and GATHER
sequence the cell using the existing ascending and descending treatments. The companion semantics it
used to gate as well -- the applied-dominant leading-tone exclusion, the quality want and the
finding-0177 cross-span seam veto -- read no Form flag since prelude_voices.md S10 S1.1b, so the arch
composes with prelude's seam veto and quality want (one path keeps one rule: prelude's; heard blind
by Bob against the seam-veto-off version, the ear delegated 2026-09-21). The leading-tone half is
inert here -- this model does not pass `applied_dominants` to the grid.

**The walk voice is seated by the register plan** (prelude_voices.md S10 S1.1a), as the device
walk's is: the genre declares `register_slice:`, so the frame is drawn before these spans, the DP
seats every spun bar's walk voice and is gated like prelude's, and the lanes it stamps aim the
seat and the moving peer per chord window. The legacy at-or-below-76 walk seat is gone; the
FIGURE keeps the trajectory stamped here.
"""
from __future__ import annotations
from common.domain_register import RegisterFrame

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
from composition_model.device_schedule_vm_route import resolved_plan
from composition_model.phase_bank_journey import arch_key_journey, arrival_dominants, key_at, spin_progressions
from common.constants_texture import DEVICE_TABLE_PHASE_BANK, OWNER_CAUSE_PHASE, TENURE_LAW_EVEN_SPLIT
from common.constants import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL
from planner.texture_plan import plan_texture, turn_line
from planner.texture_preset_load import texture_seat_targets
from planner.texture_preset_load import assert_tenure_law, load_texture_preset
from planner.echo_stamp import stamp_echo
from planner.arch_phrase_treatment import arch_head_admits, arch_development_material, arch_phrase_treatment, arch_spun_material
from planner.spun_runner_plan import plan_spun_runners
from theory.metre import bar_length
from common.domain_formation import Formation
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn, of_bars
from planner.device_schedule_owner import even_split
from planner.owner_clock import OwnerParts, owner_parts
from planner.figure_register_trajectory import stamp_figure_register
from planner.harmonic_planner import plan_harmonic_grid
from planner.quality_source import quality_context
from planner.peer_rhythm_source import stamp_peer_grammar
from planner.plan_invariants import validate_figuration_invariants
from realizer.span_render_loop import render_spans
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# Phase bar budgets (form_dossier S1/S4: a SHORT head and short pedals frame a long
# spinning body). The SPIN takes the remainder; the pedals are the arrival + resolution.
# The two pedals are ASYMMETRIC -- 3 bars of dominant tension resolving to a shorter 2-bar
# tonic (operator 2026-07-12: "3 and then 2 is nicer" -- equal 4+4 drones over-repeat).
# The budgets + station patterns are NORMATIVE, so they live in common.constants_phase_bank_arch
# (L002); imported at the top under this module's historical private names
# (_HEAD_BARS/_GATHER_BARS/_PEDAL_BARS/_MIN_SPIN_BARS/_HEAD_CELL/_SPIN_STATIONS).
_SPUN_FAMILY: str = FIGURE_FAMILY_DIALOGUE  # HEAD + the alternating SPIN spans spin the drawn gesture
# over a MOVING peer (spun_dialogue), not a held drone (spun_gesture): the follow voice carries
# the corpus peer rhythm so it is not rhythmically dead under the lead figure (operator ear
# 2026-08-19). Only the second voice differs between the two families; the lead figure, seating,
# rotation and carrier-swap are shared (realizer.spun_gesture.render_spun_span).
_DOMINANT_DEGREE: int = 5        # the GATHER pedal degree (the dominant pedal)
_TONIC_DEGREE: int = 1           # the PEDAL degree (the tonic pedal) and head close
# The cell draw's RNG stream salt (same value device_schedule uses, so the draw aligns).
CELL_RNG_SALT: int = 0xCE11


def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    """*cell* repeated to *bars* entries -- the station cycle laid over a span."""
    return tuple(cell[i % len(cell)] for i in range(bars))  # lawcheck: L028 index arithmetic, not a quantity -- both sides are positions in the cycle


def _spun_span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_part: int,
) -> FigurationSpec:
    """A HEAD/SPIN span in the spun_dialogue family. ``spun_cell`` is left None here --
    the phase layout is a fixed function of the length (no RNG, so the budget assert is
    testable standalone); the planner draws the mined cell in build_spans (A005) and
    fills it onto every spun span before rendering."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key,
        progression=progression, figure_family=_SPUN_FAMILY, lead_part=lead_part,
    )


def _pedal_span(
    *, start_bar: int, bars: int, key: str, pedal_degree: int, harmony: tuple[int, ...], lead_part: int,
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
        start_bar=start_bar, bars=bars, from_key=key,
        progression=_tiled(harmony, bars), figure_family=FIGURE_FAMILY_PEDAL,
        lead_part=lead_part, pedal_degree=pedal_degree,
    )


def _phase_turns(*, body_end: int, parts: OwnerParts) -> tuple[OwnerTurn, ...]:
    """WHICH PART carries the figure through the phase bank, planned before any span exists
    (prelude_voices.md S4.4, the `even_split` law; nvoice_parts.md S4.1): the HEAD, then the SPIN's turns,
    then GATHER and PEDAL, one turn per phase span and every cause `phase`. The HEAD takes the rotation's
    first part (so it merges with the first SPIN turn) and both pedals the preset's `pedal` part; the SPIN
    trades hands about every _SPIN_SWAP_BARS bars (operator ear 2026-08-19), cycling the rotation, instead
    of one swap at the spin's midpoint (which fell ~13 bars in)."""
    spin_total: int = body_end - _HEAD_BARS - _GATHER_BARS - _PEDAL_BARS
    assert spin_total >= _MIN_SPIN_BARS, (
        f"prelude arch: {body_end} body bars leave {spin_total} for the spin (need "
        f">= {_MIN_SPIN_BARS}); ask for more total bars (a WTC prelude wants room to "
        f"travel before it gathers onto the pedals)"
    )
    gather: int = 1 + _HEAD_BARS + spin_total
    return (
        (OwnerTurn(start=1, bars=_HEAD_BARS, owner=parts.rotation[0], cause=OWNER_CAUSE_PHASE),)
        + even_split(start_bar=1 + _HEAD_BARS, total=spin_total, turn_bars=_SPIN_SWAP_BARS, rotation=parts.rotation)
        + (OwnerTurn(start=gather, bars=_GATHER_BARS, owner=parts.pedal, cause=OWNER_CAUSE_PHASE),
           OwnerTurn(start=gather + _GATHER_BARS, bars=_PEDAL_BARS, owner=parts.pedal,
                     cause=OWNER_CAUSE_PHASE)))


def _phase_spans(
    *, home_key: str, body_end: int, turns: tuple[OwnerTurn, ...], key_journey: list[tuple[int, str]],
) -> list[tuple[str, FigurationSpec]]:
    """The phase-bank arch over body bars [1, body_end], each span labelled with its PHASE and led
    by its planned owner turn (`_phase_turns`): HEAD, the alternating carrier-swapped SPIN spans,
    GATHER (dominant pedal), PEDAL (tonic pedal). The terminal cadence owns [body_end + 1, total].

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

    **Each SPIN span sounds in its key** (*key_journey*, `phase_bank_journey.arch_key_journey`): the
    one circle's degrees are read in the key its turn travels to, so the circle is transposed, never
    replaced. HEAD, GATHER and PEDAL sound in *home_key*, which the journey holds there.

    **The spin is deliberately NOT phrased** (campaign step 3b), and the reason is the arch's
    own form rather than a limitation of the phrase plan. It was wired to `plan_phrased_body`
    and measured, and it was wrong on all three counts: the spin withholds the tonic, so every
    legal close lands on degree 5 and the dominant becomes an attractor (hard `literal_repeat`
    faults went 3 -> 21 over an 18-piece sweep); it bought NO interior arrival (2 V->I per
    piece before and after); and four dominant arrivals before the GATHER devalue the GATHER,
    which IS this piece's dominant arrival. Phrasing a tonic-withheld span can only add
    dominants to a span whose job is to postpone one."""
    head, *spin_turns, gather, pedal = turns
    # ONE circle per KEY AREA, SLICED across its owner turns, so the descending-fifths harmony runs
    # straight through each hand-trade instead of restarting at it; an area the journey arrives at
    # opens on its own tonic (`spin_progressions`).
    roots: list[tuple[int, ...]] = spin_progressions(
        turns=tuple(spin_turns), journey=key_journey, home=home_key, circle=_SPIN_STATIONS)
    spans: list[tuple[str, FigurationSpec]] = [("HEAD", _spun_span(
        start_bar=head.start, bars=head.bars, key=home_key,
        progression=_tiled(_HEAD_CELL, head.bars), lead_part=head.owner))]
    for turn, progression in zip(spin_turns, roots):
        spans.append(("SPIN", _spun_span(
            start_bar=turn.start, bars=turn.bars, key=key_at(key_journey, turn.start),
            progression=progression, lead_part=turn.owner)))
    spans.append(("GATHER", _pedal_span(
        start_bar=gather.start, bars=gather.bars, key=home_key,
        pedal_degree=_DOMINANT_DEGREE, harmony=_GATHER_HARMONY,
        lead_part=gather.owner)))
    spans.append(("PEDAL", _pedal_span(
        start_bar=pedal.start, bars=pedal.bars, key=home_key,
        pedal_degree=_TONIC_DEGREE, harmony=_PEDAL_HARMONY,
        lead_part=pedal.owner)))
    assert all(key_at(key_journey, t.start) == home_key for t in (head, gather, pedal)), (
        f"prelude arch: the journey {key_journey} leaves home at the HEAD or a pedal; it travels the SPIN only")
    bar: int = pedal.start + pedal.bars
    assert bar == body_end + 1, (
        f"prelude arch: phases covered to bar {bar - 1}, expected {body_end}"
    )
    return spans


def _trace_phases(
    *, phases: list[tuple[str, FigurationSpec]], cell: GestureCell, formation: Formation, tracer: Tracer,
) -> None:
    """State the PHASE BANK in the run's own explanation (D003: a decision the listener is
    meant to hear is one the trace must state). The phase is the grammar here, and it is
    otherwise invisible -- a span carries its family and its roots, never its phase name. Each
    phase's lead part is named by *formation*'s word for it."""
    for phase, fg in phases:
        tracer.trace_decision(
            f"L2p Phase {phase}: bars {fg.start_bar}-{fg.start_bar + fg.bars - 1} in "
            f"{fg.from_key} roots {list(fg.progression)} "
            f"({fg.figure_family}, {formation.label_of(fg.lead_part)}-led)"
        )
    tracer.trace_decision(
        f"L2p Prelude arch: source cell {list(cell.intervals)} for HEAD + SPIN; "
        f"GATHER on degree {_DOMINANT_DEGREE} and PEDAL on degree {_TONIC_DEGREE} arpeggiate "
        f"over a held pedal"
    )


def _phase_owners(*, turns: tuple[OwnerTurn, ...]) -> OwnerSchedule:
    """The phase bank's owner schedule: the planned turns, compressed to maximal turns (the HEAD and
    the first SPIN turn are both the rotation's first part, `phase` bars, so they are one turn of the
    schedule)."""
    return of_bars(first_bar=turns[0].start, owners=[t.owner for t in turns for _bar in range(t.bars)],
                   causes=[t.cause for t in turns for _bar in range(t.bars)])


def _trace_turns(*, spans: list[FigurationSpec], owners: OwnerSchedule, tracer: Tracer) -> None:
    """One line per owner turn, stating every covered span's principal (D003, `texture_plan.turn_line`)."""
    for turn in owners.turns:
        tracer.trace_decision("L2p Texture " + turn_line(turn=turn, spans=spans))


class PreludeArchModel(CompositionModel):
    name = "prelude_arch"
    tenure_laws = frozenset({TENURE_LAW_EVEN_SPLIT})
    device_table = DEVICE_TABLE_PHASE_BANK

    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
        # No subject: the same inert, schema-valid defaults the other non-imitative Forms
        # supply. NOT musical decisions -- this Form states no subject and reads no knob on
        # its path; they exist so the shared ResolvedBrief stays fully typed (base.ModelKnobs).
        # lawcheck: L029 inert subject geometry -- no knob here is read on a Form with no subject
        return ModelKnobs(
            subject_length_bars=1,  # lawcheck: L029 inert -- this Form states no subject, nothing reads it
            inversion_distances=[7] * (thematic_voices - 1),  # lawcheck: L029 inert -- no subject to invert
            stretto="none", opening_degree=1,  # lawcheck: L029 inert -- no exposition to place
            archetype_bias=["scalar"],  # lawcheck: L029 inert -- the cell is drawn from the mine, not biased
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # The brief's key path is the tonic alone: the arch's travel is the PLANNED journey its own
        # spine draws (`plan_spine`, harmonic_journey_spine.md S9), not a label path.
        return [tonic]

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path,
        inversion_interval: int, cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """The default spine's cadence plan, and the arch's own KEY JOURNEY over the body
        (`phase_bank_journey.arch_key_journey`). The arch's phases own every body bar, so its cadence
        plan is the one terminal close, planned at home before the journey is known."""
        _home, cadences = super().plan_spine(
            brief=brief, pair=pair, body_bars=body_bars, jitter_rng=jitter_rng, arc=arc, scoring=scoring,
            metre=metre, templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, tracer=tracer)
        assert len(cadences) == 1, (
            f"prelude arch: the spine planned {len(cadences)} cadences; its phases own every body bar, so it "
            f"takes the one terminal close")
        return arch_key_journey(brief=brief, body_end=body_bars), cadences

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def final_frame_authentic(self) -> bool:
        """False: a prelude may close over a tonic pedal, and the 2026-09-29 ruling scoped the
        authentic-frame gate to the invention and the duetto (`cadence.finals_clausula`)."""
        return False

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
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        final: CadenceSpec = cadences[-1]
        assert_tenure_law(texture=brief.texture, laws=self.tenure_laws, form=self.name)
        turns: tuple[OwnerTurn, ...] = _phase_turns(
            body_end=total_bars - final.bars, parts=owner_parts(texture=brief.texture, scoring=scoring))
        assert key_journey == arch_key_journey(brief=brief, body_end=total_bars - final.bars), (
            f"prelude arch: build_spans was handed the key journey {key_journey}, not the arch's own over "
            f"{total_bars - final.bars} body bars; plan_spine and build_spans must agree (A005)")
        laid: list[tuple[str, FigurationSpec]] = _phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars, turns=turns, key_journey=key_journey,
        )
        # Each key ARRIVAL's applied dominant, planned on the bar before it (`arrival_dominants`): the
        # roots change here, before the trace states them, and the grid raises their thirds.
        phases, secondaries = arrival_dominants(laid)
        # The harmony on the arch's journey (harmonic_journey_spine.md S9): each key arrival's planned
        # applied dominant (`secondaries`, no cadence), each diatonic chord its drawn quality (the
        # triad or its diatonic seventh), as the prelude's grid draws them.
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=[span for _, span in phases], tracer=tracer,
            secondaries=secondaries, quality=quality_context(seed=brief.seed),
        )
        # The piece's source cell, drawn here in the planner (A005) from the slice's own
        # soprano-mined vocabulary and spun -- shape AND coupled rhythm -- through every
        # HEAD/SPIN chord. `prefer_contour="arpeggio"` because the WTC 846 arch is a
        # broken-chord Form by definition: it asks the draw for an arpeggio-shaped figure
        # (846's own), where the density ranking would bury that calm figure under a denser
        # cell. Its own salted stream so a different cell does not re-order the other draws.
        # Filled onto the spun spans; the pedal phases are untouched -- their figure is
        # `F.arpeggio` (the VM pedal policy), not the cell. The spin spans are moving-peer dialogue,
        # so the cell needs a measured peer profile in a currency no operator ruling refuses
        # (`serves_figure`, 2026-09-23: never 8ths in 3/8) -- a gate, not a preference, applied after
        # the shuffle so every cell it admits is drawn exactly as before.
        cell: GestureCell = draw_cell(
            brief=brief, rng=random.Random(brief.seed + CELL_RNG_SALT),
            prefer_contour="arpeggio",
            seats=lambda cell: arch_head_admits(cell=cell, phases=phases, climax=arc.climax_bar,
                                                grid=harmonic_grid, scoring=scoring, metre=brief.metre),
        )
        _trace_phases(phases=phases, cell=cell, formation=scoring.formation, tracer=tracer)
        spans = arch_spun_material(phases=phases, cell=cell, climax_bar=arc.climax_bar, tracer=tracer)
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        # The per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure
        # sits in. The arch's own carrier swaps are where it earns its keep -- each SPIN span
        # hands the figure between soprano and bass, so the register HOME moves with it and the
        # trajectory makes those deliberate octave events instead of a per-bar argmin's accident.
        seats = texture_seat_targets(texture=brief.texture, scoring=scoring, frame=register_frame)
        spans, bar_seats = stamp_figure_register(
            figurations=arch_development_material(
                spans=spans, phases=phases, climax_bar=arc.climax_bar, grid=harmonic_grid,
                metre=brief.metre, tracer=tracer), harmonic_grid=harmonic_grid, scoring=scoring,
            metre=brief.metre, total_bars=total_bars, seat_targets=seats,
        )
        # The moving PEER rhythm for the follow voice (peer_rhythm_grammar.md), drawn once here on
        # its own salt and stamped onto every spun_dialogue span (A005). This is what the shipped
        # `prelude` genre stamps too, so the arch's follow is now as alive as the device walk's --
        # the metre always has a peer profile, since the metre palette is gated on exactly that.
        # Then the planned TEXTURE of every span (planner.texture_plan, S1.0 C5), read off the final
        # spans and the phase bank's owner schedule, stated once per owner turn in the trace (D003).
        owners: OwnerSchedule = _phase_owners(turns=turns)
        spans = plan_texture(figurations=stamp_peer_grammar(
            spans=spans, seed=brief.seed, metre=brief.metre, total_bars=total_bars, floor_level=True,
        ), owners=owners, scoring=scoring, base_subdivision=brief.base_subdivision, seat_targets=seats)
        # The PHRASE BREATHS (stage BR) over the arch's own phrase ends -- the head's end, the circle's seams, the
        # spin's end (his answer 6, 2026-10-07 (survey_2026-10-07_constraints S5): the arch breathes;
        # planner.phrase_breath_ends) -- walked in time at the brief's tempo before
        # fill 1, which builds them at source; traced as the flat `L2br` lines (the arch has no plan tree).
        spans, breath_plan = arch_phrase_treatment(
            spans=spans, phases=phases, grid=harmonic_grid, brief=brief, tracer=tracer)
        # FILL 1 of the line plan, the runner, on the final spans over the register's per-bar decision, then the ECHO
        # marks off its statements, so the turn lines below print them (figure_memory.md S3.5, S5).
        spans = plan_spun_runners(figurations=spans, harmonic_grid=harmonic_grid, scoring=scoring, brief=brief,
                                  seats=bar_seats, breaths=breath_plan.breaths, register_frame=register_frame)
        owners = stamp_echo(owners=owners, figurations=spans, bar_length=bar_length(metre=brief.metre),
                            palette=load_texture_preset(name=brief.texture).handoffs.palette)
        _trace_turns(spans=spans, owners=owners, tracer=tracer)
        return PlanSpans(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
            owner_schedule=owners, breath_plan=breath_plan,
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
        notes, _counts = render_spans(
            plan=plan, resolved=resolved_plan(brief=brief, plan=plan), scoring=scoring,
            bar_length=bar_length, metre=brief.metre, tracer=tracer,
        )
        return notes
