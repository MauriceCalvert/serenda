"""The solo line's plan, stated in the trace.

`docs/Tier3_Design/cello_prelude.md` S8.10: the plan layer's gate reads these lines -- the model drawn
and its transposition, the arch, the phases, the key regions, the pedal runs and the dominant block, the
apex and its climb, the close, and the spans the Form planned from them. Every bar is 1-based, as the
model file states it; a plan pitch is named by its pitch class in the drawn key, because its seat is
decided later -- by the bass anchors (S8.13), whose `L1 Bass` line names each seated pitch in the internal
sharp spelling, and by the top anchors above them (S13), whose `L1 Top` line names the same and prints the
gap between the two strands, which is the band the line is written inside.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Callable

from common.constants import PITCH_CLASS_NAMES, PITCH_CLASS_NAMES_FLAT
from common.domain import BassAnchor, LineNote, ModelPlan, PlanPedal, TopAnchor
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


def top_line(*, anchors: tuple[TopAnchor, ...], bass: tuple[BassAnchor, ...]) -> str:
    """The `L1 Top` line: each run of one roof once with its bars, the member of its chord it sounds, and
    the gap above that bar's bass -- the two anchors are the window's band, and the line must reach both.

    The soprano moves once per FIGURE WINDOW (S19), so a bar carries two or three roofs; a run that holds
    one pitch across several of them prints once, and a bar whose windows differ prints each. The bar
    range therefore reads the same as it always did -- a reader counts bars, not windows."""
    floors = {anchor.bar: anchor.midi for anchor in bass}
    runs: list[list[tuple[TopAnchor, int]]] = []
    for roof in anchors:
        gap = roof.midi - floors[roof.bar]
        if runs and (runs[-1][-1][0].midi, runs[-1][-1][0].kind) == (roof.midi, roof.kind):
            runs[-1].append((roof, gap))
            continue
        runs.append([(roof, gap)])
    return "L1 Top: " + " | ".join(
        f"{_bars(run[0][0].bar, run[-1][0].bar)} {midi_name(run[0][0].midi)} {run[0][0].member}"
        + (" apex" if run[0][0].kind == "apex" else "")
        + f" +{min(gap for _a, gap in run)}"
        + ("" if len(run) == 1 else f"-{max(gap for _a, gap in run)}") for run in runs)


def weave_line(*, notes: tuple[LineNote, ...], held: tuple[bool, ...], plan: ModelPlan) -> str:
    """The `L1 Weave` line: what the surface came out as (S4e, S21). The two strands are PLACED, so what a
    reader wants is the rate they were placed at and how much of the surface the arpeggiation took -- the
    three numbers the model's own weave table was drawn from.

    And the STRETCHES (#0513): how many windows held the piece's principal figure, in how many runs
    and how long the longest is. A reader who sees `0 windows` is looking at a piece with no figure at
    all, which is what the whole surface used to be, and the cause is always the same -- no run of
    windows shared a register the figure could be stated in."""
    slots = plan.weave.slots
    runs = _runs(held=held)
    return (f"L1 Weave: {len(notes)} notes over {len(notes) // slots} figure windows of {slots} slots, "
            f"{len(set(n.midi for n in notes))} distinct pitches, "
            f"MIDI {min(n.midi for n in notes)}-{max(n.midi for n in notes)}; figure held in "
            f"{sum(held)} window(s), {len(runs)} stretch(es), longest {max(runs, default=0)}")


def _runs(*, held: tuple[bool, ...]) -> list[int]:
    """The lengths of the runs of consecutive held windows."""
    found: list[int] = []
    run = 0
    for one in held:
        run = run + 1 if one else 0
        if run == 1:
            found.append(1)
        elif run > 1:
            found[-1] = run
    return found


def close_line(*, notes: tuple[LineNote, ...]) -> str:
    """The `L1 Close` line: the stated final sonority (S6a) -- its pitches bottom up and the intervals
    they take over the lowest, so a reader can see the last bar is ONE event and not a figure."""
    low = notes[0].midi
    return ("L1 Close: final chord "
            + "+".join(midi_name(n.midi) for n in notes)
            + " (" + " ".join(f"+{n.midi - low}" for n in notes[1:]) + ")"
            + f", one onset of {notes[0].duration} -- the whole bar")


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


def line_lines(*, tiles: tuple, apex_midi: int) -> list[str]:
    """The `L1 Line` lines (S8.14): the apex seat and the line's top, the moves drawn per harmonic context
    and bar position, and how often a bar struck the anchor it stands on (S8.15: it is a floor, not a
    promise)."""
    sounding = [tile for tile in tiles if tile.pitches]
    bars: dict[int, list] = {tile.window.seat.bar: [] for tile in sounding}
    for tile in sounding:
        bars[tile.window.seat.bar].append(tile)
    struck = sum(1 for group in bars.values()
                 if min(p for tile in group for p in tile.pitches) == group[0].window.seat.anchor)
    moves = Counter(f"{tile.window.context}/{tile.window.place} {tile.move}" for tile in tiles)
    return [
        f"L1 Line: apex seat {midi_name(apex_midi)}, top {midi_name(max(p for t in sounding for p in t.pitches))}, "
        f"{sum(len(t.pitches) for t in sounding)} notes over {len(sounding)} windows, "
        f"{len(tiles) - len(sounding)} rest(s)",
        "L1 Line moves: " + " | ".join(f"{name} {n}" for name, n in sorted(moves.items())),
        f"L1 Line anchors: struck in {struck} of {len(bars)} bars",
    ]
