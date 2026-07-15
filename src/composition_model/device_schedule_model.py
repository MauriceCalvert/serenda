"""The device-schedule composition_model (operator 2026-07-14; VM rework 2026-07-15).

The mined-grammar composer: a per-TYPE device grammar.yaml (full-empirical schedule) is WALKED
with the length knob R and the fidelity dial lambda into a device PLAN (the FORM). The shared
verb/device/rule VOCABULARY lives in ONE data file (base_recipes.yaml) and drives a three-ISA VM
(verb_isa / device_isa / device_rules): each device is EXPANDED through its policy into figuration
spans, so the executor is data-driven (A002 one engine, A003 rules-are-data, A008 pure core), not
a hardcoded if-ladder. Each device leaves a signature recoverable from the notes (the round-trip
gate, device_schedule_roundtrip_test.py):

  sequence.down/up : SPIN the invariant cell down/up the fifths (a descending/ascending rosalia)
  trade            : CARRIER-SWAP -- the figure hands between the voices (alternating lead_role)
  pedal            : a real HELD pedal degree (bass sustains while the upper arpeggiates)
  solo             : a SINGLE unaccompanied voice (the bass is tacet)
  modulate         : a real KEY CHANGE (the schedule-driven key journey steps here)
  close            : the final cadence (shared cadence planner)

ONE executor (this model); the TYPE is the loaded schedule grammar. The run explains itself in a
single indented .trace tree (plan_tree). See docs/Tier3_Design/device_schedule_executor.md.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction
from pathlib import Path

import tracer as _tracer                          # module: the live TRACE_ENABLED flag (PEP 562)
from common.constants import CADENCE_TELL_TRILL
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
from device_schedule import plan_tree
from device_schedule.device_isa import realise_device
from device_schedule.grammar_load import ScheduleGrammar, load_schedule_grammar
from device_schedule.grammar_recipes import load_recipes
from device_schedule.recipe_types import Recipes
from device_schedule.walk import walk_schedule
from figuration.figuration_renderer import render_figuration
from planner.cadence_planner import plan_cadences
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant, key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The mined per-type grammars (data-generation: analysis/extract_type_grammars.py).
_GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"

# The floor on emergent length: matches the device_schedule form geometry. A very short walk (a
# cadential miniature at low R) pads up to this so cadence planning has room. R (via span_bars) is
# the sole length source above this floor (S1.2).
_MIN_TOTAL_BARS: int = 8
_SCHEDULE_RNG_SALT: int = 0x5C4ED   # the walk stream (A005: seed-derived, replicated by plan_spine)
_CELL_RNG_SALT: int = 0xCE11        # the mined-cell stream (separate so the walk and cell don't collide)

# The soft PLAGAL TAG (operator ear 2026-07-15: "a subtle, unusual ending instead of a classic
# PAC"). After the final V->I arrival, a gentle IV->I "amen" -- two chordal bars, appended by the
# model past the shared cadence (which has no plagal type). The cadential-trill tell is dropped so
# the arrival is clean and the tag is the ending gesture.
_PLAGAL_TAG_BARS: int = 2
_PLAGAL_TAG_FAMILY: str = "chordal"           # block chords -- an amen, not a busy spin
_PLAGAL_PROGRESSION: tuple[int, ...] = (4, 1)  # IV then I (degrees of the home key)

# The opening HEAD INTRO (operator ear 2026-07-15: "diving in with the full descending sequence is
# too abrupt; how about 1 bar of crotchets C5 B4 A4 G4"). A model-authored bar prepended BEFORE the
# walk's devices -- the symmetric partner of the plagal tag -- announcing the descending gesture in
# plain crotchets over a held tonic, then the spin engages. NOT a mined device (kept out of the
# device vocabulary AND the round-trip, exactly as the plagal tag is), so bar 1 is reserved from the
# tiling and never enters a recovered section.
_INTRO_BARS: int = 1
_INTRO_FAMILY: str = "head_descent"     # a descending crotchet tetrachord (figuration_head_descent)

# The shared device recipes, loaded once (S2: not per type). A module cache -- the file is read a
# single time across every compose in the process.
_RECIPES_CACHE: "Recipes | None" = None


def _recipes() -> Recipes:
    global _RECIPES_CACHE
    if _RECIPES_CACHE is None:
        _RECIPES_CACHE = load_recipes()
    return _RECIPES_CACHE


class DeviceScheduleModel(CompositionModel):
    name = "device_schedule"

    # --- grammar + walk + tiling (shared by plan_spine, resolve_total_bars, build_sections) ---

    def _grammar(self, schedule_type: str) -> ScheduleGrammar:
        assert schedule_type, (
            "device_schedule model needs `schedule_type` on the brief (the prelude type: "
            f"one of {sorted(p.stem for p in _GRAMMARS_DIR.glob('*.yaml'))}); set it in the genre YAML"
        )
        return load_schedule_grammar(_GRAMMARS_DIR / f"{schedule_type}.yaml")

    def _plan_devices(self, brief: ResolvedBrief) -> list[str]:
        """Walk the schedule -> the device plan (incl the terminal D.close). Deterministic from
        the seed (A005), so plan_spine, resolve_total_bars and build_sections get the same plan."""
        grammar = self._grammar(brief.schedule_type)
        rng = random.Random(brief.seed + _SCHEDULE_RNG_SALT)
        return walk_schedule(
            grammar, rng=rng, r=brief.schedule_r,
            lam=brief.schedule_lambda, mold_piece=brief.schedule_mold,
        )

    @staticmethod
    def _body(devices: list[str]) -> list[str]:
        body = [d for d in devices if d != "D.close"]
        return body or ["D.sequence.down"]

    def _tiled_blocks(
        self, brief: ResolvedBrief, total_bars: int, cadence_bars: set[int],
    ) -> list[tuple[int, int, str]]:
        """(start_bar, bars, device) blocks over the bars that are neither cadence, plagal-tag nor
        opening-head. Same call in plan_spine and build_sections so the key journey and the spans
        stay in lock-step (A005). The first ``_INTRO_BARS`` bars are reserved for the opening head
        and the last ``_PLAGAL_TAG_BARS`` for the plagal amen -- both model-authored framing, not
        tiled devices, so neither enters a recovered section (round-trip stays green)."""
        body = self._body(self._plan_devices(brief))
        reserved = cadence_bars | _tag_bars(total_bars) | _intro_bars()
        free = [b for b in range(1, total_bars + 1) if b not in reserved]
        return _tile(free_bars=free, devices=body)

    # --- Seam 1: resolve (inert -- no subject geometry) ----------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        return ModelKnobs(
            subject_length_bars=1, inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none", archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # Inert placeholder: plan_spine owns the real (schedule-driven) key journey. Kept
        # single-key so brief.subject_key_path is well-formed for any incidental consumer.
        return [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    # --- Seam 3a: content (no stated subject pair; the cell is drawn in build_sections) --

    def generate_pair(self, *, brief: ResolvedBrief, tracer: Tracer) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2 (pre): length is EMERGENT from the walk (S1.2: R is the sole length knob) ---

    def resolve_total_bars(self, *, brief: ResolvedBrief, requested: int | None) -> int | None:
        chain = self._plan_devices(brief)                # the R-driven walk, INCLUDING D.close
        # length = Sigma span_bars over the walked chain (data) + the opening head (1 bar) + the
        # soft plagal tag (2 bars) -- the two model-authored framing bars around the walked body.
        total = sum(_recipes().span_bars(dev) for dev in chain) + _PLAGAL_TAG_BARS + _INTRO_BARS
        return max(_MIN_TOTAL_BARS + _PLAGAL_TAG_BARS + _INTRO_BARS, total)   # floor guards R->0

    # --- Seam 2a: spine (schedule-driven key journey) ------------------------------------

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int, jitter_rng: "RngSource | None",
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path,
        inversion_interval: int, cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        home: str = brief.home_key
        # continuous_flow -> only the FINAL cadence, in the home key regardless of the interior
        # journey, so a home-anchored provisional journey suffices to place it. The V->I arrival
        # lands ``_PLAGAL_TAG_BARS`` before the end, leaving room for the plagal amen (build_sections);
        # the cadential trill is dropped so the arrival is clean and the tag is the ending gesture.
        arrival_bar: int = total_bars - _PLAGAL_TAG_BARS
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=[(1, home)], arc=arc, total_bars=arrival_bar, metre=metre, scoring=scoring,
            templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, continuous=brief.continuous_flow, tracer=tracer,
        )
        cadences = [_drop_trill(c) for c in cadences]
        cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        blocks = self._tiled_blocks(brief, total_bars, cadence_bars)
        journey = _key_journey(blocks=blocks, home=home, cadences=cadences)
        return journey, cadences

    # --- Seam 2b: sections (walk -> per-device figuration spans, expanded by the device ISA) ---

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        blocks = self._tiled_blocks(brief, total_bars, cadence_bars)
        cell: GestureCell = generate_subject_cell(
            brief=brief, rng=random.Random(brief.seed + _CELL_RNG_SALT),
        )
        cursor = [0]                                   # continuous descending-fifths phase
        figurations: list[FigurationSpec] = [_head_intro_spec(home=brief.home_key)]
        for start, bars, dev in blocks:
            key = key_at_bar(key_journey=key_journey, bar=start)
            figurations.extend(realise_device(
                recipe=_recipes().device(dev), start_bar=start, bars=bars, key=key,
                cell=cell, cursor=cursor,
            ))
        figurations.append(_plagal_tag_spec(total_bars=total_bars, home=brief.home_key))
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figurations, tracer=tracer,
        )
        return PlanSections(entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid)

    # --- Seam 3b: render (shared figure engine; solo drops the bass voice; emit the trace tree) ---

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        solo_bars = self._solo_bars(brief, plan)
        notes: list[Note] = []
        counts: dict[int, tuple[int, ...]] = {}
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            span_notes = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length, metre=brief.metre,
                harmonic_grid=plan.harmonic_grid, figure_family=family, tracer=tracer,
            )
            if fg.start_bar in solo_bars:              # a solo device: drop the bass voice
                span_notes = [n for n in span_notes if n.voice == 0]
            notes.extend(span_notes)
            counts[fg.start_bar] = _voice_counts(span_notes, plan.voice_count)
            tracer.trace_render_section(spec=fg, notes=span_notes, plan=plan)
        if _tracer.TRACE_ENABLED:                      # build the tree only when tracing (S13)
            self._emit_plan_tree(
                brief=brief, plan=plan, counts=counts, bar_length=bar_length, tracer=tracer,
            )
        return notes

    def _emit_plan_tree(
        self, *, brief: ResolvedBrief, plan: FormalPlan, counts: dict[int, tuple[int, ...]],
        bar_length: Fraction, tracer: Tracer,
    ) -> None:
        """Build the single indented .trace tree from the frozen plan + the render tally and hand
        it to the tracer (S8/S13). Pure re-derivation of the walk/blocks/journey, as _solo_bars."""
        grammar = self._grammar(brief.schedule_type)
        total_bars = _piece_total_bars(plan)
        cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        blocks = self._tiled_blocks(brief, total_bars, cadence_bars)
        journey = _key_journey(blocks=blocks, home=brief.home_key, cadences=plan.cadences)
        r_eff: float = grammar.r_default if brief.schedule_r is None else brief.schedule_r
        inputs = plan_tree.TreeInputs(
            brief=brief, recipes=_recipes(), total_bars=total_bars,
            n_pieces=len(grammar.members), r_effective=r_eff,
            chain=tuple(self._plan_devices(brief)), blocks=tuple(blocks),
            figurations=tuple(plan.figurations), key_journey=tuple(journey),
            harmonic_grid=plan.harmonic_grid,
            cadence=max(plan.cadences, key=lambda c: c.bar), counts=counts,
            voice_count=plan.voice_count, bar_length=bar_length,
        )
        tracer.trace_tree(root=plan_tree.build_plan_tree(inputs=inputs))

    def _solo_bars(self, brief: ResolvedBrief, plan: FormalPlan) -> set[int]:
        """The bars belonging to D.solo blocks (re-derived deterministically), so render_body
        can drop the bass voice there -- a single unaccompanied line."""
        cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        total_bars = _piece_total_bars(plan)
        blocks = self._tiled_blocks(brief, total_bars, cadence_bars)
        return {b for start, bars, dev in blocks if dev == "D.solo" for b in range(start, start + bars)}


# --- module helpers -------------------------------------------------------------------------

def _tag_bars(total_bars: int) -> set[int]:
    """The last ``_PLAGAL_TAG_BARS`` bars -- reserved for the plagal amen (not tiled to a device)."""
    return set(range(total_bars - _PLAGAL_TAG_BARS + 1, total_bars + 1))


def _intro_bars() -> set[int]:
    """The first ``_INTRO_BARS`` bars -- reserved for the opening head (not tiled to a device); the
    symmetric partner of _tag_bars at the front of the piece."""
    return set(range(1, _INTRO_BARS + 1))


def _head_intro_spec(*, home: str) -> FigurationSpec:
    """The opening head: a descending crotchet tetrachord over the first ``_INTRO_BARS`` bars, in
    the home key (operator ear 2026-07-15). Announces the descending gesture before the spin engages
    -- a model-authored curtain-up, the symmetric partner of the plagal tag (block-authored, not a
    walked device)."""
    return FigurationSpec(
        start_bar=1, bars=_INTRO_BARS, from_key=home, lead_voice=0,
        progression=(1,) * _INTRO_BARS, figure_family=_INTRO_FAMILY, lead_role="soprano",
    )


def _plagal_tag_spec(*, total_bars: int, home: str) -> FigurationSpec:
    """The soft plagal amen: a chordal IV->I over the last two bars, in the home key (operator ear
    2026-07-15). A gentle afterthought past the V->I arrival, block-chord rather than a busy spin."""
    return FigurationSpec(
        start_bar=total_bars - _PLAGAL_TAG_BARS + 1, bars=_PLAGAL_TAG_BARS, from_key=home,
        lead_voice=0, progression=_PLAGAL_PROGRESSION, figure_family=_PLAGAL_TAG_FAMILY,
        lead_role="soprano",
    )


def _drop_trill(cadence: CadenceSpec) -> CadenceSpec:
    """Drop the cadential-trill tell so the V->I arrival is clean and the plagal tag is the ending
    gesture (operator ear 2026-07-15: the trill was too long)."""
    return dataclasses.replace(
        cadence, tells=tuple(t for t in cadence.tells if t != CADENCE_TELL_TRILL))


def _voice_counts(notes: list[Note], voice_count: int) -> tuple[int, ...]:
    """Per-voice note counts for the trace's realise leaf (index == voice)."""
    counts = [0] * voice_count
    for n in notes:
        if 0 <= n.voice < voice_count:
            counts[n.voice] += 1
    return tuple(counts)


