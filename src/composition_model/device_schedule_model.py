"""The device-schedule composition_model (operator 2026-07-14).

The mined-grammar composer: a per-TYPE device grammar.yaml (full-empirical schedule) is WALKED
with the length knob R and the fidelity dial lambda into a device PLAN, which lays out the
piece's FORM. Each device gets a COMPLETE, DISTINCT realisation that performs its defining
behaviour and leaves a signature recoverable from the notes (so the round-trip gate can recover
the schedule):

  sequence.down/up : SPIN the invariant mined cell down the fifths (soprano-led)
  trade            : CARRIER-SWAP -- the figure hands between the voices (alternating lead_role)
  pedal            : a real HELD pedal degree (bass sustains one degree while the upper figures)
  solo             : a SINGLE unaccompanied voice (the bass is tacet)
  modulate         : a real KEY CHANGE (the schedule-driven key journey steps here)
  close            : the final cadence (shared)

ONE executor (this model); the TYPE is the loaded grammar. Replaces the shelved
BaroqueGrammarModel. See docs/Tier3_Design/grammar_yaml_schema.md.
"""
from __future__ import annotations

import random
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
from planner.cadence_planner import plan_cadences
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant, key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The mined per-type grammars (data-generation: analysis/extract_type_grammars.py).
_GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"

_SPUN: str = "spun_gesture"       # spins the mined cell (the recurring identity); honours lead_role
_PEDAL_FAMILY: str = "pedal"
_PEDAL_DEGREE: int = 5            # a dominant pedal -- the "gather" a fortspinnung takes into the close
_TRADE_SUBSPAN_BARS: int = 2      # the figure hands to the other voice every 2 bars (>= _MIN_TRADE_SPAN)
# The descending-fifths degree cycle (one full diatonic circle). A CONTINUOUS cursor over it
# gives every spin span a different harmonic phase, so a device revisited in the SAME key still
# renders differently -- differentiation without a spurious key change.
_FIFTHS_CYCLE: tuple[int, ...] = (1, 4, 7, 3, 6, 2, 5)

# Per-device default span in bars (mined medians): length is EMERGENT = sum over the walked
# develop devices + the final cadence, so a higher R (more devices) -> more bars.
_DEVICE_SPAN_BARS: dict[str, int] = {
    "D.sequence.down": 6, "D.sequence.up": 6, "D.modulate": 4, "D.imitate": 4,
    "D.trade": 4, "D.pedal": 3, "D.solo": 6,
}
_CADENCE_ALLOWANCE_BARS: int = 2
# The floor on emergent length: matches the device_schedule form geometry (formal_planner). A
# very short walk (a cadential miniature at low R) pads up to this so cadence planning has room.
_MIN_TOTAL_BARS: int = 8
_SCHEDULE_RNG_SALT: int = 0x5C4ED   # the walk stream (A005: seed-derived, replicated by plan_spine)
_CELL_RNG_SALT: int = 0xCE11        # the mined-cell stream (separate so the walk and cell don't collide)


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
        """Walk the schedule -> the device plan. Deterministic from the seed (A005), so
        plan_spine, resolve_total_bars and build_sections all get the identical plan."""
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
        """(start_bar, bars, device) blocks over the non-cadence bars. Same call in plan_spine
        and build_sections so the key journey and the spans stay in lock-step (A005)."""
        body = self._body(self._plan_devices(brief))
        free = [b for b in range(1, total_bars + 1) if b not in cadence_bars]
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

    # --- Seam 2 (pre): length is EMERGENT from the walk ----------------------------------

    def resolve_total_bars(self, *, brief: ResolvedBrief, requested: int | None) -> int | None:
        body = self._body(self._plan_devices(brief))
        emergent = sum(_DEVICE_SPAN_BARS[d] for d in body) + _CADENCE_ALLOWANCE_BARS
        return max(_MIN_TOTAL_BARS, emergent)

    # --- Seam 2a: spine (schedule-driven key journey) ------------------------------------

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int, jitter_rng: "RngSource | None",
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path,
        inversion_interval: int, cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        home: str = brief.home_key
        # continuous_flow -> only the FINAL cadence, in the home key regardless of the interior
        # journey, so a home-anchored provisional journey suffices to place it.
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=[(1, home)], arc=arc, total_bars=total_bars, metre=metre, scoring=scoring,
            templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, continuous=brief.continuous_flow, tracer=tracer,
        )
        cadence_bars = {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        blocks = self._tiled_blocks(brief, total_bars, cadence_bars)
        journey = _key_journey(blocks=blocks, home=home, cadences=cadences)
        return journey, cadences

    # --- Seam 2b: sections (walk -> per-device figuration spans) --------------------------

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
        figurations: list[FigurationSpec] = []
        for start, bars, dev in blocks:
            key = key_at_bar(key_journey=key_journey, bar=start)
            figurations.extend(
                _realize(dev=dev, start_bar=start, bars=bars, key=key, cell=cell, cursor=cursor)
            )
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figurations, tracer=tracer,
        )
        return PlanSections(entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid)

    # --- Seam 3b: render (shared figure engine; solo drops the bass voice) ----------------

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        solo_bars = self._solo_bars(brief, plan)
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            span_notes = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length, metre=brief.metre,
                harmonic_grid=plan.harmonic_grid, figure_family=family, tracer=tracer,
            )
            if fg.start_bar in solo_bars:              # a solo device: drop the bass voice
                span_notes = [n for n in span_notes if n.voice == 0]
            notes.extend(span_notes)
            tracer.trace_render_section(spec=fg, notes=span_notes, plan=plan)
        return notes

    def _solo_bars(self, brief: ResolvedBrief, plan: FormalPlan) -> set[int]:
        """The bars belonging to D.solo blocks (re-derived deterministically), so render_body
        can drop the bass voice there -- a single unaccompanied line."""
        cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
        total_bars = max(
            [f.start_bar + f.bars - 1 for f in plan.figurations] + sorted(cadence_bars) or [0]
        )
        blocks = self._tiled_blocks(brief, total_bars, cadence_bars)
        return {b for start, bars, dev in blocks if dev == "D.solo" for b in range(start, start + bars)}


