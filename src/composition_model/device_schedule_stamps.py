"""The device-schedule span STAMPS: the passes that run over the FINAL span set, in their one
order (prelude_voices.md S4.1 stage 5, S10 S1.0 C1).

Split out of device_schedule_model (M008). It is one function because the ORDER is the contract:

1. the HAND-OVER bars (#0333 Part 2) -- a function of the span structure (lead_part +
   spun_cell), which the stamps below do not change, so they are read off the PRE-stamp spans
   and carried onto the peer grammar for the seam-approach gesture (`span_frame.handover_bars`);
2. the per-bar figure REGISTER trajectory (#0229/#0244): which OCTAVE each bar's figure sits in,
   against the FINAL cell and the real grid, since the seat window is a function of the cell's
   reach and the chord roots are the grid's. It also carries the develop opening lift;
3. WHICH bars the figure BREATHES on (P1a), drawn off the measured slice population, replacing
   `spun_elaboration`'s authored `bar % 3`. The ONE pass here that consumes ``content_rng``, and
   the second consumer of that stream after the phrased body (`plan_phrased_body`, inside
   `device_schedule_sounding_roots.plan_body_roots` since #0527), so moving it re-rolls every relief
   draw;
4. the moving peer's per-bar RHYTHM (peer_rhythm_grammar.md): a per-piece density off the mined
   population tilts the metre's slot rates, then each bar's peer slots are drawn on the peer's
   own stream and carried on every dialogue span; the seam lift is the break plan's;
5. the planned TEXTURE (planner.texture_plan, S1.0 C5): every span's seats, read off the FINAL
   spans (their families already rewritten by the contract and the V/V upgrade) and the owner
   schedule. It consumes no stream: the pedal holders it plans (S1.0 C6) are the VM's deterministic
   Dist walk by Locus index. It seats each D.solo span's non-runner T (C7; `(T, rest)`, not rendered
   since S1.4 B1) off the owner schedule's `solo` turns (C21), the one statement of which bars are solo;
6. the figure ENTRY (`composition_model.device_schedule_entry`, praeludium_figure_entry.md), for a preset whose
   `figure_entry` is `voice_led` alone: each whole bar's opening member and octave for a runner above its second
   voice, chosen over the raw figures the planned texture and the drawn relief build, so it runs last. It consumes
   no stream.

`prelude_arch` does NOT run this chain: it stamps the register trajectory, the peer grammar and the
texture only (`prelude_arch.build_spans`); its preset's entry is the rotation. The hand-over, relief and seam-lift stamps would move its
notes (they are read by `spun_dialogue`), and its seam behaviour is ear-approved as it stands.
"""
from __future__ import annotations

from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_owner_schedule import OwnerSchedule
from composition_model.device_schedule_break import seam_bars
from composition_model.device_schedule_entry import stamp_figure_entries
from planner.break_plan import BreakPlan
from planner.figure_register_trajectory import stamp_figure_register
from planner.peer_rhythm_source import stamp_peer_grammar
from planner.relief_schedule import stamp_relief_bars
from planner.texture_plan import plan_texture
from planner.texture_preset_load import texture_seat_targets
from register.span_frame import handover_bars
from rng import RngSource


def stamp_spans(
    *, figurations: list[FigurationSpec], harmonic_grid: HarmonicGrid, scoring: Scoring,
    brief: ResolvedBrief, total_bars: int, content_rng: RngSource, break_plan: BreakPlan,
    blocks: list[tuple[int, int, str]], owners: OwnerSchedule,
) -> list[FigurationSpec]:
    """Stamp the hand-over, register, relief, peer, texture and figure-entry passes onto *figurations*, in that
    order."""
    handover: frozenset[int] = handover_bars(figurations=figurations)
    seats = texture_seat_targets(texture=brief.texture, scoring=scoring)
    spans: list[FigurationSpec] = stamp_figure_register(
        figurations=figurations, harmonic_grid=harmonic_grid, scoring=scoring,
        metre=brief.metre, total_bars=total_bars, seat_targets=seats,
    )
    spans = stamp_relief_bars(
        spans=spans, rng=content_rng, harmonic_grid=harmonic_grid, metre=brief.metre)
    spans = stamp_peer_grammar(
        spans=spans, seed=brief.seed, metre=brief.metre, total_bars=total_bars,
        handover=handover, lift_bars=seam_bars(plan=break_plan, blocks=blocks),
    )
    spans = plan_texture(figurations=spans, owners=owners, scoring=scoring, base_subdivision=brief.base_subdivision,
                         seat_targets=seats)
    return stamp_figure_entries(figurations=spans, pre_stamp=figurations, harmonic_grid=harmonic_grid,
                                scoring=scoring, brief=brief, total_bars=total_bars, seat_targets=seats)
