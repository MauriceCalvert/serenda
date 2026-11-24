# Duration convention: whole-note units.

"""The `canon_engine` Form (design section 5, Stage 2) -- the general canon engine, a SIBLING
of the shipped `canon` Form through the migration (both compose, so the operator ranks the
engine by ear). One generator is composed by the cell solver so its images are gate-clean;
the derived voices are minted from it. Thin: the engine lives in `canon.canon_engine` and the
solver in `canon.canon_*`.

The pair is SOLVED ONCE, at plan time (`build_spans`), because the harmonic grid is INFERRED from
the notes it sounds (canon_engine.md R-5, canon_breathing_solution.md Stage B) and so cannot exist
before them. The solution rides the plan (`FormalPlan.canon`) and the render mints from it, so a
render-time re-solve can no longer disagree with the grid the plan was built on.
"""

import random
from common.domain_register import RegisterFrame
from fractions import Fraction
from pathlib import Path

from composition_model.base import PlanSpans
from composition_model.imitative import ImitativeModel
from common.constants import SEED_FORM_JITTER_SALT
from common.domain import (
    CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan, GeneratedSubjectPair, HarmonicGrid,
    Note, ResolvedBrief, Scoring,
)
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import allocate_key_bars, arrival_count
from planner.key_planner_arrival_jitter import JourneyBounds, MIN_KEY_AREA_BARS, minimum_total_bars
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

from canon.canon_bass import solve_free_voice
from canon.canon_engine import body_bars_for, draw_engine_pair, solve_pair, subject_line
from canon.canon_grid_infer import infer_grid, inferred_unit_length
from canon.canon_invariant import derivation_breaches
from canon.canon_harmonic_coverage import trace_harmonic_coverage
from canon.canon_map import planned_crossing_pairs
from canon.canon_schedule import key_spans
from canon.canon_solution import CanonSolution
from weave.weave_note import to_notes

_OCTAVE: int = 12


def _reported_progression(
    *, grid: HarmonicGrid, key: str, bars: int, bl: Fraction,
) -> tuple[int, ...]:
    """One root degree per body bar, READ OFF the grid the piece was planned against.

    `FigurationSpec.progression` is the model-supplied through-composed harmony -- what the span
    REPORTS it is playing. Under an inferred grid the declared `ground:` no longer describes the
    piece at all (the pair follows its own harmony, the bass follows the grid), so reporting it
    would state something the music contradicts. The bar's first slot is its root, which is the same
    reading `harmonic_planner_lines._figuration_bar_proto` takes of a declared progression."""
    scale: tuple[int, ...] = natural_scale_pcs(key=key)
    out: list[int] = []
    for bar in range(bars):
        root_pc: int = slot_at(grid=grid, onset=bar * bl).root_pc % _OCTAVE
        assert root_pc in scale, (
            f"the grid's slot at bar {bar + 1} is rooted on pitch class {root_pc}, not a natural "
            f"degree of {key!r}; a figuration span reports DEGREES, so a borrowed root cannot be "
            f"reported here -- it belongs in the slot's own declaration")
        out.append(scale.index(root_pc) + 1)
    return tuple(out)


def _canon_journey_bounds(brief: ResolvedBrief) -> JourneyBounds:
    """Leave time for a subject and its delayed answer in the middle key."""
    if brief.canon_spec is None or brief.canon_spec.key_plan != "journey":
        return JourneyBounds()
    return JourneyBounds(area_extra_bars={1: brief.subject_length_bars},
                         first_arrival_min_bar=MIN_KEY_AREA_BARS + 1)