# --- device -> realisation (the executor's device ISA; authored once, not per genre) ----------

def _realize(
    *, dev: str, start_bar: int, bars: int, key: str, cell: GestureCell, cursor: list[int],
) -> list[FigurationSpec]:
    """One device -> its complete, distinct realisation (1+ figuration spans)."""
    if dev == "D.pedal":
        # A real pedal: the bass HOLDS pedal_degree while the harmony (and upper figure) MOVE
        # above it (the cursor progression) -- a dominant prolongation, not a static loop.
        return [FigurationSpec(
            start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
            progression=_prog(bars, cursor), figure_family=_PEDAL_FAMILY,
            lead_role="soprano", pedal_degree=_PEDAL_DEGREE,
        )]
    if dev == "D.trade":
        return _trade_spans(start_bar=start_bar, bars=bars, key=key, cell=cell, cursor=cursor)
    # sequence.down/up, modulate, solo, imitate -> spin the mined cell (soprano-led). modulate is
    # distinguished by the key change the journey stamps here; solo by render_body dropping v1.
    return [FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=_prog(bars, cursor), figure_family=_SPUN, lead_role="soprano", spun_cell=cell,
    )]


def _trade_spans(
    *, start_bar: int, bars: int, key: str, cell: GestureCell, cursor: list[int],
) -> list[FigurationSpec]:
    """A carrier-swap: consecutive sub-spans alternating lead_role soprano/bass, so the running
    figure (the mined cell) hands between the voices -- spun_gesture runs whichever voice leads,
    and sharing the spins' family keeps the register continuous across seams."""
    out: list[FigurationSpec] = []
    bar, remaining, role = start_bar, bars, "soprano"
    while remaining > 0:
        chunk = min(_TRADE_SUBSPAN_BARS, remaining)
        out.append(FigurationSpec(
            start_bar=bar, bars=chunk, from_key=key, lead_voice=0,
            progression=_prog(chunk, cursor), figure_family=_SPUN, lead_role=role, spun_cell=cell,
        ))
        bar += chunk
        remaining -= chunk
        role = "bass" if role == "soprano" else "soprano"
    return out


def _prog(bars: int, cursor: list[int]) -> tuple[int, ...]:
    """The next `bars` degrees of the continuous descending-fifths cycle, advancing the cursor
    so successive spans (even in the same key) get different harmony -> no literal repeat."""
    p = tuple(_FIFTHS_CYCLE[(cursor[0] + i) % len(_FIFTHS_CYCLE)] for i in range(bars))
    cursor[0] += bars
    return p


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
