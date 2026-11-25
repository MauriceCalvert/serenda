"""The device-schedule span STAMPS: the passes that run over the FINAL span set, in their one
order (prelude_voices.md S4.1 stage 5, S10 S1.0 C1).

Split out of device_schedule_model (M008). It is one function because the ORDER is the contract:

0. the figure's SECTIONAL RHYTHM (`planner.figure_rhythm_sections`, the texture preset's `figure_rhythm`): each section
   of blocks restates the head cell in its drawn one-beat rhythm, FIRST, so every stamp below reads the final cell.
   It consumes its own stream only, never ``content_rng``; a genre naming no grammar is untouched;
1. the HAND-OVER bars (#0333 Part 2) -- a function of the span structure (lead_part +
   spun_cell), which the stamps below do not change, so they are read off the PRE-stamp spans
   and carried onto the peer grammar for the seam-approach gesture (`span_frame.handover_bars`);
2. the per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure sits in,
   against the FINAL cell and the real grid, since the seat window is a function of the cell's
   reach and the chord roots are the grid's. It also carries the develop opening lift, and hands
   its per-bar decision (`BarSeat`) on to fill 1 (figure_memory.md S3.5, C5);
3. WHICH bars the figure BREATHES on (P1a), drawn off the measured slice population, replacing
   `spun_elaboration`'s authored `bar % 3`. The ONE pass here that consumes ``content_rng``, and
   the second consumer of that stream after the phrased body (`plan_phrased_body`, inside
   `device_schedule_sounding_roots.plan_body_roots` since #0527), so moving it re-rolls every relief
   draw;
4. the moving peer's per-bar RHYTHM (peer_rhythm_grammar.md): a per-piece density off the mined
   population tilts the metre's slot rates, then each bar's peer slots are drawn on the peer's
   own stream and carried on every dialogue span; the seam lift is the break plan's. Then the praeludium's
   drawn BASS (`planner.leapbass_rhythm.stamp_leapbass_grammar`, design C, `output/nvoice_parts/bass/
   design_c.md`): one Bach model per run of leaping-bass bars, its rhythm restated at the model's own rate, on its
   three own streams (a 6/8 praeludium, under the hull floor, keeps BWV 850's every-beat bass);
5. the planned TEXTURE (planner.texture_plan, S1.0 C5), after the CO-RUN stamp (planner.texture_corun, A3b: a
   realised swell panel's spans become the co-run -- family, relief, material): every span's seats, read off the FINAL
   spans (their families already rewritten by the contract and the V/V upgrade) and the owner
   schedule. It consumes no stream: the pedal holders it plans (S1.0 C6) are the VM's deterministic
   Dist walk by Locus index. It seats each D.solo span's non-runner T (C7; `(T, rest)`, not rendered
   since S1.4 B1) off the owner schedule's `solo` turns (C21), the one statement of which bars are solo;
6. the PHRASE BREATHS (`planner.phrase_breath_plan`, stage BR): the phrase ends the body's phrase plan, the device
   blocks and the texture's owner turns state (`planner.phrase_breath_ends`), walked in time at the brief's tempo,
   just before fill 1, which builds them. It consumes no stream and reads the texture's spans; the plan is traced
   (`L2br`) and returned beside the spans, for `PlanSpans.breath_plan`;
7. FILL 1 of the line plan, the RUNNER (`planner.spun_runner_plan`, figure_memory.md S3.5), on the spans every
   stamp above produced, the register decision of stamp 2 and the breaths of stamp 6 (built at source in the windows
   they touch): the last planning pass, consuming no stream. The echo stamp that reads its statements runs in the
   model, after the gather (`planner.echo_stamp`, S5).

`prelude_arch` does NOT run this chain: it stamps the register trajectory, the peer grammar and the
texture only (`prelude_arch.build_spans`), then its breaths and fill 1 after them. The hand-over, relief and seam-lift
stamps would move its notes (they are read by `spun_dialogue`), and its seam behaviour is ear-approved as it
stands.
"""
from __future__ import annotations

