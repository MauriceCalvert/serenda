"""The `solo_line` Form: ONE sounding voice that carries its own harmony.

The texture of Bach's cello preludes, measured and designed in
`docs/Tier3_Design/cello_prelude.md` section 8: a line that states a chord per bar over a planned
bass and re-hears its own figure as the harmony turns underneath it. It is neither merged voices
nor a two-voice texture with a voice dropped -- section 2.10 measured that the figure never keeps
its slot-to-chord-member map across a re-fit, which is exactly what a voice would keep.

The Form is a technique, not a genre (M009): any solo melodic instrument can take it. The genre
file names the slice its engine plans from (`plan_models:` -- the passage engine's authored frame and passage
rules), the slice its harmonic walk follows
(`walk_grammar:`, which may be another family's), its LINE ENGINE (`line_engine:`) and its consort; this
module names none of them, and every genre on the roster that takes the Form names its own.

**The Form DISPATCHES; an engine plans.** How a piece's line is planned and drawn belongs to the
engine the genre names (`solo_line_engines`, registry dispatch on `line_engine:`,
`docs/Tier3_Design/violin_prelude.md` S11.7): the metre and key itinerary at resolve time, the length,
the spine and the spans. Both preludes take `passage` (`solo_line_passage_engine`), which plans a frame of
held passages and gestures from its slice's rule files (S11; `docs/Tier3_Design/cello_prelude_passage.md` S5.1).
What stays here is what every engine shares: a solo line states no
subject and needs no exordium, and its render only emits the line the plan drew. Nothing here appends
a stamped close: like the canon Form, this model states its own final music (section 8.5) and returns
no cadence request.
"""
from __future__ import annotations
from common.domain_register import RegisterFrame

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.domain import (CadenceSpec, DramaturgicArc, FormalPlan, GeneratedSubjectPair, Note,
                           ResolvedBrief, Scoring)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.solo_line_engines import line_engine
from composition_model.solo_line_walk_grid import SOLO_VOICE
from emission.emit import RawVoices, spell_and_emit
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

_INERT_SUBJECT_BARS = 1
_INERT_INVERSION = 7


class SoloLineModel(CompositionModel):
    name = "solo_line"

    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
        # A solo line states no subject, so every knob here is inert and exists only to keep the
        # shared ResolvedBrief typed -- the same defaults the other non-imitative Forms supply.
        # lawcheck: L029 inert subject geometry -- a Form with no subject reads no knob here
        return ModelKnobs(
            subject_length_bars=_INERT_SUBJECT_BARS,
            # One entry even at a single voice: the planner reads `inversion_distances[0]` on every
            # path (formal_planner.plan), and the value is inert here -- there is nothing to invert.
            inversion_distances=[_INERT_INVERSION] * max(1, thematic_voices - 1),
            stretto="none",  # lawcheck: L029 inert -- no exposition to place
            opening_degree=1,  # lawcheck: L029 inert -- this Form states no subject to open with
            archetype_bias=["scalar"],  # lawcheck: L029 inert -- the figure is not biased here
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int] | None:
        """The metre the genre's line engine pins (the passage engine's: its drawn frame's)."""
        return line_engine(name=merged.get("line_engine")).pinned_metre(merged=merged, seed=seed, mode=mode)

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        """The key itinerary the genre's line engine plans, region by region (the passage engine's: its
        drawn frame's)."""
        return line_engine(name=merged.get("line_engine")).journey_labels(
            merged=merged, mode_key=mode_key, tonic=tonic, dominant_label=dominant_label,
            answer_interval=answer_interval, seed=seed, scope=scope)

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        """No subject: a prelude spins a figure, it does not state a theme."""
        return None

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The piece's length, as the genre's line engine plans it."""
        return line_engine(name=brief.line_engine).body_bars(brief=brief)

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        return None

    def final_frame_authentic(self) -> bool:
        """False: the solo line draws no retrieved final (its close is its own music, below)."""
        return False

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> None:
        """The close is the model's own music (section 8.5), never an appended stamp."""
        return None

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        """The key journey and the cadences, as the genre's line engine plans them."""
        return line_engine(name=brief.line_engine).plan_spine(
            brief=brief, pair=pair, body_bars=body_bars, jitter_rng=jitter_rng, arc=arc, scoring=scoring,
            metre=metre, templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, tracer=tracer)

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        """The spans and the whole planned line, as the genre's line engine draws them."""
        return line_engine(name=brief.line_engine).build_spans(
            brief=brief, pair=pair, scoring=scoring, arc=arc, cadences=cadences,
            key_journey=key_journey, total_bars=total_bars, content_rng=content_rng, tracer=tracer)

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        """The planned line, emitted (S8.14): the plan drew every note, so nothing is decided here (A005)."""
        assert plan.line, f"{self.name}: the plan carries no line; `build_spans` draws it before the render"
        raw: RawVoices = {SOLO_VOICE: [(n.onset, n.duration, n.midi, n.degree) for n in plan.line]}
        # A double stop's second note rides the grip channel, struck with its line note (none on a line with no stop).
        grips: RawVoices = {SOLO_VOICE: [(n.onset, n.duration, n.midi, n.degree) for n in plan.line_grips]}
        notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=plan.harmonic_grid,
                                           grips=grips if plan.line_grips else None)
        # Every note carries the key its degree was read in, stamped off the SAME slot the line was
        # planned against (#0179): the speller reads it and never re-derives a key.
        return [
            replace(n, local_key=slot_at(
                grid=plan.harmonic_grid, onset=(n.onset // bar_length) * bar_length).local_key)
            for n in notes
        ]
