# lawcheck: M008 a prototype measurement script for the ear (analysis tool, operator ruling 2026-08-18)
"""Compose one piece with its episodes' LAPPED bars played as SEQUENCED BLOCKS (design_fortspinnung.md S8.12.4) --
a prototype for Bob's read and the operator's audition, never the engine.

The piece composes as on master (compose_run._compose_seed, in-process); the weave realiser is wrapped and, on the
surface it returns, every planned episode's lapped bars (all but its last) are replaced by one block of the certified
complex (blocks_dryrun's construction: a half-bar window of S/CS1/CS2 in a line-to-part ordering, copied by the plan's
half-bar roots). The episode's last bar keeps the weave's own notes (the landing is not built, S8.12 item 3); an episode
with no verified block keeps the weave's notes whole. Everything after the weave (cadence, breaths, humanisation, the
outputs) runs unchanged.

CHOICE, ranked on stated grounds and only then verified (the checker never selects; S8.5's rule):
  1. the foundation never turns straight back by step (a-b-a) nor repeats a pitch -- fewest such first (Bob's
     "circling", his "noodle");
  2. NEW before RETURN: a (window, ordering) no earlier episode of the piece played;
  3. the foundation's attacks per beat nearest 2 (Bach's episode bass, S1 fact 9);
  4. the smallest total join from each part's previous pitch;
  5. window, ordering, level, seats (deterministic).
VERIFY, in that order, the first candidate that: fits the plan (the foundation on the planned root or third and every
part on a planned chord tone at every half-bar line) and adds no fault -- the weave's gate and veto, and the piece
checker at the piece standard off a cadence -- to its context on BOTH sides (the bar before, the episode's kept last
bar).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\blocks_compose.py <genre> <home key> <seed> <out dir>
"""
from __future__ import annotations

import sys
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(HERE))
import blocks_dryrun as b  # noqa: E402
import compose  # noqa: E402
import compose_run  # noqa: E402
from common.domain import FormalPlan, Note  # noqa: E402
from compose_brief_args import brief_dict_from_args  # noqa: E402
from weave import weave_realise  # noqa: E402

_ARGC: int = 5
_TARGET_ATTACKS: float = 2.0
_STEP: int = 2


def _turns(line: list[int]) -> int:
    """A-b-a turns by step plus repeated pitches in *line*."""
    aba = sum(1 for x, y, z in zip(line, line[1:], line[2:]) if x == z and 0 < abs(y - x) <= _STEP)
    return aba + sum(1 for x, y in zip(line, line[1:]) if x == y)


def _candidates(cx, plan: FormalPlan, copies, prev: dict[int, int], used: set, span: Fraction) -> list[tuple]:
    out: list[tuple] = []
    for w, order in product(b.WINDOWS, b.orderings(cx)):
        lines = [b.window_line(ln, w) for ln in cx.lines]
        for level in b.LEVELS:
            options = [b.seats(cx, lines[i], part, copies, level, prev[part]) for i, part in enumerate(order)]
            for choice in product(*options):
                by_part = {part: notes for part, (_s, notes) in zip(order, choice)}
                if not b.ordered(cx, by_part):
                    continue
                block = b.to_notes(b.sounded(block=[n for ns in by_part.values() for n in ns],
                                             grid=plan.harmonic_grid), cx.key)
                bass = [n.pitch for n in sorted((n for n in block if n.voice == cx.parts.foundation),
                                                key=lambda n: n.onset)]
                apb, _steps = b.bass_stats(block, cx.parts.foundation, span)
                join = sum(abs(min(ns, key=lambda n: n.onset).pitch - prev[p]) for p, ns in by_part.items())
                key = (_turns(bass), (str(w), order) in used, abs(apb - _TARGET_ATTACKS), join,
                       w, order, level, tuple(s for s, _n in choice))
                out.append((key, w, order, block))
    return sorted(out, key=lambda c: c[0])