from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from common.domain_breath_plan import BreathPlan
from common.domain_owner_schedule import OwnerSchedule
from composition_model.device_schedule_break import seam_bars
from common.domain_break_plan import BreakPlan
from planner.figure_register_trajectory import stamp_figure_register
from planner.figure_rhythm_sections import stamp_figure_rhythm
from planner.leapbass_rhythm import stamp_leapbass_grammar
from planner.peer_rhythm_source import stamp_peer_grammar
from planner.phrase_breath_ends import device_phrase_ends, interior_phrase_bars
from planner.phrase_breath_plan import plan_breaths
from planner.phrase_plan import Phrase
from planner.relief_schedule import stamp_relief_bars
from planner.spun_runner_plan import plan_spun_runners
from planner.texture_corun import stamp_corun
from planner.texture_plan import plan_texture
from planner.texture_preset_load import load_texture_preset, texture_seat_targets
from register.span_frame import handover_bars
from rng import RngSource
from theory.metre import bar_length
from tracer import Tracer


def stamp_spans(
    *, figurations: list[FigurationSpec], harmonic_grid: HarmonicGrid, scoring: Scoring,
    brief: ResolvedBrief, total_bars: int, content_rng: RngSource, break_plan: BreakPlan,
    blocks: list[tuple[int, int, str]], owners: OwnerSchedule, phrases: tuple[Phrase, ...], tracer: Tracer,
    register_frame: RegisterFrame | None,
) -> tuple[list[FigurationSpec], BreathPlan]:
    """Stamp the hand-over, register, relief, peer, leaping-bass and texture passes onto *figurations*, in that order, plan the
    phrase breaths over the body's *phrases*, *blocks* and the texture's turns (traced to *tracer*), and fill 1 of the
    line plan last; the spans and the breath plan."""
    figurations = stamp_figure_rhythm(
        spans=figurations, blocks=blocks, grammar=load_texture_preset(name=brief.texture).figure_rhythm,
        metre=brief.metre, seed=brief.seed,
        grid=harmonic_grid)
    handover: frozenset[int] = handover_bars(figurations=figurations)
    seats = texture_seat_targets(texture=brief.texture, scoring=scoring, frame=register_frame)
    spans, bar_seats = stamp_figure_register(
        figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring,
        metre=brief.metre, total_bars=total_bars, seat_targets=seats,
    )
    spans = stamp_relief_bars(
        spans=spans, rng=content_rng, harmonic_grid=harmonic_grid, metre=brief.metre,
        phrase_ends=interior_phrase_bars(phrases))
    spans = stamp_peer_grammar(
        spans=spans, seed=brief.seed, metre=brief.metre, total_bars=total_bars,
        handover=handover, lift_bars=seam_bars(plan=break_plan, blocks=blocks),
    )
    spans = stamp_leapbass_grammar(spans=spans, seed=brief.seed, metre=brief.metre, total_bars=total_bars)
    spans, corun = stamp_corun(spans=spans, break_plan=break_plan, bar_seats=bar_seats, grid=harmonic_grid,
                               metre=brief.metre, schedule_type=brief.schedule_type)
    spans = plan_texture(figurations=spans, owners=owners, scoring=scoring, base_subdivision=brief.base_subdivision,
                         seat_targets=seats, corun=corun)
    breaths = plan_breaths(
        ends=device_phrase_ends(figurations=spans, harmonic_grid=harmonic_grid, phrases=phrases, blocks=blocks,
                                bar_length=bar_length(metre=brief.metre)),
        figurations=spans, harmonic_grid=harmonic_grid, metre=brief.metre, tempo_bpm=brief.tempo_bpm, tracer=tracer)
    return plan_spun_runners(figurations=spans, harmonic_grid=harmonic_grid, scoring=scoring, brief=brief,
                             seats=bar_seats, breaths=breaths.breaths, register_frame=register_frame), breaths
