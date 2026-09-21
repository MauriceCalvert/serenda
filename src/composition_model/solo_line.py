"""The `solo_line` Form: ONE sounding voice that carries its own harmony.

The texture of Bach's cello preludes, measured and designed in
`docs/Tier3_Design/cello_prelude.md` section 8: a line that states a chord per bar over a planned
bass and re-hears its own figure as the harmony turns underneath it. It is neither merged voices
nor a two-voice texture with a voice dropped -- section 2.10 measured that the figure never keeps
its slot-to-chord-member map across a re-fit, which is exactly what a voice would keep.

The Form is a technique, not a genre (M009): any solo melodic instrument can take it. The genre
file names its corpus slice (`plan_models:`, its models and its grammar) and its consort; this module
names neither.

STAGE: S4d of section 8.9 (sections 8.10-8.15, then 11-12). The PLAN is the drawn model's: one Bach piece per
composition (ruling R4), its metre (`pinned_metre`), its key itinerary as the key journey, one span
per phase split at the key changes, and the whole architecture carried on `FormalPlan.model_plan`.
The WALK is `solo_line_walk`: Bach's grammar conditioned on that architecture, the model's own devices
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
from composition_model.solo_line_cell_grammar import draw_habit, load_cell_grammar
from composition_model.solo_line_close import final_sonority
from composition_model.solo_line_weave import draw_weave
from composition_model.solo_line_plan import (SOLO_VOICE, drawn_model, model_bars, model_labels,
                                              model_metre, model_plan, plan_spans, walk_grid)
from composition_model.solo_line_quality import applied_dominants, load_applied
from composition_model.solo_line_seam import load_seams
from composition_model.solo_line_top import draw_top
from composition_model.solo_line_top_grammar import load_top_grammar
from composition_model.solo_line_trace import (bass_line, close_line, plan_lines, weave_line,
                                               spans_line, top_line)
from composition_model.solo_line_walk import draw_walk
from composition_model.solo_line_walk_grammar import load_walk_grammar
from composition_model.solo_line_clock import clock
from composition_model.solo_line_windows import apex_seat, grounds
from emission.emit import RawVoices, spell_and_emit
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.grid_harmony import slot_at
from theory.metre import bar_length, beat_length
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
        """The drawn model's metre: 1009's beat tiles need its 3/4 (section 8.4)."""
        return model_metre(model=drawn_model(slice_name=_models(merged), seed=seed, mode=mode))

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        """The drawn model's key itinerary, region by region (section 8.2). `scope` does not
        truncate it: the architecture is the model's whole (ruling R4)."""
        return model_labels(model=drawn_model(slice_name=_models(merged), seed=seed, mode=mode_key))

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        """No subject: a prelude spins a figure, it does not state a theme."""
        return None

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The drawn model's own length. Block lengths do not scale with the piece (5 / 4 / 17 bars
        against 42 / 63 / 88), so there is no measured basis for stretching an architecture."""
        return model_bars(model=_drawn(brief=brief))

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        return None

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> None:
        """The close is the model's own music (section 8.5), never an appended stamp."""
        return None

    def plan_spine(
        self, *, brief: ResolvedBrief, body_bars: int,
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
        on the grid that walk builds (S3d), the top anchors above them (S3e), and the LINE that stands on
        the one and reaches the other (S4d)."""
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
        cell = beat_length(metre=brief.metre)
        # The floor's CLOCK: which figure windows sound the bar's bass anchor, and which open on it.
        drawn = clock(grounds=grounds(plan=plan, grid=grid, bass=bass[:-1],
                                      bar_length=bar_length(metre=brief.metre)),
                      plan=plan, bass=bass[:-1],
                      per_bar=plan.figure.windows_per_bar(bar_length(metre=brief.metre)),
                      rng=content_rng)
        top = draw_top(plan=plan, grid=grid, bass=bass[:-1], bar_length=bar_length(metre=brief.metre),
                       grammar=load_top_grammar(slice_name=family), compass=compass,
                       apex_midi=apex_seat(apex=plan.apex, compass=compass), rng=content_rng)
        tracer.trace_decision(top_line(anchors=top, bass=bass))
        # The last bar is the model's own stated sonority (S8.5, S16), not a drawn figure, so the
        # surface covers every bar but that one.
        close = final_sonority(plan=plan, grid=grid, anchor=bass[-1],
                               bar_length=bar_length(metre=brief.metre))
        # S4e (S21): the surface is WOVEN -- the two strands PLACED at their own slots and the harmony
        # filling what is left -- rather than a cell drawn and the strands read off what it touched.
        # The piece states ONE principal figure and HOLDS it over stretches of `figure_hold_windows`
        # (#0513): a surface drawn afresh at every window wrote a different shape in every bar.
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


def _drawn(*, brief: ResolvedBrief) -> dict:
    """The one model this piece follows (ruling R4): the same draw the resolver made."""
    return drawn_model(slice_name=_models({"plan_models": brief.plan_models}), seed=brief.seed,
                       mode=brief.mode)


def _plan(*, brief: ResolvedBrief) -> ModelPlan:
    """The drawn model in the brief's key, on the key path and metre the resolver took from it."""
    return model_plan(model=_drawn(brief=brief), home_key=brief.home_key,
                      key_path=brief.subject_key_path, metre=brief.metre)

