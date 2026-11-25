"""The frame, stated in the trace (`docs/Tier3_Design/violin_prelude.md` S11.6, S11.12).

`draw_line` is the ONE line a frame draw writes. It states everything the draw decided and nothing a key
decides -- the slice and seed, the mode, the metre, the timing, the head's length and the sections with
their bars -- so a pre-registration can choose its seeds from this line alone, before a walk or a note
exists (S11.12). `placed_lines` state the placement: the coordinates, the candidate taken, the key regions,
the pedals and every passage; `spans_line` states the figuration spans the walk's grid was built from
(`solo_line_walk_grid.plan_spans`: bars, key and phase); `surface_line` states what the surface re-fitted,
bar by bar. A pitch is named in the internal sharp spelling (`midi_name`); a bar is 1-based.
"""
from __future__ import annotations

from collections.abc import Sequence

from common.domain_frame import FrameDraw, FramePlan, Passage
from common.note_event import midi_name


def draw_line(*, draw: FrameDraw) -> str:
    """The `L1 Frame draw` line."""
    return (f"L1 Frame draw: {draw.slice_name} seed {draw.seed} {draw.mode}, {draw.metre[0]}/{draw.metre[1]}, "
            f"timing {draw.timing}, head {draw.head}; " + " | ".join(f"{role} {bars}" for role, bars in draw.roles)
            + f"; {draw.bars} bars"
            + ("" if not draw.lengths else "; lengths " + ", ".join(f"{n} {b}" for n, b in draw.lengths)))


def placed_lines(*, plan: FramePlan) -> list[str]:
    """The `L1 Frame` placement lines."""
    walk = plan.walk
    return [
        f"L1 Frame placed: {walk.model} in {plan.home_key}, T {midi_name(plan.tonic)} D {midi_name(plan.dominant)} "
        f"apex {midi_name(plan.apex)}; candidate #{plan.candidate} ({plan.skipped} skipped on an empty bar)",
        "L1 Frame keys: " + " | ".join(f"{r.degree} {r.key} {_bars(r.first_bar, r.last_bar)}" for r in walk.regions),
        "L1 Frame pedals: " + " | ".join(
            f"{p.degree} {_bars(p.first_bar, p.last_bar)}" + (" block" if p.block else "")
            + (" apex" if p.holds_apex else "") for p in walk.pedals),
        "L1 Frame passages: " + " | ".join(_passage(passage) for passage in plan.passages),
    ] + ([] if not plan.draw.figures else [
        "L1 Frame figures: " + " | ".join(
            f"{role} {kind} " + " ".join("-".join(beat) for beat in cycle) for role, kind, cycle in plan.draw.figures)])


def _passage(passage: Passage) -> str:
    where = f"{passage.role} {_bars(passage.first_bar, passage.last_bar)}"
    if passage.pin is None:
        return f"{where} {passage.figure} over " + ("a free bass" if passage.bass is None else midi_name(passage.bass))
    return (f"{where} {passage.figure} {passage.pin_kind} {midi_name(passage.pin)}, walker {passage.side} "
            + " ".join(midi_name(w) for w in passage.walker))


def _bars(first: int, last: int) -> str:
    return f"bar {first}" if first == last else f"bars {first}-{last}"


def surface_line(*, states: Sequence[tuple[int, ...] | int | None]) -> str:
    """The `L1 Surface` line: every passage bar's re-fitted ranks -- a fall's voicing from its bass up, a pin
    passage's other rank; a gesture's bar states none."""
    return "L1 Surface: " + " | ".join(
        f"{bar} {midi_name(state) if isinstance(state, int) else '-'.join(midi_name(p) for p in state)}"
        for bar, state in enumerate(states, start=1) if state is not None)


def spans_line(*, spans: tuple[tuple[int, int, str, str], ...]) -> str:
    """The `L1 Spans` line: each figuration span's bars, key and phase."""
    return "L1 Spans: " + " | ".join(
        f"{_span_bars(first, last)} {key} {phase}" for first, last, key, phase in spans)


def _span_bars(first: int, last: int) -> str:
    return str(first) if first == last else f"{first}-{last}"
