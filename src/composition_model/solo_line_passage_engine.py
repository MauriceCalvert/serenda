"""The PASSAGE line engine: a solo line planned as a FRAME of held passages and gestures, behind the `solo_line`
Form (`docs/Tier3_Design/violin_prelude.md` S11, V1).

The Form dispatches to the engine its genre names with `line_engine:` (`solo_line_engines`); this is the one
named `passage`. Its five hooks are the Form's plan hooks, and the render that emits the planned line is the
Form's own, unchanged:

  * `pinned_metre`, `journey_labels`, `body_bars` read the key-free FRAME the seed draws (`drawn_frame`, from
    the slice the genre names with `plan_models:`): its metre, its key itinerary as resolver labels, its length;
  * `plan_spine` places the frame in the piece's key on its instrument (`placed_frame`: T, D and the apex off
    the instrument's open strings and compass, the pin passages' search) and states both in the trace -- the
    draw's own line first, which a pre-registration reads (S11.12) -- and returns each key region at its first
    bar; no cadence is planned, the walk states its own arrivals;
  * `build_spans` walks the harmony on the frame's conditioning (`admits`, `guarded`, `unheld`, `plain`) with
    the walk grammar the genre names (`walk_grammar:`), draws the departure's applied dominants, builds the grid,
    and writes the whole line over it (`solo_line_passage.passage_line`) for the render to emit.

Every musical decision is in the slice's rule files (`data/grammars/<slice>/frame.yaml`, `passages.yaml`); the
code names no genre, instrument or pitch (M010, L029). A brief whose metre or key path is not the frame's own is
a route around the frame and refuses. The grain is stated twice -- the genre's `base_subdivision:` and
`passages.yaml`'s `grain` -- so a brief whose subdivision is not the grain the surface lays refuses too.
"""
from __future__ import annotations

from pathlib import Path

from common.domain import (CadenceSpec, DramaturgicArc, FramePlan, GeneratedSubjectPair, ResolvedBrief, Scoring)
from composition_model.base import PlanSpans
from composition_model.solo_line_frame import drawn_frame, placed_frame
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_trace import draw_line, placed_lines, spans_line, surface_line
from composition_model.solo_line_frame_view import region_labels
from composition_model.solo_line_passage import passage_line
from composition_model.solo_line_quality import applied_dominants, load_applied
from composition_model.solo_line_walk import draw_walk
from composition_model.solo_line_walk_grammar import load_walk_grammar
from composition_model.solo_line_walk_grid import SOLO_VOICE, plan_spans, walk_grid
from planner.key_journey_resolver import resolve_journey
from planner.passage_metric_feint import passage_feint
from planner.passage_appoggiaturas import passage_appoggiaturas
from rng import RngSource
from tracer import Tracer


