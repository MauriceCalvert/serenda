"""The `solo_line` Form: ONE sounding voice that carries its own harmony.

The texture of Bach's cello preludes, measured and designed in
`docs/Tier3_Design/cello_prelude.md` section 8: a line that states a chord per bar over a planned
bass and re-hears its own figure as the harmony turns underneath it. It is neither merged voices
nor a two-voice texture with a voice dropped -- section 2.10 measured that the figure never keeps
its slot-to-chord-member map across a re-fit, which is exactly what a voice would keep.

The Form is a technique, not a genre (M009): any solo melodic instrument can take it. The genre
file names its model directory (`plan_models:`) and its consort; this module names neither.

STAGE: S1 of section 8.9. The plan is real at the level the stage needs -- one model prelude drawn
per piece (ruling R4), its bar count, and a degree walk drawn from the promoted grammar (R7) -- and
the FIGURE is a skeleton (`solo_line_body.bar_figure`). S2 takes the phases, keys, pedals and close
from the model file; S3 the full walk; S4 the real line. Nothing here appends a stamped close: like
the canon Form, this model states its own final music (section 8.5) and returns no cadence request.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.domain import (CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan,
                           GeneratedSubjectPair, HarmonicGrid, HarmonicSlot, Note, ResolvedBrief,
                           Scoring)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.solo_line_body import (bar_figure, bar_onsets, draw_model_plan, model_bars,
                                              walk_degrees)
from emission.emit import RawVoices, spell_and_emit
from planner.harmonic_planner import plan_harmonic_grid
from register.skeleton import key_pos_midi
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

_SOLO_VOICE = 0
_MODEL_RNG_SALT = 8101          # this Form's own stream, so the model draw is stable per seed
_DEGREES_IN_SCALE = 7
_PITCH_CLASSES = 12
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

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        """One home key at S1. The model file's key itinerary (section 2.3) lands at S2."""
        return [tonic]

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
        return model_bars(plan=self._model_plan(brief=brief))

    def _model_plan(self, *, brief: ResolvedBrief) -> dict:
        """The one model prelude this piece follows (ruling R4), drawn from the genre's own
        directory. Seeded off the piece seed, so every call in a run draws the same plan."""
        assert brief.plan_models, (
            "a solo line needs `plan_models:` in its genre file, naming the directory under "
            "data/models/ whose model plans it may follow (M010: the code never names a genre)")
        return draw_model_plan(
            slice_name=brief.plan_models, rng=random.Random(brief.seed + _MODEL_RNG_SALT),
        )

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
        return [(1, brief.home_key)], []

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        spec = FigurationSpec(
            start_bar=1, bars=total_bars, from_key=brief.home_key, lead_voice=_SOLO_VOICE,
            progression=walk_degrees(bars=total_bars, rng=content_rng),
        )
        grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=[spec], tracer=tracer,
        )
        return PlanSpans(entries=[], episodes=[], figurations=[spec], harmonic_grid=grid)

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        low, high = scoring.voice_compass()[_SOLO_VOICE]
        per_bar = brief.metre[0]
        middle = (low + high) // 2
        raw: RawVoices = {_SOLO_VOICE: []}
        last: int = low
        for bar in range(1, plan.total_bars + 1):
            slot = slot_at(grid=plan.harmonic_grid, onset=(bar - 1) * bar_length)
            figure = bar_figure(
                degree=_degree_of(slot=slot), key=slot.local_key,
                notes_per_bar=per_bar, rising=last < middle, low=low, high=high,
            )
            last = figure[-1][0]        # where the bar left the line: high bars pull down (S2.12)
            onsets = bar_onsets(bar=bar, bar_length=bar_length, notes_per_bar=per_bar)
            raw[_SOLO_VOICE].extend(
                # lawcheck: L028 a bar divided by the notes in it IS their duration, one unit
                (onset, bar_length / per_bar, midi, degree)
                for onset, (midi, degree) in zip(onsets, figure)
            )
        notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=plan.harmonic_grid)
        # Every note carries the key its degree was read in, stamped off the SAME slot the figure
        # read (#0179): the speller reads it and never re-derives a key.
        return [
            replace(n, local_key=slot_at(
                grid=plan.harmonic_grid, onset=(n.onset // bar_length) * bar_length).local_key)
            for n in notes
        ]


def _degree_of(*, slot: HarmonicSlot) -> int:
    """The slot's root as a diatonic degree of its own local key (1-7)."""
    to_midi = key_pos_midi(slot.local_key)
    for degree in range(1, _DEGREES_IN_SCALE + 1):
        if to_midi(degree - 1) % _PITCH_CLASSES == slot.root_pc % _PITCH_CLASSES:
            return degree
    assert False, (
        f"the grid's root pitch class {slot.root_pc} is not diatonic in {slot.local_key!r} "
        f"(bar starting {slot.start}); a solo line's walk states only diatonic roots at S1")
