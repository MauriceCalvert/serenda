# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements written as one table
"""Mine the TWO-TUNE table -- how often a bar of Scarlatti's starts a two-tune topic, how long it runs, and each rule's
choices -- from the expert-annotated corpus (docs/Tier3_Design/scarlatti_two_tunes.md S5.1, T3).

    python tools/research/mine_two_tunes.py [--db corpus/scarlatti.db] [--out data/mined/scarlatti_binary/two_tunes.yaml]

The right hand's qualifying topics (`analysis.style.two_tune_runs` / `two_tune_topics`): over the 3/8 sonatas (the
genre's metre), their starts against the bars (the per-bar rate the draw walks a span with -- a per-phrase rate
under-drew our longer spans, S12), how many statements each holds (a figure restated, and the shifts between the
statements) and an unrestated one's length in bars; over every sonata, each rule segment's plan
parameters (`analysis.style.two_tune_segments` / `two_tune_params`, chord tones on the experts' labels) counted per
row. Writes the table `planner.two_tune_load` reads.
"""
from __future__ import annotations

import argparse
import sqlite3
from bisect import bisect_right
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.keyboard_grips_shape import Label, line_role
from analysis.pattern.pattern_points import UPPER
from analysis.style.two_tune_params import segment_row
from analysis.style.two_tune_runs import WHOLE, zigzag_runs
from analysis.style.two_tune_segments import segments
from analysis.style.two_tune_topics import Piece, alignment, pieces, topics
from scarlatti_chord_placement import _MOVEMENTS, _read

_REPO: Path = Path(__file__).resolve().parents[2]
_LABELS = "SELECT at_tick, root_pc, bass_pc, chord_type FROM tScoreChord WHERE movement = ? ORDER BY at_tick, seq"
_PLAN_RULE = {"pair sequence": "pair_sequence", "arpeggio": "arpeggio", "pedal": "pedal",
              "chord + stepping": "chord_stepping"}
_METRE = (3, 8)
_SEGMENT_MIN: int = 4
_HEADER: str = (
    "# The two-tune table: one hand's two interleaved tunes in Scarlatti's right hand, measured on the 69 DCML sonatas.\n"
    "# Written by tools/research/mine_two_tunes.py (scarlatti_two_tunes.md S5.1, T3); never hand-edited. Read by\n"
    "# planner/two_tune_load. bars_total / starts / topic_bars: the 3/8 sonatas' bars, their qualifying right-hand\n"
    "# topics and the bars those topics sound in (the rates a piece reaches at least);\n"
    "# statements: each topic's statements (1: one run; 2+: a figure restated); bars: an unrestated topic's length;\n"
    "# shifts: between successive statements, scale steps from a note to the same tune's note restating it.\n"
    "# rules: per plan rule, rows [upper_first, fixed_upper, cell, move, degree, count] over every sonata's rule\n"
    "# segments (analysis.style.two_tune_params: scale steps, an arpeggio's in chord tones).\n")


def _aligned(a: Piece, b: Piece, *, num: int, den: int) -> tuple[int, int]:
    at = alignment(a, b, bar_ticks=WHOLE * num // den)
    assert at is not None, "a topic chains only pieces that restate the piece before"
    return at


def _one(job: tuple) -> dict:
    db, movement, num, den = job
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    found = _read(db, movement)
    labels = [Label(at_tick=int(t), root_pc=int(r), bass_pc=int(b), chord_type=str(c))
              for t, r, b, c in conn.execute(_LABELS, (movement,))]
    at = [lab.at_tick for lab in labels]
    line = [o for o in found if o.staff == UPPER]
    good = [t for t in topics(pieces(line, zigzag_runs(line)), bar_ticks=WHOLE * num // den) if t.qualifies]
    rows: list[tuple] = []
    for t in good:
        for p in t.pieces:
            if len(p.notes) < _SEGMENT_MIN:
                continue
            labs = [labels[max(0, bisect_right(at, o.tick) - 1)] for o in p.notes]
            roles = [line_role(pc=o.line % 12, label=lab) for o, lab in zip(p.notes, labs)]
            for a, b, rule in segments([o.level for o in p.notes], roles):
                row = segment_row(rule, p.notes[a:b + 1], roles[a:b + 1], labs[a:b + 1])
                rows += [(_PLAN_RULE[rule], *row)] if row else []
    out: dict = {"rows": rows, "bars_total": 0, "starts": 0, "topic_bars": 0, "bars": [], "statements": [],
                 "shifts": []}
    if (num, den) != _METRE:
        return out
    out["bars_total"] = max(o.bar for o in found) - min(o.bar for o in found) + 1
    out["starts"] = len(good)
    out["topic_bars"] = len({o.bar for t in good for p in t.pieces for o in p.notes})
    out["bars"] = [t.pieces[-1].notes[-1].bar - t.pieces[0].notes[0].bar + 1 for t in good if len(t.pieces) == 1]
    out["statements"] = [len(t.pieces) for t in good]
    out["shifts"] = [b.notes[j].level - a.notes[i].level for t in good for a, b in zip(t.pieces, t.pieces[1:])
                     for i, j in [_aligned(a, b, num=num, den=den)]]
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(_REPO / "corpus" / "scarlatti.db"))
    parser.add_argument("--out", default=str(_REPO / "data" / "mined" / "scarlatti_binary" / "two_tunes.yaml"))
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(n), int(d)) for m, _k, n, d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        recs = list(pool.map(_one, jobs))
    counted: Counter = Counter(r for rec in recs for r in rec["rows"])
    table: dict[str, object] = {
        "corpus_stamp": to_json(stamp_of(conn, args.db)),
        "bars_total": sum(r["bars_total"] for r in recs), "starts": sum(r["starts"] for r in recs),
        "topic_bars": sum(r["topic_bars"] for r in recs),
        "bars": sorted(x for r in recs for x in r["bars"]),
        "statements": sorted(x for r in recs for x in r["statements"]),
        "shifts": sorted(x for r in recs for x in r["shifts"]),
        "rules": {rule: [[*row[1:], n] for row, n in sorted(counted.items()) if row[0] == rule]
                  for rule in _PLAN_RULE.values()}}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_HEADER + yaml.safe_dump(table, sort_keys=False, default_flow_style=None, width=118),
                   encoding="utf-8", newline="\n")
    print(f"wrote {out}: {table['starts']} topic starts in {table['bars_total']} bars, "
          f"{sum(counted.values())} rule rows")


if __name__ == "__main__":
    main()