def _piece_total_bars(plan: FormalPlan) -> int:
    """The piece's last bar (figuration spans + cadence bars) -- the shared total the tiling,
    the solo re-derive and the trace all size to."""
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    return max([f.start_bar + f.bars - 1 for f in plan.figurations] + sorted(cadence_bars) or [0])


def _key_journey(
    *, blocks: list[tuple[int, int, str]], home: str, cadences: list[CadenceSpec],
) -> list[tuple[int, str]]:
    """Derive the key journey from the device plan: the key steps a fifth at each D.modulate
    (a real modulation), and returns home for the final cadence. Keys change ONLY at modulate
    devices, so a key change in the notes is uniquely a modulate (the round-trip's signature)."""
    out: list[tuple[int, str]] = [(1, home)]
    cur = home
    for start, _bars, dev in blocks:
        if dev == "D.modulate":
            cur = dominant(cur)
            out.append((start, cur))
    if cur != home and cadences:
        close_start = min(c.bar - c.bars + 1 for c in cadences)
        out.append((close_start, home))
    return _dedup_journey(out)


def _dedup_journey(entries: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Keep strictly-ascending start bars (last wins on a tie) and drop consecutive-equal keys."""
    by_bar: dict[int, str] = {}
    for bar, key in entries:
        by_bar[bar] = key
    out: list[tuple[int, str]] = []
    for bar in sorted(by_bar):
        if not out or out[-1][1] != by_bar[bar]:
            out.append((bar, by_bar[bar]))
    return out


def _tile(*, free_bars: list[int], devices: list[str]) -> list[tuple[int, int, str]]:
    """Tile the contiguous free bars across the devices, proportional to each device's recipe
    span_bars (>=1 bar each; the single source of the span, not a hardcoded table -- S1.2).
    Returns (start_bar, bars, device) blocks in order."""
    n = len(free_bars)
    devices = devices[:n]                                   # defensive: never more blocks than bars
    weights = [_recipes().span_bars(d) for d in devices]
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
