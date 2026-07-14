"""The device-schedule composition_model (operator 2026-07-14).

The mined-grammar composer: a per-TYPE device grammar.yaml (full-empirical schedule) is
WALKED with the length knob R and the fidelity dial lambda into a device PLAN, which lays out
the piece's FORM -- a sequence of figuration sections, each device realised as its own texture.
ONE executor (this model); the TYPE is the loaded grammar (schedule_type on the brief). Replaces
the shelved BaroqueGrammarModel (hardcoded verb bodies); see
docs/Tier3_Design/grammar_yaml_schema.md.

This is A002 (one engine) + A003 (rules are data): the FORM is data (the mined schedule), the
realisation reuses the shared figure engine (render_figuration) + shared cadence -- no new
counterpoint core (that is roadmap item 2). generate_pair is None: the first-cut surface is the
proven figure-over-bass engine, not a stated subject (a spun mined cell is the next iteration).
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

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
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.grammar_deploy.subject_cell import generate_subject_cell
from device_schedule.grammar_load import ScheduleGrammar, load_schedule_grammar
from device_schedule.walk import walk_schedule
from figuration.figuration_renderer import render_figuration
from planner import key_journey_resolver
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from planner.progression_planner import plan_figuration_progression
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The mined per-type grammars (data-generation: analysis/extract_type_grammars.py).
_GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"

# The device ISA -> figure family (the executor's realisation binding, authored once per
# executor, NOT per genre -- see the schema honesty ledger). The SPIN devices spin the piece's
# INVARIANT mined cell (spun_gesture -- the recurring identity, "gestures not templates"); the
# others contrast with running scales. Avoids the shelved spun_dialogue surface.
_SPUN_FAMILY: str = "spun_gesture"
_DEVICE_FIGURE_FAMILY: dict[str, str] = {
    "D.sequence.down": _SPUN_FAMILY,   # spin the mined cell down the fifths
    "D.sequence.up":   _SPUN_FAMILY,
    "D.modulate":      _SPUN_FAMILY,
    "D.imitate":       _SPUN_FAMILY,
    "D.trade":         "scalar",       # running scales -- a contrasting texture
    "D.pedal":         "scalar",
    "D.solo":          "scalar",
}
# Per-device default span in bars (mined medians, rounded): length is EMERGENT = sum of these
# over the walked devices + the final cadence, so R (more devices) -> more bars.
_DEVICE_SPAN_BARS: dict[str, int] = {
    "D.sequence.down": 6, "D.sequence.up": 6, "D.modulate": 6, "D.imitate": 4,
    "D.trade": 4, "D.pedal": 3, "D.solo": 6,
}
_CADENCE_ALLOWANCE_BARS: int = 2
# Salt for the schedule RNG stream (A005: seed-derived, so resolve_total_bars and
# build_sections walk identically). Distinct from the planner's other salted streams.
_SCHEDULE_RNG_SALT: int = 0x5C4ED
# Salt for the mined-cell draw (a separate seed-derived stream so the walk and the cell do not
# consume the same RNG). A005: deterministic per seed.
_CELL_RNG_SALT: int = 0xCE11


class DeviceScheduleModel(CompositionModel):
    name = "device_schedule"

    # --- grammar + walk (shared by the length pre-pass and the section builder) ----------

    def _grammar(self, schedule_type: str) -> ScheduleGrammar:
        assert schedule_type, (
            "device_schedule model needs `schedule_type` on the brief (the prelude type: "
            f"one of {sorted(p.stem for p in _GRAMMARS_DIR.glob('*.yaml'))}); set it in the genre YAML"
        )
        return load_schedule_grammar(_GRAMMARS_DIR / f"{schedule_type}.yaml")

    def _plan_devices(self, brief: ResolvedBrief) -> list[str]:
        """Walk the schedule -> the device plan. Deterministic from the seed (A005), so the
        length pre-pass and the section builder get the identical plan."""
        grammar = self._grammar(brief.schedule_type)
        rng = random.Random(brief.seed + _SCHEDULE_RNG_SALT)
        return walk_schedule(
            grammar, rng=rng, r=brief.schedule_r,
            lam=brief.schedule_lambda, mold_piece=brief.schedule_mold,
        )

    @staticmethod
    def _body(devices: list[str]) -> list[str]:
        """The develop devices (everything but the terminal close); never empty."""
        body = [d for d in devices if d != "D.close"]
        return body or ["D.sequence.down"]

    # --- Seam 1: resolve (inert -- no subject geometry) ----------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        return ModelKnobs(
            subject_length_bars=1, inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none", archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None            # a prelude opens cold on figuration -- no exposition recipe

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # The piece TRAVELS (authentic fortspinnung + it stops repeated devices rendering
        # identically): a tonic-framed development route (the genre's development_journey_* or
        # the minimal I -> V -> I), distributed across the bars by allocate_key_bars. With
        # continuous_flow these are PASSING modulations (no interior cadence) to one final PAC.
        dev_journey: list[str] = merged.get(f"development_journey_{mode_key}", [dominant_label])
        dev_journey = key_journey_resolver.truncate_journey(journey=dev_journey, scope=scope)
        return [tonic] + dev_journey + [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    # --- Seam 3a: content (no stated subject on the first-cut figure surface) -------------

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2 (pre): length is EMERGENT from the walk ----------------------------------

    def resolve_total_bars(self, *, brief: ResolvedBrief, requested: int | None) -> int | None:
        body = self._body(self._plan_devices(brief))
        return sum(_DEVICE_SPAN_BARS[d] for d in body) + _CADENCE_ALLOWANCE_BARS

    # --- Seam 2b: sections (walk -> figuration spans) ------------------------------------

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        body = self._body(self._plan_devices(brief))
        cadence_bars: set[int] = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        free: list[int] = [b for b in range(1, total_bars + 1) if b not in cadence_bars]
        assert free, f"no non-cadence bars to fill (total_bars={total_bars}, cadences cover all)"
        placements = _tile(free_bars=free, devices=body)
        # Split each device block at key-journey boundaries so every span sounds in ONE local
        # key (and a device revisited in a new key no longer renders identically).
        figurations: list[FigurationSpec] = [
            _device_span(dev=dev, start_bar=s, bars=b, key=k)
            for (start, bars, dev) in placements
            for (k, s, b) in _split_by_key(start_bar=start, bars=bars, key_journey=key_journey)
        ]
        # Draw the piece's INVARIANT cell via the subject generator (LAW: search_kopfmotiv, never
        # choose_head) and thread it through every SPIN span -- the recurring identity spun down
        # the fifths. A005: seed-derived, deterministic.
        cell: GestureCell = generate_subject_cell(
            brief=brief, rng=random.Random(brief.seed + _CELL_RNG_SALT),
        )
        figurations = [
            replace(fg, spun_cell=cell) if fg.figure_family == _SPUN_FAMILY else fg
            for fg in figurations
        ]
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figurations, tracer=tracer,
        )
        return PlanSections(entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid)

    # --- Seam 3b: render (reuse the shared figure engine) --------------------------------

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            span_notes = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length, metre=brief.metre,
                harmonic_grid=plan.harmonic_grid, figure_family=family, tracer=tracer,
            )
            notes.extend(span_notes)
            tracer.trace_render_section(spec=fg, notes=span_notes, plan=plan)
        return notes


def _device_span(*, dev: str, start_bar: int, bars: int, key: str) -> FigurationSpec:
    """One device -> a figuration span carrying its device's figure family + a through-composed
    descending-fifths progression sized to the span."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=plan_figuration_progression(span_bars=bars),
        lead_role="soprano", figure_family=_DEVICE_FIGURE_FAMILY[dev],
    )


