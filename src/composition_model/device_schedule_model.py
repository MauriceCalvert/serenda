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
  solo             : a SINGLE unaccompanied voice (which one is drawn per piece, #0359)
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
    solo_bars,
    span_bars_of,
    tiled_blocks,
)
from composition_model.device_schedule_spine import (
    has_journey_spine, schedule_key_journey, spine_required_boundaries,
)
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_gather import apply_gather
from composition_model.device_schedule_seat import seat_spun_cell
from composition_model.device_schedule_solo import solo_figure_voice, solo_lead_role
from composition_model.device_schedule_texture import auto_texture_sequences
from composition_model.device_schedule_tree import emit_plan_tree, voice_counts
from device_schedule.device_schedule_device_isa import realise_device
from planner.cadence_planner import plan_cadences
from composition_model.device_schedule_break import plan_break, seam_bars
from composition_model.device_schedule_climax import transform_block_cell
from planner.develop_schedule import plan_develop_runs
from planner.figure_register_trajectory import stamp_figure_register
from planner.harmonic_grammar import TONIC_CLOSE
from planner.harmonic_planner import plan_harmonic_grid
from planner.half_bar_clock import half_bar_clock
from planner.phrase_plan import Phrase, plan_phrased_body
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from planner.peer_rhythm_source import stamp_peer_grammar
from planner.quality_source import quality_context
from planner.relief_schedule import stamp_relief_bars
from register.span_frame import handover_bars
from composition_model.device_schedule_vm_route import render_one_span, resolved_plan
from realizer.spun_carry import (
    EMPTY_SPUN_CARRY,
    SpunCarry as SpunSeamCarry,
    next_spun_carry,
)
from realizer.realize_seam import SpanCarry, empty_carry
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_CELL_RNG_SALT: int = 0xCE11        # the mined-cell stream (separate so the walk and cell don't collide)
_DEVELOP_RNG_SALT: int = 0xDE7E     # the ground's develop-schedule stream (separate from cell/walk/relief)
# The moving-peer spin family (device_isa._SPUN), and the recipe default when a device names
# none. A block of this family carries the piece's drawn rising peer-density trajectory, so
# its far point is already intensified and the climax diminution is declined there.
_MOVING_PEER_FAMILY: str = "spun_dialogue"
# The device whose block sheds a voice in seam 3b (`solo_bars`): a solo block is already a
# density collapse, so it declines the liquidation augment (#0344).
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

    # --- Seam 1: resolve (inert -- no subject geometry) ----------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # No subject: inert, schema-valid defaults so the shared ResolvedBrief stays fully typed
        # (base.ModelKnobs). NOT musical decisions -- no knob is read on this Form's path: the cell
        # is a mined figure that fits one bar (device_schedule_cells), and generate_pair states no
        # subject. The genre YAML therefore declares none of them.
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

    # --- Seam 2a: spine (schedule-driven key journey) ------------------------------------

    def plan_spine(
        self, *, brief: ResolvedBrief, body_bars: int, jitter_rng: "RngSource | None",
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path,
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
        # The walk is now PHRASED (campaign step 3b): it is cut into phrases that each close in a
        # named key, because the fabric alone gave a piece that moves correctly bar to bar and
        # never departs or returns -- one walk from the tonic with one close at the very end. The
        # closes are root degrees only; nothing is stamped on the surface (D017), and the walk
        # runs straight through every phrase seam. The terminal contract is unchanged: the last
        # phrase still resolves home so the handoff to the cadence stamp cannot retrogress
        # (#0053). The body is contiguous by construction -- `tiled_blocks` reserves the cadence
        # at the back -- so its first block's bar is its start.
        body_bars: int = sum(bars for _s, bars, _d in blocks)
        body_roots: tuple[int, ...] = ()
        phrases: tuple[Phrase, ...] = ()
        if body_bars:
            body_roots, phrases = plan_phrased_body(
                start_bar=blocks[0][0], bars=body_bars, key_journey=key_journey,
                rng=content_rng, terminal_close=TONIC_CLOSE,
                max_root_run=brief.body_max_root_run,
            )
            _trace_phrases(phrases=phrases, tracer=tracer)
        figurations: list[FigurationSpec] = []
        spent: int = 0
        # Place, sustain and harmonise the far-point climax + the terminal liquidation in one pass
        # (device_schedule_climax): the mined diminution wave and density-ritard laws, the #0207
        # phase-2 sustain that gives a lone far-point arrival room to crest, and the descending-fifths
        # motion that keeps the widened panel's harmony moving so it does not pad into a literal repeat.
        # ... UNDER the drawn BREAK PLAN (device_schedule_break, prelude_break_plan.md): the
        # diminution fires only as a drawn swell, the migration hands the ground's figure to the
        # bass over its run, the seam lifts the peer before the close. Empty off a break grammar.
        blocks, body_roots, climax, liquidation, break_plan = plan_break(
            blocks=blocks, probe=probe, key_journey=key_journey, home=brief.home_key,
            total_bars=total_bars, body_roots=body_roots, brief=brief, tracer=tracer,
        )
        for i, (start, bars, dev) in enumerate(blocks):
            key = key_at_bar(key_journey=key_journey, bar=start)
            recipe = recipes().device(dev)
            # The climax panel diminishes the cell (the density wave), the liquidation augments it
            # (the closing ritard); every other block keeps the probe -- device_schedule_climax.
            # The diminution is DECLINED where this block's own texture hands the lift to the PEER
            # (a moving-peer family carries the piece's drawn rising density trajectory): the corpus
            # states the far-point break devices as alternatives, so a piece takes one, not both.
            # The AUGMENT is declined the same way when the liquidation block is a D.solo: that
            # block sheds a voice in seam 3b, which already IS the closing density collapse, so
            # augmenting as well thins the same two bars twice (#0344).
            block_cell: GestureCell = transform_block_cell(
                index=i, climax=climax, liquidation=liquidation, probe=probe,
                peer_carries_lift=(recipe.figure_family or _MOVING_PEER_FAMILY)
                == _MOVING_PEER_FAMILY,
                block_drops_bass=dev == _SOLO_DEVICE)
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
                total_bars=total_bars, develop_plan=develop_plan,
                # The piece's two-voice CONTRACT (prelude_break_plan.md B1, a genre preset):
                # the swap dialogue leaves every device byte-identical.
                contract=brief.contract,
                migration=break_plan.migration,
                # WHICH register carries an unaccompanied passage (#0359): one draw per
                # PIECE, so every solo block commits together as a Bach movement does. Pure in
                # the seed, so asking per block costs nothing and carries no state.
                lead_role=(solo_lead_role(brief=brief) if dev == _SOLO_DEVICE else "soprano"),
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
        # The per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure
        # sits in, decided here against the FINAL cell and the real grid. Last, because the seat
        # window is a function of the cell's reach and the chord roots are the grid's. It also
        # carries the develop opening lift, which used to be a +-12 inside the seat.
        # WHICH bars the figure BREATHES on (P1a): drawn off the measured slice population and
        # stamped on every span, replacing `spun_elaboration`'s authored `bar % 3` -- which ran
        # six and a half times the corpus rate and sat in exact phase with the carrier swap's
        # role period. It wraps the register stamp rather than following it as its own statement
        # because this module sits exactly ON the M008 cap; both are one-job passes over the
        # final span set, and the relief draw must see that set (the texture pass and the seat
        # rewrite spans above, and the candidate bars are theirs).
        # The moving peer's per-bar rhythm is drawn and stamped in the SAME wrapped pass (this
        # module is on the M008 cap): a per-piece density off the mined population tilts the
        # metre's slot rates, then each bar's peer slots are drawn stochastically (A005) and
        # carried on every dialogue span, read by realizer.spun_peer -- replacing spun_peer's
        # authored `_PEER_*` constants (peer_rhythm_grammar.md). No dialogue span -> untouched.
        # The hand-over bars (#0333 Part 2) are a function of the span structure (lead_role +
        # spun_cell), unchanged by the stamps below, so compute them from the pre-stamp figurations
        # and carry them onto the peer grammar for the seam-approach gesture (span_frame.handover_bars).
        handover: frozenset[int] = handover_bars(figurations=figurations, scoring=scoring)
        figurations = stamp_peer_grammar(spans=stamp_relief_bars(spans=stamp_figure_register(
            figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring,
            metre=brief.metre, total_bars=total_bars,
        ), rng=content_rng, harmonic_grid=harmonic_grid, metre=brief.metre),
            seed=brief.seed, metre=brief.metre, total_bars=total_bars, handover=handover,
            lift_bars=seam_bars(plan=break_plan, blocks=blocks))
        # #0207 arc: apply the pre-cadence gather -- the chromatic 4 -> #4 -> 5 harmony over its grid
        # slots and the raised-#4 compass headroom on its span (device_schedule_gather.apply_gather).
        # LAST, so no stamp pass drops the headroom; a no-op off the gather (byte-identical elsewhere).
        figurations, harmonic_grid = apply_gather(
            figurations=figurations, harmonic_grid=harmonic_grid, blocks=blocks,
            brief=brief, metre=brief.metre,
        )
        return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid)

    # --- Seam 3b: render (shared engine; a solo keeps its FIGURE alone; emit the trace tree) ---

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
            if fg.start_bar in solo:                   # a solo device: keep the FIGURE alone
                # The surviving line is the one carrying the FIGURE, whichever register that is
                # -- `span_roles` resolves it from the span's lead_role (#0359). It was the
                # literal voice 0, which agreed with the spec only because a plain state spin was
                # itself hardcoded soprano-led: two literals that happened to match. Read the role
                # and they cannot drift, and a bass-led solo keeps the figure instead of stranding
                # the walk -- an unaccompanied ACCOMPANIMENT, the #0344 collapse in a new place.
                span_notes = [n for n in span_notes
                              if n.voice == solo_figure_voice(spec=fg, scoring=scoring)]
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


def _drop_trill(cadence: CadenceSpec) -> CadenceSpec:
    """Drop the cadential-trill tell so the final V->I arrival is clean rather than a long trill
    (operator ear 2026-07-15: the trill was too long)."""
    return dataclasses.replace(
        cadence, tells=tuple(t for t in cadence.tells if t != CADENCE_TELL_TRILL))