def _after(notes: list[Note], lo: Fraction, hi: Fraction) -> list[Note]:
    return [n for n in notes if lo <= n.onset < hi]


def _choose(d: dict, plan: FormalPlan, notes: list[Note], ep, used: set) -> tuple | None:
    home = b.complex_from_scoring(pair=d["pair"], scoring=d["scoring"], homes=d["homes"])
    cx = b.station_at_key(cx=home, key=ep.from_key)
    bar = Fraction(cx.metre[0], cx.metre[1])
    start = (ep.start_bar - 1) * bar + ep.start_offset
    lap_end = (ep.start_bar - 1 + ep.bars - 1) * bar
    copies = b.copy_plan(ep, bar)
    if len(copies) < 2:
        return None
    ctx = b.context(notes, start, bar) + _after(notes, lap_end, lap_end + bar)
    cad = b.stamp_spans(d["stamps"])
    known, known_all = b.faults(cx, ctx, cad), b.every_kind(cx, ctx)
    prev = {v: b.sounding(ctx, v, start - Fraction(1, 64)) or cx.centres[v] for v in cx.parts.order}
    for key, w, order, block in _candidates(cx, plan, copies, prev, used, len(copies) * b.HALF):
        if b.fit(cx, plan, block, copies, order) != (True, True):
            continue
        if b.faults(cx, ctx + block, cad) - known or b.every_kind(cx, ctx + block) - known_all:
            continue
        return (start, lap_end, w, order, key, block)
    return None


def _splice(notes: list[Note], start: Fraction, lap_end: Fraction, block: list[Note]) -> list[Note]:
    """*notes* with [start, lap_end) replaced by *block*: a note sounding in is cut at *start*."""
    kept: list[Note] = []
    for n in notes:
        if start <= n.onset < lap_end:
            continue
        kept.append(replace(n, duration=start - n.onset) if n.onset < start < n.onset + n.duration else n)
    return sorted(kept + block, key=lambda n: (n.onset, n.voice, n.pitch))


def spliced(d: dict) -> Iterator[str]:
    """Replace every planned episode's lapped bars in d['notes'], yielding one trace line per episode."""
    plan: FormalPlan = d["plan"]
    used: set = set()
    for ep in plan.episodes:
        got = _choose(d, plan, d["notes"], ep, used)
        if got is None:
            yield f"BLOCKS episode bar {ep.start_bar} x{ep.bars}: no verified block -- the weave's notes stand"
            continue
        start, lap_end, w, order, key, block = got
        used.add((str(w), order))
        d["notes"] = _splice(d["notes"], start, lap_end, block)
        yield (f"BLOCKS episode bar {ep.start_bar} x{ep.bars} ({ep.from_key}, step {ep.sequence_step}): window from "
               f"beat {int(w * 4) + 1}, S/CS1/CS2 -> parts {order}, rank {key[:4]}, {len(block)} notes")


def main() -> None:
    assert len(sys.argv) == _ARGC, f"usage: blocks_compose.py <genre> <home key> <seed> <out dir>, got {sys.argv[1:]}"
    genre, key, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    original = weave_realise.realise_notes

    def blocked(**kwargs):
        result = original(**kwargs)
        if result is None:
            return None
        d = dict(kwargs, notes=result[0])
        for line in spliced(d):
            print(line, flush=True)
        return (d["notes"], *result[1:])

    weave_realise.realise_notes = blocked
    args = compose._build_parser().parse_args(
        ["--genre", genre, "--home-key", key, "--seed", str(seed), "--out", str(out)])
    args.annotate = compose_run._resolve_annotate(annotate=args.annotate, publish=args.publish)
    task = compose_run._SeedTask(
        brief_dict=brief_dict_from_args(args), seed=seed, out=args.out, tempo=args.tempo, bars=args.bars,
        humanise=None if args.mechanical else args.humanise, annotate=args.annotate, pdf=args.pdf)
    print(compose_run._compose_seed(task).row)


if __name__ == "__main__":
    main()
