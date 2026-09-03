# Duration convention: whole-note units.

"""The `canon_engine` Form (design section 5, Stage 2) -- the general canon engine, a SIBLING
of the shipped `canon` Form through the migration (both compose, so the operator ranks the
engine by ear). One generator is composed by the cell solver so its images are gate-clean;
the derived voices are minted from it. Thin: the engine lives in `canon.canon_engine` and the
solver in `canon.canon_*`.

Stage 2: one generator, delay-only maps, a single key, no free voice, the unified appended
close (built by the base spine, rendered by the driver). Register frame and inferred grid
are later stages; the harmonic grid here is the declared ground (a report grid -- the solver
gates on voice-leading, not chords).
"""

import random
from fractions import Fraction
from pathlib import Path

from composition_model.base import PlanSpans
from composition_model.imitative import ImitativeModel
from common.constants import SEED_FORM_JITTER_SALT
from common.domain import (
    CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan, GeneratedSubjectPair, Note, Scoring,
)
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import allocate_key_bars
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

from canon.canon_bass import solve_free_bass
from canon.canon_engine import body_bars_for, draw_engine_pair, solve_pair, subject_line
from canon.canon_invariant import derivation_breaches
from canon.canon_schedule import key_spans
from weave.weave_note import to_notes


def _aligned_key_journey(brief, body_bars: int) -> list[tuple[int, str]]:
    """The harmonic-grid key journey (base `plan_spine`'s `allocate_key_bars`), REPRODUCED so the
    engine's per-span minting keys are the grid's own -- a station's accidental is diatonic to the
    chord the grid declares there, warranted not unwarranted. Deterministic (the same seed-salted
    jitter `formal_planner` seeds), so the draw and the render agree. A single-key path merges to one
    arrival (byte-unchanged for the octave / single plan)."""
    return allocate_key_bars(
        keys=brief.subject_key_path, total_bars=body_bars,
        jitter_rng=random.Random(brief.seed + SEED_FORM_JITTER_SALT))


class CanonEngineModel(ImitativeModel):
    name = "canon_engine"
    min_voice_overlap_semitones = 0

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        canon: dict = merged.get("canon") or {}
        if canon.get("key_plan") != "journey":
            return [tonic]                   # a single key: the octave pair cannot modulate (R-5)
        # key_plan: journey (the non-octave TONAL pair, design section 11.3): a 3-part arch --
        # establish the tonic, excurse to the genre's mined development key (V major / III minor),
        # return home. Both image voices re-key each span together, so the vertical between them is
        # preserved (self-consonance-safe); the follower's lag makes the station SEAM a real
        # cross-key vertical, which the window gate composes around.
        excursion: list[str] = merged.get("development_journey_" + mode_key) or [dominant_label]
        return [tonic, *excursion, tonic]

    def align_journey(
        self, *, key_journey: list[tuple[int, str]], pair: GeneratedSubjectPair | None,
        voice_count: int, cadences: list[CadenceSpec],
    ) -> list[tuple[int, str]]:
        return key_journey

    def body_bars(self, *, brief) -> int:
        assert brief.canon_spec is not None, "canon_engine genre declares no canon: spec"
        return body_bars_for(brief=brief, spec=brief.canon_spec)

    def generate_pair(
        self, *, brief, tracer: Tracer, subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        assert brief.canon_spec is not None, "canon_engine genre declares no canon: spec"
        bl: Fraction = bar_length(metre=brief.metre)
        body_bars: int = self.body_bars(brief=brief)
        return draw_engine_pair(
            brief=brief, subject_source=subject_source, spec=brief.canon_spec,
            key_journey=_aligned_key_journey(brief, body_bars),
            body_end=body_bars * bl, bar_length_=bl)

    def build_spans(
        self, *, brief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        # The body spans up to the first close bar; the appended cadence carries the close's
        # harmony. The figuration reports the declared ground; the engine's lines gate on
        # voice-leading, not on it.
        ground = brief.ground_degrees
        body_span: int = total_bars - (cadences[-1].bars if cadences else 0)
        reps = (body_span + len(ground) - 1) // len(ground)
        figs = [FigurationSpec(
            start_bar=1, bars=body_span, from_key=brief.home_key, lead_voice=0,
            progression=tuple((ground * reps)[:body_span]))]
        grid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figs, tracer=tracer)
        return PlanSpans(entries=[], episodes=[], figurations=figs, harmonic_grid=grid)

    def render_model_body(
        self, *, brief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        assert brief.canon_spec is not None and pair is not None, "canon_engine needs a spec and pair"
        spec = brief.canon_spec
        body_end: Fraction = plan.body_bars * bar_length
        key_journey = _aligned_key_journey(brief, plan.body_bars)
        sol = solve_pair(brief=brief, pair=pair, spec=spec, key_journey=key_journey,
                         bar_length_=bar_length, body_end=body_end)
        placed = list(sol.placed)
        # The free bass (accompanied canon, R-5): composed under the fixed pair by the episode
        # counterpoint solver, carrying the planned harmonic journey the octave pair cannot
        # (canon_bass). It is a FREE voice -- gate-checked, not derived -- so the strict
        # derivation invariant below (image voices only) is untouched.
        free = [v.voice for v in spec.voices if v.kind == "free"]
        if free:
            assert len(free) == 1, "Stage 4 composes exactly one free bass"
            image_delay_bars = [int(v.map.delay / bar_length)
                                for v in spec.voices if v.kind == "image"]
            placed += solve_free_bass(
                pair_placed=list(sol.placed), subject=subject_line(pair), key=brief.home_key,
                metre=brief.metre, bar_length=bar_length, body_end=body_end, seed=brief.seed,
                bass_band=scoring.voice_compass()[free[0]], bass_voice=free[0],
                enter_bar=max(image_delay_bars) + 1)
        notes = to_notes(placed, brief.home_key)
        # Re-derive per journey station: the same schedule the solve keyed by (built from the same
        # aligned key journey and body_end), so the invariant re-mints each span in its local key and
        # a mismatched seam fails LOUDLY here rather than shipping (design section 11.3).
        spans = key_spans(key_journey=key_journey, body_end=body_end, bar_length=bar_length)
        breaches = derivation_breaches(
            notes=notes, solution=sol, spec=spec, key=brief.home_key,
            bar_length=bar_length, body_end=body_end, spans=spans)
        assert not breaches, (
            f"the engine canon is not strict: {breaches[0].detail} (+{len(breaches) - 1} more); "
            f"the solver minted every image voice via canon_image, so a breach is a seam bug")
        tracer.trace_decision(
            f"canon_engine: solved {len(sol.generators['dux'].degrees)}-note generator, "
            f"{sol.nodes} nodes, {len(notes)} notes ({len(free)} free bass)")
        return notes