class PassageEngine:
    """The frame's engine: a drawn frame placed on the instrument, the walk on its conditioning, the passages."""

    name: str = "passage"

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int] | None:
        """The frame's drawn metre."""
        return drawn_frame(slice_name=_slice(merged.get("plan_models")), seed=seed, mode=mode).metre

    def journey_labels(self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
                       answer_interval: int, seed: int, scope: str) -> list[str]:
        """The frame's key itinerary, one label per region; `scope` does not truncate a frame."""
        draw = drawn_frame(slice_name=_slice(merged.get("plan_models")), seed=seed, mode=mode_key)
        return region_labels(draw=draw, rules=load_frame_rules(slice_name=draw.slice_name))

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The frame's length: the sum of its sections' bars."""
        return drawn_frame(slice_name=_slice(brief.plan_models), seed=brief.seed, mode=brief.mode).bars

    def plan_spine(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
                   jitter_rng: RngSource | None, arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int],
                   templates_path: Path, inversion_interval: int, cadence_rng: RngSource,
                   tracer: Tracer) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """Each key region at its first bar, the frame placed and stated in the trace; no cadence."""
        plan = _placed(brief=brief, scoring=scoring)
        assert body_bars == plan.walk.bars, f"the body is {body_bars} bars but the frame is {plan.walk.bars}"
        for line in [draw_line(draw=plan.draw)] + placed_lines(plan=plan):
            tracer.trace_decision(line)
        return [(r.first_bar, r.key) for r in plan.walk.regions], []

    def build_spans(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
                    arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
                    total_bars: int, content_rng: RngSource, tracer: Tracer) -> PlanSpans:
        """The walk on the frame's conditioning, its applied dominants, the grid, and the line over it."""
        plan = _placed(brief=brief, scoring=scoring)
        assert total_bars == plan.walk.bars, f"the piece is {total_bars} bars but the frame is {plan.walk.bars}"
        walk = draw_walk(plan=plan.walk, grammar=load_walk_grammar(slice_name=brief.walk_grammar), rng=content_rng,
                         admits=plan.walk.admits, guarded=plan.walk.guarded, unheld=plan.walk.unheld)
        secondaries = applied_dominants(plan=plan.walk, walk=walk, shares=load_applied(slice_name=brief.walk_grammar),
                                        rng=content_rng, plain=plan.walk.plain)
        tracer.trace_decision(spans_line(spans=plan_spans(plan=plan.walk)))
        figurations, grid = walk_grid(plan=plan.walk, walk=walk, secondaries=secondaries, key_journey=key_journey,
                                      cadences=cadences, tracer=tracer)
        line, states = passage_line(plan=plan, rules=load_frame_rules(slice_name=plan.draw.slice_name), grid=grid,
                                    open_strings=scoring.voice_open_strings()[SOLO_VOICE])
        tracer.trace_decision(surface_line(states=states))
        groupings = passage_feint(plan=plan, line=line, part=SOLO_VOICE, tracer=tracer) if brief.metric_feint else ()
        ornamented = passage_appoggiaturas(plan=plan, line=line, grid=grid, part=SOLO_VOICE,
                                   capability=scoring.voice_capability(SOLO_VOICE), groupings=groupings,
                                   tempo_bpm=brief.ornament_tempo_bpm(score_tempo_bpm=brief.tempo_bpm),
                                   rate=brief.ornamentation, tracer=tracer)
        return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=grid, line=ornamented,
                         metric_groupings=groupings)


def _slice(found: object) -> str:
    """The genre's frame slice. A passage-engine line with none has no frame to draw."""
    assert isinstance(found, str) and found, (
        "a solo line on the passage engine needs `plan_models:` in its genre file, naming the grammar slice "
        "whose frame.yaml and passages.yaml (data/grammars/<slice>/) its frame is drawn and sounded from "
        "(M010: the code never names a genre)")
    return found


def _placed(*, brief: ResolvedBrief, scoring: Scoring) -> FramePlan:
    """The frame this brief's seed draws, placed in its key on its instrument -- once the brief is shown to carry
    the metre and key path the resolver took from the same draw, and the grain the surface lays."""
    draw = drawn_frame(slice_name=_slice(brief.plan_models), seed=brief.seed, mode=brief.mode)
    rules = load_frame_rules(slice_name=draw.slice_name)
    labels = region_labels(draw=draw, rules=rules)
    assert rules.surface.grain * brief.base_subdivision == 1, (
        f"{draw.slice_name}: the genre counts its grain as 1/{brief.base_subdivision} (`base_subdivision:`) but "
        f"passages.yaml lays every note at {rules.surface.grain}; one grain is stated twice, so the two must agree "
        f"-- fix whichever file is wrong")
    assert tuple(brief.metre) == draw.metre and list(brief.subject_key_path) == resolve_journey(
        home_key=brief.home_key, journey=labels), (
        f"{draw.slice_name} seed {draw.seed}: the piece is in {brief.metre} on {brief.subject_key_path}, but the "
        f"frame drew {draw.metre} on {labels} in {brief.home_key}. A frame's metre and key path ARE the draw's, "
        f"so a brief that states either routes around it; remove the key from the brief.")
    assert brief.walk_grammar, (
        "a solo line on the passage engine needs `walk_grammar:` in its genre file, naming the grammar slice whose "
        "walk_free.yaml its harmonic walk and applied dominants follow (M010: the code never names a genre)")
    return placed_frame(draw=draw, home_key=brief.home_key, open_strings=scoring.voice_open_strings()[SOLO_VOICE],
                        compass=scoring.voice_compass()[SOLO_VOICE], walk_grammar=brief.walk_grammar)
