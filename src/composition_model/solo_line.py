"""The `solo_line` Form: ONE sounding voice that carries its own harmony.

The texture of Bach's cello preludes, measured and designed in
`docs/Tier3_Design/cello_prelude.md` section 8: a line that states a chord per bar over a planned
bass and re-hears its own figure as the harmony turns underneath it. It is neither merged voices
nor a two-voice texture with a voice dropped -- section 2.10 measured that the figure never keeps
its slot-to-chord-member map across a re-fit, which is exactly what a voice would keep.

The Form is a technique, not a genre (M009): any solo melodic instrument can take it. The genre
file names its corpus slice (`plan_models:`, its models and its grammar) and its consort; this module
names neither.

STAGE: R10's wiring (`docs/Tier3_Design/cello_prelude_rules_layer.md` S9/S10). The PLAN is the
RULES': a FORM ARCHETYPE drawn from `data/grammars/<slice>/archetypes.yaml` and realised into
phases (`solo_line_rules_draw`), a metre and a key itinerary synthesised from the promoted form
bands (`solo_line_synth`), key regions, pedal blocks, apex, close and harmonic devices assembled by
`solo_line_rules_plan` -- and NOT one named Bach piece, which is what ruling R4 used to require and
R10 retires. What is still read from a model file is the SURFACE alone: the five per-piece tables
`bass`, `top`, `clock`, `figure` and `weave`, plus the final chord's inner intervals and
`block_tile_end` (S6.4's residue, and the work of S4's engine swap and S5). The whole architecture
is carried on `FormalPlan.model_plan`.
The WALK is `solo_line_walk`: Bach's grammar conditioned on that architecture, the drawn devices
held as link classes at their bars; `solo_line_quality` then makes some falling-fifth chords APPLIED
dominants (S3b, section 8.12); `solo_line_bass` plans one BASS ANCHOR per bar on the grid (S3d,
section 8.13), carried on `FormalPlan.bass`, and `solo_line_top` one TOP ANCHOR per bar above it (S3e,
section 13), carried on `FormalPlan.top` -- the two together are the bar's band, which is what makes the
texture COMPOUND rather than a line inside a bound. The SURFACE is `solo_line_weave` (S4e, S21): the
two strands are PLACED at their own slots of each figure window and the harmony fills what is left,
a piece holding ONE drawn principal figure over stretches (`solo_line_weave_figure`, #0513) and
dealing every other window out (`solo_line_weave_deal`, whose no-adjacency legality is #0491's
generator half). Planned here and carried on `FormalPlan.line` so the render only emits it.
**`solo_line_line` -- one CELL per notated beat off the family's vocabulary (S4d, sections 11-12,
ruling R8) -- is the SUPERSEDED path and composes nothing**: S21 re-pointed the Form at the weave,
and `draw_line`'s only caller in the repository is `tests/solo_line_line_test.py`. Restoring it is
build item S5 of `cello_prelude_rules_layer.md` (#0492). The data comes
from the slice the genre names (`plan_models:`: its models and its grammar), never from a slice named
here. Nothing here appends a stamped close: like the canon Form, this model states its own final music
(section 8.5) and returns no cadence request.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.domain import (CadenceSpec, DramaturgicArc, FormalPlan, GeneratedSubjectPair, ModelPlan,
                           Note, ResolvedBrief, Scoring)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.solo_line_bass import draw_bass
from composition_model.solo_line_bass_grammar import load_bass_grammar
from composition_model.solo_line_close import final_sonority
from composition_model.solo_line_weave import draw_weave
from composition_model.solo_line_plan import SOLO_VOICE, plan_spans, walk_grid
from composition_model.solo_line_rules_draw import composed_plan, drawn_form
from composition_model.solo_line_synth import synthesized_plan
from composition_model.solo_line_quality import applied_dominants, load_applied
from composition_model.solo_line_top import draw_top
from composition_model.solo_line_top_grammar import load_top_grammar
from composition_model.solo_line_trace import (bass_line, close_line, plan_lines, spans_line,
                                               top_line, weave_line)
from composition_model.solo_line_walk import draw_walk
from composition_model.solo_line_walk_grammar import load_walk_grammar
from composition_model.solo_line_clock import clock
from composition_model.solo_line_windows import apex_seat, grounds
from emission.emit import RawVoices, spell_and_emit
from planner.key_journey_resolver import resolve_journey
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.grid_harmony import slot_at
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_INERT_SUBJECT_BARS = 1
_INERT_INVERSION = 7


class SoloLineModel(CompositionModel):
    name = "solo_line"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # A solo line states no subject, so every knob here is inert and exists only to keep the
        # shared ResolvedBrief typed -- the same defaults the other non-imitative Forms supply.
        # lawcheck: L029 inert subject geometry -- a Form with no subject reads no knob here
        return ModelKnobs(
            subject_length_bars=_INERT_SUBJECT_BARS,
            # One entry even at a single voice: the planner reads `inversion_distances[0]` on every
            # path (formal_planner.plan), and the value is inert here -- there is nothing to invert.
            inversion_distances=[_INERT_INVERSION] * max(1, voice_count - 1),
            stretto="none",  # lawcheck: L029 inert -- no exposition to place
            opening_degree=1,  # lawcheck: L029 inert -- this Form states no subject to open with
            archetype_bias=["scalar"],  # lawcheck: L029 inert -- the figure is not biased here
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int] | None:
        """The SYNTHESISED metre, drawn from the metres the family attests (R10 S6.1)."""
        return synthesized_plan(slice_name=_models(merged), seed=seed, mode=mode).metre

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        """The SYNTHESISED key itinerary, region by region (R10 S6.1). `scope` does not truncate
        it: a prelude leaves home and comes back, and half of that is not an architecture."""
        return list(synthesized_plan(slice_name=_models(merged), seed=seed,
                                     mode=mode_key).itinerary)

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        """No subject: a prelude spins a figure, it does not state a theme."""
        return None

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The drawn archetype's own length -- the SUM of the phases it realised (S9.3). An
        archetype scales by adding phases at its own phase length, never by stretching them, so the
        length is a consequence of the tiling and is neither drawn nor handed over."""
        return _form(brief=brief)[1].bars

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        return None

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> None:
        """The close is the model's own music (section 8.5), never an appended stamp."""
        return None

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """Each key at its region's first bar, exactly as the model places it -- no jitter, no
        rescaling (section 8.10). No cadence is planned: the walk states its own arrivals (S3)."""
        plan = _plan(brief=brief)
        assert body_bars == plan.bars, f"the body is {body_bars} bars but {plan.model} is {plan.bars}"
        for line in plan_lines(plan=plan):
            tracer.trace_decision(line)
        return [(r.first_bar, r.key) for r in plan.regions], []

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        """One span per phase, split at the key changes, each carrying the harmonic walk (S3a: Bach's
        grammar conditioned on the model's architecture) as degrees of its own key; then the bass anchors
        on the grid that walk builds (S3d), the top anchors above them (S3e), and the SURFACE woven
        between the two (S4e)."""
        plan = _plan(brief=brief)
        assert total_bars == plan.bars, f"the piece is {total_bars} bars but {plan.model} is {plan.bars}"
        family = _models({"plan_models": brief.plan_models})
        walk = draw_walk(plan=plan, grammar=load_walk_grammar(slice_name=family), rng=content_rng)
        secondaries = applied_dominants(plan=plan, walk=walk, shares=load_applied(slice_name=family),
                                        rng=content_rng)
        tracer.trace_decision(spans_line(spans=plan_spans(plan=plan)))
        figurations, grid = walk_grid(plan=plan, walk=walk, secondaries=secondaries, key_journey=key_journey,
                                      cadences=cadences, tracer=tracer)
        compass = scoring.voice_compass()[SOLO_VOICE]
        bass = draw_bass(plan=plan, grid=grid, bar_length=bar_length(metre=brief.metre),
                         grammar=load_bass_grammar(slice_name=family), compass=compass, rng=content_rng)
        tracer.trace_decision(bass_line(anchors=bass))
        # The floor's CLOCK: which figure windows sound the bar's bass anchor, and which open on it.
        drawn = clock(grounds=grounds(plan=plan, grid=grid, bass=bass[:-1],
                                      bar_length=bar_length(metre=brief.metre)),
                      plan=plan, bass=bass[:-1],
                      per_bar=plan.figure.windows_per_bar(bar_length(metre=brief.metre)),
                      rng=content_rng)
        top_grammar = load_top_grammar(slice_name=family)
        apex = apex_seat(apex=plan.apex, grid=grid, bar_length=bar_length(metre=brief.metre),
                         band=top_grammar.band, compass=compass)
        top = draw_top(plan=plan, grid=grid, bass=bass[:-1], bar_length=bar_length(metre=brief.metre),
                       grammar=top_grammar, compass=compass, apex_midi=apex, rng=content_rng)
        tracer.trace_decision(top_line(anchors=top, bass=bass))
        # The last bar is the model's own stated sonority (S8.5, S16), not a drawn figure, so the
        # surface covers every bar but that one.
        close = final_sonority(plan=plan, grid=grid, anchor=bass[-1],
                               bar_length=bar_length(metre=brief.metre))
        # S4e (S21): the surface is WOVEN -- the two strands PLACED at their own slots and the harmony
        # filling what is left -- rather than a cell drawn and the strands read off what it touched.
        # The piece states ONE principal figure and HOLDS it over stretches of `figure_hold_windows`
        # (#0513): a surface drawn afresh at every window wrote a different shape in every bar.
        # S5 puts the CELL back here and is NOT yet a swap that composes: see rules_layer.md S7 item
        # S5 for the three windows that refuse and what each of them needs.
        woven = draw_weave(plan=plan, grid=grid, bass=bass[:-1], top=top,
                           bar_length=bar_length(metre=brief.metre), drawn=drawn,
                           hold=_hold(brief=brief), rng=content_rng)
        tracer.trace_decision(weave_line(notes=woven.notes, held=woven.held, plan=plan))
        tracer.trace_decision(close_line(notes=close))
        return PlanSpans(entries=[], episodes=[], figurations=figurations, harmonic_grid=grid,
                         model_plan=plan, bass=bass, top=top, line=woven.notes + close)

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        """The planned line, emitted (S8.14): the plan drew every note, so nothing is decided here (A005)."""
        assert plan.line, f"{self.name}: the plan carries no line; `build_spans` draws it before the render"
        raw: RawVoices = {SOLO_VOICE: [(n.onset, n.duration, n.midi, n.degree) for n in plan.line]}
        notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=plan.harmonic_grid)
        # Every note carries the key its degree was read in, stamped off the SAME slot the line was
        # planned against (#0179): the speller reads it and never re-derives a key.
        return [
            replace(n, local_key=slot_at(
                grid=plan.harmonic_grid, onset=(n.onset // bar_length) * bar_length).local_key)
            for n in notes
        ]


def _models(merged: dict) -> str:
    """The genre's corpus slice. A solo line with none has no architecture to follow."""
    found = merged.get("plan_models")
    assert isinstance(found, str) and found, (
        "a solo line needs `plan_models:` in its genre file, naming the corpus slice whose model plans "
        "(data/models/<slice>/) and grammar (data/grammars/<slice>/) it follows (M010: the code never "
        "names a genre)")
    return found


def _hold(*, brief: ResolvedBrief) -> int:
    """How many figure windows the piece holds its principal figure -- the genre's own dial (#0513)."""
    assert brief.figure_hold_windows >= 1, (
        "a solo line needs `figure_hold_windows:` in its genre file, naming how many consecutive "
        "figure windows the piece holds its principal figure (finding #0513; the operator's dial, "
        f"ruling 2026-09-21). Got {brief.figure_hold_windows}")
    return brief.figure_hold_windows


def _form(*, brief: ResolvedBrief) -> tuple:
    """The archetype this piece is and its realised phases -- the same draw every hook gets."""
    return drawn_form(slice_name=_models({"plan_models": brief.plan_models}), seed=brief.seed)


def _plan(*, brief: ResolvedBrief) -> ModelPlan:
    """The plan a compose builds (`solo_line_rules_draw.composed_plan`), once the brief is shown to
    carry the metre and key path the resolver took from the same synthesis."""
    slice_name = _models({"plan_models": brief.plan_models})
    synth = synthesized_plan(slice_name=slice_name, seed=brief.seed, mode=brief.mode)
    assert tuple(brief.metre) == synth.metre and list(brief.subject_key_path) == resolve_journey(
        home_key=brief.home_key, journey=list(synth.itinerary)), (
        f"{synth.where}: the piece is in {brief.metre} on {brief.subject_key_path}, but the "
        f"synthesis drew {synth.metre} on {synth.itinerary} in {brief.home_key}. A solo line's "
        f"metre and key path ARE the synthesis's (R10 S6.1, the determinism gate), so a brief that "
        f"states either routes around the Form; remove the key from the brief.")
    return composed_plan(slice_name=slice_name, seed=brief.seed, mode=brief.mode,
                         home_key=brief.home_key)