def _split_by_key(
    *, start_bar: int, bars: int, key_journey: list[tuple[int, str]],
) -> list[tuple[str, int, int]]:
    """Split a bar block into single-key runs -> (key, start_bar, bars), so no span straddles a
    key boundary."""
    out: list[tuple[str, int, int]] = []
    run_start = start_bar
    run_key = key_at_bar(key_journey=key_journey, bar=start_bar)
    for b in range(start_bar + 1, start_bar + bars):
        k = key_at_bar(key_journey=key_journey, bar=b)
        if k != run_key:
            out.append((run_key, run_start, b - run_start))
            run_start, run_key = b, k
    out.append((run_key, run_start, start_bar + bars - run_start))
    return out


def _tile(*, free_bars: list[int], devices: list[str]) -> list[tuple[int, int, str]]:
    """Tile the contiguous free bars across the devices, proportional to each device's default
    span (>=1 bar each). Returns (start_bar, bars, device) blocks in order."""
    n = len(free_bars)
    devices = devices[:n]                                   # defensive: never more blocks than bars
    weights = [_DEVICE_SPAN_BARS[d] for d in devices]
    total_w = sum(weights)
    counts = [max(1, round(n * w / total_w)) for w in weights]
    while sum(counts) > n:
        counts[counts.index(max(counts))] -= 1
    while sum(counts) < n:
        counts[counts.index(min(counts))] += 1
    out: list[tuple[int, int, str]] = []
    i = 0
    for dev, c in zip(devices, counts):
        block = free_bars[i:i + c]
        out.append((block[0], len(block), dev))
        i += c
    return out
