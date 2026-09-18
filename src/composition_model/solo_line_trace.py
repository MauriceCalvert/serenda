"""The solo line's plan, stated in the trace.

`docs/Tier3_Design/cello_prelude.md` S8.10: the plan layer's gate reads these lines -- the model drawn
and its transposition, the arch, the phases, the key regions, the pedal runs and the dominant block, the
apex and its climb, the close, and the spans the Form planned from them. Every bar is 1-based, as the
model file states it; a plan pitch is named by its pitch class in the drawn key, because its seat is
decided later -- by the bass anchors (S8.13), whose `L1 Bass` line names each seated pitch in the internal
sharp spelling.
"""
from __future__ import annotations

from collections.abc import Callable

from common.constants import PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT
from common.domain import BassAnchor, ModelPlan, PlanPedal
from common.note_event import midi_name
from planner.key_journey_resolver import SHARP_KEYS

_HELD = ("pedal", "close")  # anchor kinds held across bars, traced once per run


def plan_lines(*, plan: ModelPlan) -> list[str]:
    """The `L1 Model` lines, one per part of the architecture."""
    name = _namer(home_key=plan.home_key)
    block = plan.pedals[plan.block]
    apex = plan.apex
    return [
        f"L1 Model: {plan.model} in {plan.home_key} (the model's key +{plan.transpose} semitones), "
        f"{plan.metre[0]}/{plan.metre[1]}, {plan.bars} bars",
        "L1 Model arch: " + " | ".join(f"{a.name} {_bars(a.first_bar, a.last_bar)}" for a in plan.arch),
        "L1 Model phases: " + " | ".join(
            f"{p.name} {_bars(p.first_bar, p.last_bar)}" for p in plan.phases),
        "L1 Model keys: " + " | ".join(
            f"{r.degree} {r.key} {_bars(r.first_bar, r.last_bar)}" for r in plan.regions),
        "L1 Model pedals: " + " | ".join(_pedal(pedal=p, name=name) for p in plan.pedals),
        f"L1 Model block: {_pedal(pedal=block, name=name)}, its pedal at the tile's {plan.block_tile_end}",
        f"L1 Model apex: {name(apex.pitch_class)} at bar {','.join(str(b) for b in apex.bars)}; climb "
        f"{apex.climb} from bar {apex.climb_start_bar}, +{apex.climb_semitones} in {apex.climb_bars} bar(s)",
        f"L1 Model close: window {_bars(plan.close.first_bar, plan.close.last_bar)}, final chord bar "
        f"{plan.close.final_bar} at " + " ".join(f"+{i}" for i in plan.close.final_intervals)
        + " over the tonic",
        "L1 Model devices: " + (" | ".join(
            f"{d.kind} {'+'.join(d.classes)} {_bars(d.first_bar, d.last_bar)}"
            + (f" bass {d.bass}" if d.bass else "") for d in plan.devices) or "none"),
    ]


def bass_line(*, anchors: tuple[BassAnchor, ...]) -> str:
    """The `L1 Bass` line: each run of one anchor -- a pedal, the close -- once with its bars, every other
    bar with the member of its chord it sounds. A seated pitch is named in the internal sharp spelling."""
    runs: list[list[BassAnchor]] = []
    for anchor in anchors:
        if runs and anchor.kind in _HELD and (runs[-1][-1].midi, runs[-1][-1].kind) == (anchor.midi, anchor.kind):
            runs[-1].append(anchor)
            continue
        runs.append([anchor])
    return "L1 Bass: " + " | ".join(
        f"{_bars(run[0].bar, run[-1].bar)} {midi_name(run[0].midi)} "
        + (run[0].kind if run[0].kind in _HELD else run[0].member) for run in runs)


def spans_line(*, spans: tuple[tuple[int, int, str, str], ...]) -> str:
    """The `L1 Spans` line: each figuration span's bars, key and phase."""
    return "L1 Spans: " + " | ".join(
        f"{_bars(first, last)} {key} {phase}" for first, last, key, phase in spans)


def _pedal(*, pedal: PlanPedal, name: Callable[[int], str]) -> str:
    kind = "pedal" if pedal.changes_harmony else "static"
    marks = (" block" if pedal.block else "") + (" apex" if pedal.holds_apex else "")
    return f"{pedal.degree}={name(pedal.pitch_class)} {_bars(pedal.first_bar, pedal.last_bar)} {kind}{marks}"


def _bars(first: int, last: int) -> str:
    return str(first) if first == last else f"{first}-{last}"


def _namer(*, home_key: str) -> Callable[[int], str]:
    """Pitch-class names spelled the way the drawn key spells its journey (sharp or flat side)."""
    names = PITCH_CLASS_NAMES if home_key in SHARP_KEYS else PITCH_CLASS_NAMES_FLAT
    return lambda pc: names[pc]
