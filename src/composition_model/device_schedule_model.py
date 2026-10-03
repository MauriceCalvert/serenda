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
  trade            : CARRIER-SWAP -- the figure hands between the voices (alternating lead_part) on the
                     swap dialogue; one plain run where the contract swaps no carrier (device_schedule_contract)
  pedal            : a real HELD pedal degree (bass sustains while the upper arpeggiates)
  solo             : a SINGLE unaccompanied voice (which one is drawn per piece, #0359)
  modulate         : a real KEY CHANGE (the schedule-driven key journey steps here)
  close            : the final cadence (shared cadence planner)

ONE executor (this model); the TYPE is the loaded schedule grammar. This module owns the SEAMS --
what each stage of the pipeline asks the model for -- and delegates the parts that are not the
model's own decision: the walk/tiling/journey geometry every seam re-derives
(device_schedule_geometry), the harmonic-necessity texture choice (device_schedule_texture), the
seat draw (device_schedule_seat), the span stamps (device_schedule_stamps), the realizer route
(device_schedule_vm_route), the span-render loop it shares with prelude_arch
(realizer.span_render_loop) and the run's own explanation (device_schedule_tree). See
docs/Tier3_Design/device_schedule_executor.md.
"""
from __future__ import annotations
from common.domain_register import RegisterFrame

import dataclasses
import random
from fractions import Fraction
from pathlib import Path

import tracer as _tracer                          # module: the live TRACE_ENABLED flag (PEP 562)
from common.constants import CADENCE_TELL_TRILL, MIN_BODY_BARS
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
    body_devices,
    recipes,
    span_bars_of,
    tiled_blocks,
)
from composition_model.device_schedule_spine import (
    has_journey_spine, schedule_key_journey, spine_required_boundaries,
)
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_gather import apply_gather
from composition_model.device_schedule_sounding_guard import assert_body_sounds_as_planned
from composition_model.device_schedule_sounding_roots import plan_body_roots
from composition_model.device_schedule_seat import seat_spun_cell
from composition_model.device_schedule_solo import solo_lead_part
from composition_model.device_schedule_texture import auto_texture_sequences
from composition_model.device_schedule_tree import emit_plan_tree
from device_schedule.device_schedule_device_isa import realise_device
from planner.spun_owner_plan import plan_spun_owners
from planner.owner_clock import owner_parts
from planner.texture_corun import planned_walk_bars
from planner.texture_preset_load import assert_tenure_law, load_texture_preset
from common.constants_texture import (
    DEVICE_TABLE_BASE_RECIPES, OWNER_CAUSE_SOLO, TENURE_LAW_PERIOD_PAIR, TENURE_LAW_ROTATION,
)
from common.constants import FIGURE_FAMILY_DIALOGUE
from planner.cadence_planner import plan_cadences
from planner.break_plan import NO_BREAK_PLAN
from composition_model.device_schedule_climax import transform_block_cell
from planner.develop_schedule import plan_develop_runs
from planner.harmonic_planner import plan_harmonic_grid
from planner.half_bar_clock import half_bar_clock
from planner.phrase_plan import Phrase
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from planner.quality_source import quality_context
from composition_model.device_schedule_stamps import stamp_spans
from planner.texture_yield import mark_handoffs
from theory.metre import bar_length as metre_bar_length
from composition_model.device_schedule_vm_route import resolved_plan
from realizer.span_render_loop import render_spans
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_CELL_RNG_SALT: int = 0xCE11        # the mined-cell stream (separate so the walk and cell don't collide)
_DEVELOP_RNG_SALT: int = 0xDE7E     # the ground's develop-schedule stream (separate from cell/walk/relief)
# The moving-peer spin family (device_isa._SPUN), and the recipe default when a device names
# none. A block of this family carries the piece's drawn rising peer-density trajectory, so
# its far point is already intensified and the climax diminution is declined there.
_MOVING_PEER_FAMILY: str = FIGURE_FAMILY_DIALOGUE
# The device whose block rests a voice (its non-runner seated T, not rendered since S1.4 B1) -- read by the
# census tools (tools/plan_census_solo); the plan itself reads the owner turns' `solo` cause, so a solo block,
# already a density collapse, declines the liquidation augment (#0344) by that cause (S1.0 C21).
_SOLO_DEVICE: str = "D.solo"

# The piece ends on the final V->I PERFECT AUTHENTIC CADENCE (operator ear 2026-07-15: the earlier
# plagal IV->I "amen" tag after the PAC did not work and was removed). The shared cadence is the
# ending gesture; the cadential-trill tell is dropped (_drop_trill) so the arrival is clean rather
# than a long trill.
#
# There is deliberately NO authored opening bar: the 2026-07-15 head_descent intro was excised
# by operator ruling 2026-08-04. Its premise (the old tiled-fifths body "dove in" too abruptly)
# died with that body, and a fixed opening bar held every seed's opening IDENTICAL -- the
# identity-bearing invariant behind "every prelude sounds the same". The piece opens on the
# walk's first device.

class DeviceScheduleModel(CompositionModel):
    name = "device_schedule"
    tenure_laws = frozenset({TENURE_LAW_PERIOD_PAIR, TENURE_LAW_ROTATION})
    device_table = DEVICE_TABLE_BASE_RECIPES

    # --- Seam 1: resolve (inert -- no subject geometry) ----------------------------------

    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
        # No subject: inert, schema-valid defaults so the shared ResolvedBrief stays fully typed
        # (base.ModelKnobs). NOT musical decisions -- no knob is read on this Form's path: the cell
        # is a mined figure that fits one bar (device_schedule_cells), and generate_pair states no
        # subject. The genre YAML therefore declares none of them.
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

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """Sigma span_bars over the R-walked chain's BODY devices -- the slice's MINED span_bars
        where mined, else the authored base recipe (S4.2 case (a): a move, the derivation was
        already here). The walk's terminal ``D.close`` is the close engine's: its bars are
        APPENDED past the body (close_append, unified_close.md Stage 3), so its span is not body.

        A requested length (--bars, narrowed to the BODY's share and stamped onto
        brief.schedule_bars, S4.4) is HONORED exactly: the length-targeted walk fills it with
        body devices and the tiling distributes them across exactly that many bars, so the seed
        varies the CONTENT and the request fixes the LENGTH. With no request the length is
        emergent from the walk. The floor (MIN_BODY_BARS, the shared body floor) guards R->0 on
        both routes."""
        if brief.schedule_bars is not None:
            return max(MIN_BODY_BARS, brief.schedule_bars)
        bars_of = span_bars_of(brief=brief)
        return max(MIN_BODY_BARS, sum(bars_of(dev) for dev in body_devices(brief=brief)))

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        """A device-schedule piece runs unbroken to ONE authentic close, so its final is ALWAYS drawn
        from Bach's real finals -- never a stamped bare octave, the silent fallback the operator ruled
        out (2026-08-24). The retrieval itself has no fallback (L030); the brief resolver offers only
        metres whose final can be drawn (`cadence.final_coverage`), so none is ever reached."""
        return Fraction(1, base_subdivision)

    def final_frame_authentic(self) -> bool:
        """False: a prelude may close over a tonic pedal, and the 2026-09-29 ruling scoped the
        authentic-frame gate to the invention and the duetto (`cadence.finals_clausula`)."""
        return False

    # --- Seam 2a: spine (schedule-driven key journey) ------------------------------------

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path,
        inversion_interval: int, cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        # continuous_flow -> only the FINAL cadence, in the home key regardless of the interior
        # journey, so a home-anchored provisional journey suffices to place it. The V->I arrival is
        # the piece's ending gesture: planned at the body's last bar and APPENDED past it by the
        # close engine (close_append), so it lands on the piece's last bar; the cadential trill is
        # dropped so the arrival is clean rather than a long trill. The final is built from
        # `final_cadence_request`, the request `--bars` was narrowed by (#0346).
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=[(1, brief.home_key)], arc=arc, body_bars=body_bars, metre=metre,
            scoring=scoring, templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, final=self.final_cadence_request(brief=brief, scoring=scoring),
            continuous=brief.continuous_flow, tracer=tracer,
        )
        cadences = [_drop_trill(c) for c in cadences]
        # The journey and tiling scale to the PIECE total (body + appended close), exactly as
        # build_spans does, so the two tilings stay in lock-step (A005, L017) -- device_schedule_spine.
        return schedule_key_journey(brief=brief, body_bars=body_bars, cadences=cadences), cadences

    # --- Seam 2b: spans (walk -> per-device figuration spans, expanded by the device ISA) ---

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        # Spine: force the same phase-boundary block seams plan_spine used (lock-step tilings);
        # empty off the spine -> byte-identical.
        blocks = tiled_blocks(
            brief=brief, total_bars=total_bars, cadence_bars=cadence_bars,
            required_boundaries=(
                spine_required_boundaries(brief=brief, home=brief.home_key, total_bars=total_bars)
                if has_journey_spine(brief=brief) else frozenset()),
        )
        # A plain structure-builder: the grid, roles and compasses are cell-independent, and the body
        # cell + its per-piece CURRENCY are drawn later in seat_spun_cell (finding 0330), where
        # seatability is known so the currency is drawn from the feasible set. Every span's cell is
        # re-derived onto that seated head, so the probe's own currency does not reach the surface.
        probe: GestureCell = draw_cell(
            brief=brief, rng=random.Random(brief.seed + _CELL_RNG_SALT),
        )
        # The body's ROOTS, planned once for the whole walk and sliced per device
        # (harmonic_grammar_campaign.md step 3). This replaced a shared descending-fifths cursor
        # that every device advanced for itself, which is why this path took a fifth on 1.000 of
        # its barlines and ran a mean circle chain of 10.71 bars against Bach's 1.39 (re-measured
        # on the beat-aligned column at 1.22, section 5.22 -- same verdict). The skeleton
        # comes first and the devices spend it -- the inverse of the cycle being the generator.
        # Planned here in the planner off the seeded content stream (A005).
        #
        # The walk is PHRASED (campaign step 3b): cut into phrases that each close in a named key,
        # the closes root degrees only, nothing stamped on the surface (D017), the walk running
        # straight through every phrase seam. It plans the roots AS THEY SOUND (#0527,
        # device_schedule_sounding_roots): the tiling is settled first -- under the drawn BREAK PLAN
        # (device_schedule_break, prelude_break_plan.md: the swell's climax panel, which never
        # diminishes, A3 REVISED; the migration; the seam) and the terminal liquidation, reading no
        # root -- then every bar a later pass fixes (the final prep's V/V and V, each voiced seam's
        # pivot, the gather's arc) is stated to the walk through the predicate that pass fires on,
        # and the walk plans every other bar against them, in pitch classes across key seams.
        body = plan_body_roots(
            blocks=blocks, probe=probe, key_journey=key_journey, cadences=cadences, brief=brief,
            total_bars=total_bars, content_rng=content_rng, tracer=tracer)
        blocks, body_roots, climax, liquidation = body.blocks, body.roots, body.climax, body.liquidation
        _trace_phrases(phrases=body.phrases, tracer=tracer)
        figurations: list[FigurationSpec] = []
        spent: int = 0
        # WHICH PART carries the figure in every body bar, planned before any span exists over plan_break's
        # OUTPUT blocks, by the preset's tenure law (planner.spun_owner_plan): `period_pair` (keyboard N=2) -- the
        # carrier swap over the preset's rotation, its halving at the piece's press bar, the break plan's migration
        # and the per-piece D.solo part (#0359), each named by the preset's selectors (nvoice_parts.md S4.1) -- or
        # `rotation` (a new formation, KB3.2) -- the longest-waiting part at the Form's own events. The devices read
        # their slice of parts; none computes one.
        owners = plan_spun_owners(
            law=assert_tenure_law(texture=brief.texture, laws=self.tenure_laws, form=self.name),
            blocks=blocks, devices=recipes().devices, contract=brief.contract, total_bars=total_bars,
            migration=body.break_plan.migration, seed=brief.seed, corun=body.break_plan.corun,
            formation=scoring.formation, principal_of=scoring.formation.principal_of,
            parts=owner_parts(texture=brief.texture, scoring=scoring),
            solo_part=solo_lead_part(brief=brief, formation=scoring.formation), tracer=tracer)
        for i, (start, bars, dev) in enumerate(blocks):
            key = key_at_bar(key_journey=key_journey, bar=start)
            recipe = recipes().device(dev)
            # A FAR-POINT climax panel (no break grammar) diminishes the cell, the liquidation augments
            # it (the closing ritard); every other block keeps the probe -- device_schedule_climax. A
            # drawn swell's panel never diminishes (prelude_break_plan.md A3 REVISED).
            # The diminution is DECLINED where this block's own texture hands the lift to the PEER
            # (a moving-peer family carries the piece's drawn rising density trajectory): the corpus
            # states the far-point break devices as alternatives, so a piece takes one, not both.
            # The AUGMENT is declined the same way when the liquidation block is a D.solo: that
            # block rests a voice (its non-runner T, never rendered), which already IS the closing
            # density collapse, so augmenting as well thins the same two bars twice (#0344).
            block_cell: GestureCell = transform_block_cell(
                index=i, climax=climax, liquidation=liquidation, probe=probe,
                peer_carries_lift=(recipe.figure_family or _MOVING_PEER_FAMILY)
                == _MOVING_PEER_FAMILY, far_point=body.break_plan is NO_BREAK_PLAN,
                block_rests_a_voice=owners.turn_at(bar=start).cause == OWNER_CAUSE_SOLO)
            # A carrier-swap GROUND draws a per-bar develop schedule so its figure VARIES across the
            # span (arpeggiates / climbs / descends) instead of pinning to one mode -- the 32-bar
            # ground was `state` for its whole length and read as "wriggles in place rather than
            # sings" (Bob 2026-08-13). On its OWN salted stream, so it varies per seed without
            # perturbing the cell, phrase or relief draws (A005). Directional devices keep the
            # develop that is their identity; only the swap ground varies.
            develop_plan: "tuple[str, ...] | None" = (
                plan_develop_runs(bars=bars,
                                  rng=random.Random(brief.seed + _DEVELOP_RNG_SALT + start))
                if recipe.swap_period_bars is not None else None
            )
            figurations.extend(realise_device(
                recipe=recipe, start_bar=start, bars=bars, key=key,
                cell=block_cell, progression=body_roots[spent:spent + bars],
                owners=owners.owners(start=start, bars=bars), foundation=scoring.formation.foundation(),
                develop_plan=develop_plan,
                # The piece's two-voice CONTRACT (prelude_break_plan.md B1, a genre preset):
                # the swap dialogue leaves every device byte-identical.
                contract=brief.contract,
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
            # pivot_seams: voice each interior key change as an ELIDED pivot -- the last outgoing
            # bar becomes V/incoming, carried by the running figure with no cadence and no rhythm
            # change (operator 2026-08-14: a subtle harmonic pivot, not a stated interior cadence;
            # Bach never wrote one). Clash-free secondary_target route, NOT the shelved re-keying.
            pivot_seams=True,
            # THE QUALITY ROUTE (planner_authority.md S10.3c). `chord_quality.yaml` mined 95
            # movements and was promoted, and until this route NO GENRE COULD REACH IT: its only
            # callers had been in `composition_model/figuration.py` (deleted at ea2e17f3), which no
            # genre declared. The imitative model reaches it too, behind the genre's
            # `draw_chord_quality:` opt-in (#0384); every other grid builder plans plain triads.
            # A drawn quality on a DIATONIC root is already non-diatonic content -- a minor tonic
            # gives a flat third, a dom7 a flat seventh -- so this is the cheapest chromaticism
            # available and it needs no new root representation. It is routed only now because
            # the flat side was MISFILED as its sharp enharmonic until the lowered channel and
            # the stack-reading producer existed (S10.3).
            quality=quality_context(seed=brief.seed),
            # THE HALF-BAR CLOCK (prelude_break_plan.md S5.3 B3): on a `half_bar` piece each plain
            # figuration bar splits at its half onto a drawn second chord, after every functional
            # pass; a bar falling a fifth into the next holds. None on a bar-clock piece.
            clock=half_bar_clock(harmonic_rhythm=brief.harmonic_rhythm, seed=brief.seed),
            # The gather writes its own arc over these bars (apply_gather, below): no prep stamps them
            # and no pivot arrives on them, so no pass reads a chord that is never heard (#0527).
            authored=body.authored,
            # A realised co-run's C bars, where the figure walks (A3b): the clock holds each on one chord, as
            # Bach's breath slows the harmony with it (planner.texture_corun.planned_walk_bars).
            walked=planned_walk_bars(break_plan=body.break_plan, schedule_type=brief.schedule_type),
        )
        # Auto-texture: a parallel-sixth sequence span that carries a V/V upgrades to a held support
        # (the locked shadow cannot spin the raised leading tone); a V/V-free span keeps parallel 6ths.
        figurations = auto_texture_sequences(
            figurations=figurations, harmonic_grid=harmonic_grid, metre=brief.metre, tracer=tracer,
        )
        # seat_spun_cell also draws and assigns the COMPANION figure (planner_authority.md S13):
        # from the block structure it derives the per-bar figure schedule (head vs companion over
        # each swap ground that is not the climax/liquidation panel) and splits the ground's spun
        # spans accordingly. The whole companion mechanism lives there; this passes the blocks and
        # the two excluded panel indices it needs.
        figurations = seat_spun_cell(
            brief=brief, figurations=figurations, harmonic_grid=harmonic_grid,
            scoring=scoring, probe=probe, cell_rng_salt=_CELL_RNG_SALT,
            blocks=blocks, climax=climax, liquidation=liquidation,
        )
        # The hand-over, register, relief, peer and texture stamps over the FINAL span set, in their one
        # order, then the phrase breaths over the body's phrases, blocks and turns, then fill 1 of the line plan
        # (device_schedule_stamps): relief is content_rng's second consumer, after the phrased body above.
        figurations, breath_plan = stamp_spans(
            figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring, brief=brief,
            total_bars=total_bars, content_rng=content_rng, break_plan=body.break_plan, blocks=blocks,
            owners=owners, phrases=body.phrases, tracer=tracer, register_frame=register_frame,
        )
        # #0207 arc: apply the pre-cadence gather -- the chromatic 4 -> #4 -> 5 harmony over its grid
        # slots and the raised-#4 compass headroom on its span (device_schedule_gather.apply_gather).
        # LAST, so no stamp pass drops the headroom; a no-op off the gather (byte-identical elsewhere).
        figurations, harmonic_grid = apply_gather(
            figurations=figurations, harmonic_grid=harmonic_grid, blocks=blocks,
            brief=brief, metre=brief.metre,
        )
        assert_body_sounds_as_planned(
            grid=harmonic_grid, body=body, key_journey=key_journey,
            metre=brief.metre, max_root_run=brief.body_max_root_run)
        # The hand-off MARKS (figure_memory.md S5; KB3.3): echo read off fill 1's statements on the final spans (fill 1
        # ran as stamp_spans' last pass), yield off the seat facts where the preset guarantees it.
        owners = mark_handoffs(
            owners=owners, figurations=figurations, policy=load_texture_preset(name=brief.texture).handoffs,
            bar_length=metre_bar_length(metre=brief.metre), tracer=tracer)
        return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid,
                         owner_schedule=owners, breath_plan=breath_plan, break_plan=body.break_plan)

    # --- Seam 3b: render (shared engine; a solo sounds its FIGURE alone; emit the trace tree) ---

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        # The shared loop renders every span (realizer.span_render_loop); a solo span renders its
        # FIGURE alone, the plan having seated its non-runner T (S1.0 C7; the runner-alone render,
        # S1.4 B1, realizer.realize_spun_delegate), and the tally feeds the trace tree.
        notes, counts = render_spans(
            plan=plan, resolved=resolved_plan(brief=brief, plan=plan), scoring=scoring,
            bar_length=bar_length, metre=brief.metre, tracer=tracer,
        )
        if _tracer.TRACE_ENABLED:                      # build the tree only when tracing (S13)
            emit_plan_tree(
                brief=brief, plan=plan, counts=counts, bar_length=bar_length, tracer=tracer,
                formation=scoring.formation,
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


def _drop_trill(cadence: CadenceSpec) -> CadenceSpec:
    """Drop the cadential-trill tell so the final V->I arrival is clean rather than a long trill
    (operator ear 2026-07-15: the trill was too long)."""
    return dataclasses.replace(
        cadence, tells=tuple(t for t in cadence.tells if t != CADENCE_TELL_TRILL))