def _aligned_key_journey(brief, body_bars: int) -> list[tuple[int, str]]:
    """The harmonic-grid key journey (base `plan_spine`'s `allocate_key_bars`), REPRODUCED so the
    engine's per-span minting keys are the grid's own -- a station's accidental is diatonic to the
    chord the grid declares there, warranted not unwarranted. Deterministic (the same seed-salted
    jitter `formal_planner` seeds), so the draw and the render agree. A single-key path merges to one
    arrival (byte-unchanged for the octave / single plan)."""
    return allocate_key_bars(
        keys=brief.subject_key_path, total_bars=body_bars,
        jitter_rng=random.Random(brief.seed + SEED_FORM_JITTER_SALT),
        **_canon_journey_bounds(brief))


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

    def journey_bounds(self, *, brief, pair: GeneratedSubjectPair | None) -> JourneyBounds:
        """Use the key-area timing, independent of woven exhibition devices."""
        return _canon_journey_bounds(brief)

    def align_journey(
        self, *, key_journey: list[tuple[int, str]], pair: GeneratedSubjectPair | None,
        voice_count: int, cadences: list[CadenceSpec],
    ) -> list[tuple[int, str]]:
        return key_journey

    def body_bars(self, *, brief) -> int:
        assert brief.canon_spec is not None, "canon_engine genre declares no canon: spec"
        minimum = minimum_total_bars(arrivals=arrival_count(keys=brief.subject_key_path),
                                    **_canon_journey_bounds(brief))
        return max(minimum, brief.schedule_bars or body_bars_for(brief=brief, spec=brief.canon_spec))

    def final_frame_authentic(self) -> bool:
        """False: the canons are closed (operator 2026-09-14), and the 2026-09-29 ruling scoped the
        authentic-frame gate to the invention and the duetto; a canon's close is drawn as before."""
        return False

    def generate_pair(
        self, *, brief, tracer: Tracer, subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        assert brief.canon_spec is not None, "canon_engine genre declares no canon: spec"
        bl: Fraction = bar_length(metre=brief.metre)
        body_bars: int = self.body_bars(brief=brief)
        return draw_engine_pair(
            brief=brief, subject_source=subject_source, spec=brief.canon_spec,
            key_journey=_aligned_key_journey(brief, body_bars),
            body_end=body_bars * bl, bar_length_=bl, tracer=tracer)

    def build_spans(
        self, *, brief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        """Rehearse the canon ONCE and build the harmonic grid from what it sounds.

        The order is forced: an `inferred` grid is read off the solved pair, so the solve must
        precede the grid, and both must precede the free bass that harmonises it. The solution is
        returned on the spans so the render mints from it rather than re-solving (spec section 17).
        """
        assert brief.canon_spec is not None and pair is not None, (
            "canon_engine needs a spec and a drawn pair to plan its spans")
        spec = brief.canon_spec
        bl: Fraction = bar_length(metre=brief.metre)
        body_span: int = total_bars - (cadences[-1].bars if cadences else 0)
        body_end: Fraction = body_span * bl
        sol = solve_pair(
            brief=brief, pair=pair, spec=spec,
            key_journey=key_journey, bar_length_=bl, body_end=body_end, tracer=tracer)
        grid = self._grid(
            brief=brief, spec=spec, sol=sol, cadences=cadences, key_journey=key_journey,
            body_end=body_end, total_bars=total_bars, bl=bl, tracer=tracer)
        figs = [FigurationSpec(
            start_bar=1, bars=body_span, from_key=brief.home_key,
            progression=_reported_progression(
                grid=grid, key=brief.home_key, bars=body_span, bl=bl))]
        return PlanSpans(
            entries=[], episodes=[], figurations=figs, harmonic_grid=grid, canon=sol,
            # The preset's declaration reaching the checker (#0356). It used to die at load, where
            # it only ever licensed the shared-body SEATING; a crossing the preset planned must be
            # declared where the crossing is JUDGED as well. `image_pairs` excludes the free bass,
            # which is composed against the pair, so its crossing with a strict voice still reports.
            crossing_exempt_pairs=planned_crossing_pairs(spec=spec),
        )

    def _grid(
        self, *, brief, spec, sol: CanonSolution, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], body_end: Fraction, total_bars: int, bl: Fraction,
        tracer: Tracer,
    ) -> HarmonicGrid:
        """The piece's ONE harmonic grid: inferred from the solved pair (R-5), or -- for a preset
        that still declares `harmonic_grid: ground` -- the declared ground as a report grid."""
        if spec.harmonic_grid != "inferred":
            ground = brief.ground_degrees
            bars: int = int(body_end / bl)  # lawcheck: L028 a time span over a bar length -- how many bars tile the body, a same-unit coordinate conversion (the reading canon_grid_infer already declares)
            reps = (bars + len(ground) - 1) // len(ground)
            figs = [FigurationSpec(
                start_bar=1, bars=bars, from_key=brief.home_key,
                progression=tuple((ground * reps)[:bars]))]
            return plan_harmonic_grid(
                key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
                total_bars=total_bars, metre=brief.metre, figurations=figs, tracer=tracer)
        return infer_grid(
            placed=list(sol.placed), key=brief.home_key,
            unit=inferred_unit_length(name=spec.inferred_unit, metre=brief.metre),
            metre=brief.metre, body_end=body_end, cadences=cadences, total=total_bars * bl,
            stations=tuple(((bar - 1) * bl, key) for bar, key in key_journey),
            cadential_stations=not any(v.map.inversion for v in spec.voices if v.kind == "image"))

    def render_model_body(
        self, *, brief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        assert brief.canon_spec is not None and pair is not None, "canon_engine needs a spec and pair"
        spec = brief.canon_spec
        body_end: Fraction = plan.body_bars * bar_length
        key_journey = _aligned_key_journey(brief, plan.body_bars)
        # The canon was SOLVED at plan time (the inferred grid is read off its notes), so the render
        # mints from that one solution -- it never re-solves, and cannot disagree with the grid.
        sol = plan.canon
        assert isinstance(sol, CanonSolution), (
            f"the plan carries no solved canon ({sol!r}); `build_spans` rehearses the pair once and "
            f"stores it, because the harmonic grid is inferred from the notes it sounds")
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
            placed += solve_free_voice(
                pair_placed=list(sol.placed), subject=subject_line(pair),
                grid=plan.harmonic_grid, key=brief.home_key,
                metre=brief.metre, bar_length=bar_length, body_end=body_end, seed=brief.seed,
                bass_band=scoring.voice_compass()[free[0]], bass_voice=free[0],
                enter_bar=max(image_delay_bars) + 1, tracer=tracer,
                complementary=not any(v.map.inversion for v in spec.voices if v.kind == "image"))
        notes = to_notes(placed, brief.home_key)
        if free:
            trace_harmonic_coverage(notes=notes, grid=plan.harmonic_grid, tracer=tracer, bass_voice=free[0])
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
