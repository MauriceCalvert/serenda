# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""The two-tune study (docs/Tier3_Design/scarlatti_two_tunes.md S2-S4): every zigzag in Scarlatti's sonatas, which of
them the ear hears as two interleaved tunes, the rules they are built by and their parameters, and where they go.
Read-only on scarlatti.db; every sonata, both staves.

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_two_tunes.py --db D:\\projects\\serenda\\corpus\\scarlatti.db
        [--workers 16] [--csv output\\two_tunes.csv]

Per sonata (one process each): its onsets (`analysis.pattern.pattern_points`), each staff's zigzag runs
(`analysis.style.two_tune_runs`), the pieces and topics the ear hears (`two_tune_topics`), the qualifying pieces cut
into rule segments (`two_tune_segments`) with each note's chord role (`analysis.keyboard_grips_shape.line_role` on the
experts' labels), and each qualifying upper topic's placement (the double bar, the experts' phrases and cadences, the
local key against the home key, the right hand's bar before and after). Prints the counts, the check against the
operator's labelled bars, each rule's parameters per staff, and the placement.
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import statistics
from bisect import bisect_right
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from analysis.binary_journey import _double_bar_tick
from analysis.keyboard_grips_shape import Label, line_role
from analysis.pattern.pattern_points import LOWER, UPPER, Onset
from analysis.style.two_tune_runs import WHOLE, zigzag_runs
from analysis.style.two_tune_segments import segments
from analysis.style.two_tune_topics import Piece, pieces, topics
from scarlatti_chord_placement import _MOVEMENTS, _read

_LABELS = "SELECT at_tick, root_pc, bass_pc, chord_type, key_pc, key_minor, label FROM tScoreChord WHERE movement = ? ORDER BY at_tick, seq"
_MARKS = "SELECT at_tick, kind, value FROM tScoreMark WHERE movement = ? ORDER BY at_tick, seq"
_MEASURES = ("SELECT mc, at_tick, next FROM tScoreMeasure WHERE movement = ? AND part = "
             "(SELECT min(part) FROM tScoreMeasure WHERE movement = ?) ORDER BY mc")
_END = "SELECT max(n.release_tick) FROM tNote n JOIN tActuator a ON a.ID = n.actuator WHERE a.movement = ?"
_STAFF_NAME = {UPPER: "RH", LOWER: "LH"}
# The operator's ear, 2026-10-11: bars he heard as two tunes, and passages he rejected.
_HEARD = {2: {3, 7, 8, 11, 12, 14, 16, 18, 20, 21, 23, 25, 27, 31, 33, 35, 36, 40, 44, 45, 48, 49, 51, 53, 55, 57,
              61, 62, 64, 66, 68, 72, 75, 77}, 23: {9, 10, 11}, 25: set(range(1, 16)), 27: {4, 5, 6},
          31: {13, 15, 17, 19, 21}, 33: {1, 2, 3}}
_REJECTED = {18: {22}, 19: {27, 28, 29, 30}}
_ORDINAL = {0: "unison", 1: "2nd", 2: "3rd", 3: "4th", 4: "5th", 5: "6th", 6: "7th", 7: "8ve"}
_SEGMENT_MIN: int = 4


def _gen(steps: int) -> str:
    return _ORDINAL.get(abs(steps), f"{abs(steps) + 1}th")


def _signed(steps: int) -> str:
    return "same" if steps == 0 else ("up " if steps > 0 else "down ") + _gen(steps)


def _at(rows: list[tuple], tick: int) -> tuple:
    return rows[max(0, bisect_right([r[0] for r in rows], tick) - 1)]


def _texture(bar: list[Onset]) -> str:
    if not bar:
        return "rest"
    if any(o.chord for o in bar):
        return "chords"
    if len(bar) <= 2:
        return "long notes"
    if all(abs(b.line - a.line) <= 2 for a, b in zip(bar, bar[1:])):
        return "scale"
    return "other figure"


def _segment_rows(p: Piece, labels: list[tuple], staff: int) -> list[dict]:
    """The piece's rule segments, each with what the parameters report reads."""
    notes = p.notes
    roles = [line_role(pc=o.line % 12, label=Label(*_at(labels, o.tick)[:4])) for o in notes]
    lv = [o.level for o in notes]
    out = []
    for a, b, rule in segments(lv, roles):
        seg, rl, ns = lv[a:b + 1], roles[a:b + 1], notes[a:b + 1]
        upper_first = ns[0].line > ns[1].line
        tunes = {"A": seg[0::2], "B": seg[1::2]} if upper_first else {"A": seg[1::2], "B": seg[0::2]}
        troles = {"A": rl[0::2], "B": rl[1::2]} if upper_first else {"A": rl[1::2], "B": rl[0::2]}
        net = (tunes["A"][-1] - tunes["A"][0]) + (tunes["B"][-1] - tunes["B"][0])
        out.append({"staff": staff, "rule": rule, "n": len(seg), "lv": seg, "tunes": tunes, "troles": troles,
                    "pace": ns[1].tick - ns[0].tick if len(ns) > 2 else 0, "upper_first": upper_first,
                    "direction": "up" if net > 0 else "down" if net < 0 else "level",
                    "dist": [abs(y - x) for x, y in zip(seg, seg[1:])]})
    return out


def _placement(t, found: tuple[Onset, ...], labels, marks, split, end, home, others: set[int]) -> dict:
    t0, t1 = t.pieces[0].notes[0].tick, t.pieces[-1].notes[-1].tick
    b0, b1 = t.pieces[0].notes[0].bar, t.pieces[-1].notes[-1].bar
    row: dict = {}
    if split:
        lo, hi = (0, split) if t0 < split else (split, end)
        row["half"] = "first half" if t0 < split else "second half"
        row["pos_half"] = (t0 - lo) / (hi - lo)
    starts = [a for a, k, v in marks if k == "phrase" and "{" in v]
    ends = [a for a, k, v in marks if k == "phrase" and "}" in v]
    ps, pe = max([a for a in starts if a <= t0], default=None), min([a for a in ends if a > t0], default=None)
    if ps is not None and pe is not None and pe > ps:
        row["phrase third"] = ["first third", "middle third", "last third"][min(2, 3 * (t0 - ps) // (pe - ps))]
    cads = [(a, v) for a, k, v in marks if k == "cadence" and a > t1]
    if cads:
        row["next cadence"] = cads[0][1]
        row["leads into a cadence (within a bar)"] = str(cads[0][0] - t1 <= WHOLE * 3 // 8)
    lab = _at(labels, t0)
    key, rel = (lab[4], lab[5]), (lab[4] - home[0]) % 12
    row["key area"] = ("home key" if key == home else "dominant key" if rel == 7 else
                       "relative key" if (key[1] != home[1] and rel in (3, 9)) else "other key")
    num = lab[6].split(".")[-1].strip("{}").split("/")[0].rstrip("6457()+")
    row["harmony at the start"] = ("tonic" if num in ("I", "i") else "dominant" if num.startswith(("V", "vii")) else
                                   "predominant" if num.startswith(("IV", "iv", "ii", "II")) else "other")
    upper = [o for o in found if o.staff == UPPER]
    row["the bar before"] = "another topic" if b0 - 1 in others else _texture([o for o in upper if o.bar == b0 - 1])
    row["the bar after"] = "another topic" if b1 + 1 in others else _texture([o for o in upper if o.bar == b1 + 1])
    return row


def _sonata(job: tuple) -> dict:
    db, movement, k, num, den = job
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    found = _read(db, movement)
    labels = [tuple(r) for r in conn.execute(_LABELS, (movement,))]
    marks = conn.execute(_MARKS, (movement,)).fetchall()
    split = _double_bar_tick([(int(m), int(t), n) for m, t, n in conn.execute(_MEASURES, (movement, movement))])
    end = conn.execute(_END, (movement,)).fetchone()[0]
    rec: dict = {"K": int(k), "metre": f"{num}/{den}", "bars": max(o.bar for o in found), "staves": {}}
    for staff in (UPPER, LOWER):
        line = [o for o in found if o.staff == staff]
        runs = zigzag_runs(line)
        ps = pieces(line, runs)
        ts = topics(ps, bar_ticks=WHOLE * num // den)
        good = [t for t in ts if t.qualifies]
        rec["staves"][staff] = {
            "runs": len(runs), "pieces": len(ps), "topics": len(ts), "good": len(good),
            "topic_rows": [{"notes": t.notes, "spacing": t.spacing, "runs": len(t.pieces), "qualifies": t.qualifies,
                            "bars": sorted({o.bar for p in t.pieces for o in p.notes}),
                            "first_bar": t.pieces[0].notes[0].bar, "last_bar": t.pieces[-1].notes[-1].bar} for t in ts],
            "segments": [s for t in good for p in t.pieces if len(p.notes) >= _SEGMENT_MIN
                         for s in _segment_rows(p, labels, staff)],
            "placement": [_placement(t, found, labels, marks, split, end, (labels[0][4], labels[0][5]),
                                     {o.bar for u in good if u is not t for p in u.pieces for o in p.notes})
                          for t in good] if staff == UPPER else []}
    return rec


def _line(title: str, counter: Counter, top: int = 8) -> str:
    total = sum(counter.values()) or 1
    return f"  {title}: " + ", ".join(f"{k} {v / total:.0%}" for k, v in counter.most_common(top))


def _report_counts(recs: list[dict]) -> None:
    for staff in (UPPER, LOWER):
        s = [r["staves"][staff] for r in recs]
        good = [t for r in s for t in r["topic_rows"] if t["qualifies"]]
        print(f"{_STAFF_NAME[staff]}: {sum(r['runs'] for r in s)} zigzag runs -> {sum(r['pieces'] for r in s)} pieces "
              f"(alone in the hand, not trills) -> {sum(r['topics'] for r in s)} topics, {len(good)} qualifying "
              f"({sum(t['notes'] for t in good)} notes) in {sum(1 for r in s if r['good'])} of {len(recs)} sonatas; "
              f"topic notes median {statistics.median(t['notes'] for t in good) if good else 0}")


def _report_ear(recs: list[dict]) -> None:
    heard: dict[int, set[int]] = {r["K"]: {b for t in r["staves"][UPPER]["topic_rows"] if t["qualifies"]
                                          for b in t["bars"]} for r in recs}
    hit = sum(len(bars & heard.get(k, set())) for k, bars in _HEARD.items())
    total = sum(len(bars) for bars in _HEARD.values())
    print(f"\nAgainst his ear: {hit} of {total} heard bars found ({hit / total:.0%})")
    for k, bars in _HEARD.items():
        miss = sorted(bars - heard.get(k, set()))
        print(f"  K{k}: {len(bars) - len(miss)}/{len(bars)}" + (f", missing {miss}" if miss else ""))
    for k, bars in _REJECTED.items():
        wrong = sorted(bars & heard.get(k, set()))
        print(f"  K{k} (rejected): " + (f"WRONGLY found {wrong}" if wrong else "correctly not found"))


def _report_rules(recs: list[dict], staff: int) -> None:
    segs = [s for r in recs for s in r["staves"][staff]["segments"]]
    print(f"\n{_STAFF_NAME[staff]} rules -- {len(segs)} segments of the qualifying pieces")
    print(_line("rule", Counter(s["rule"] for s in segs)))
    print(_line("direction", Counter(s["direction"] for s in segs)))
    print(_line("opens on", Counter("A (upper)" if s["upper_first"] else "B (lower)" for s in segs)))
    print(_line("A-B distance", Counter(_gen(d) for s in segs for d in s["dist"])))
    by = defaultdict(list)
    for s in segs:
        by[s["rule"]].append(s)
    for rule, ss in by.items():
        print(f" {rule}: {len(ss)} segments, length median {statistics.median(s['n'] for s in ss)} notes")
        if rule == "arpeggio":
            for t in ("A", "B"):
                print(_line(f"tune {t} chord member", Counter(r for s in ss for r in s["troles"][t])))
            print(_line("tune moves", Counter(_signed(y - x) for s in ss for t in "AB"
                                               for x, y in zip(s["tunes"][t], s["tunes"][t][1:]))))
        if rule == "pair sequence":
            cells = Counter(_signed(s["lv"][k + 1] - s["lv"][k]) for s in ss for k in range(0, s["n"] - 1, 2))
            moves = Counter(_signed(s["lv"][2] - s["lv"][0]) for s in ss)
            print(_line("cell", cells))
            print(_line("the cell moves by", moves))
        if rule == "pedal":
            hold = Counter("A (upper) holds" if len(set(s["tunes"]["A"])) == 1 else "B (lower) holds" for s in ss)
            deg = Counter(f"degree {(s['tunes']['A' if len(set(s['tunes']['A'])) == 1 else 'B'][0] % 7) + 1}" for s in ss)
            print(_line("which tune holds", hold))
            print(_line("held note", deg))
        if rule == "chord + stepping":
            who = Counter("B (lower) on chord tones" if all(r != "other" for r in s["troles"]["B"]) else
                          "A (upper) on chord tones" for s in ss)
            print(_line("which tune takes the chord tones", who))


def _report_placement(recs: list[dict]) -> None:
    rows = [p for r in recs for p in r["staves"][UPPER]["placement"]]
    print(f"\nRH placement -- {len(rows)} qualifying topics")
    per = [r["staves"][UPPER]["good"] for r in recs if r["staves"][UPPER]["good"]]
    cover = [len({b for t in r["staves"][UPPER]["topic_rows"] if t["qualifies"] for b in t["bars"]}) / r["bars"]
             for r in recs if r["staves"][UPPER]["good"]]
    print(f"  topics per sonata (those with any): median {statistics.median(per)}; bars inside topics: median "
          f"{statistics.median(cover):.0%}")
    halves = [p["pos_half"] for p in rows if "pos_half" in p]
    print("  in its half, by quarter: " + ", ".join(
        f"Q{q + 1} {sum(1 for x in halves if min(3, int(4 * x)) == q) / len(halves):.0%}" for q in range(4)))
    for key in ("half", "phrase third", "next cadence", "leads into a cadence (within a bar)", "key area",
                "harmony at the start", "the bar before", "the bar after"):
        print(_line(key, Counter(p[key] for p in rows if key in p)))


def _write_csv(recs: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["K", "staff", "metre", "first_bar", "last_bar", "notes", "spacing_steps", "runs", "qualifies"])
        for r in recs:
            for staff in (UPPER, LOWER):
                for t in r["staves"][staff]["topic_rows"]:
                    w.writerow([r["K"], _STAFF_NAME[staff], r["metre"], t["first_bar"], t["last_bar"], t["notes"],
                                t["spacing"], t["runs"], t["qualifies"]])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--csv", default=None, help="write every topic, both staves, here")
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k), int(n), int(d)) for m, k, n, d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        recs = sorted(pool.map(_sonata, jobs), key=lambda r: r["K"])
    _report_counts(recs)
    _report_ear(recs)
    for staff in (UPPER, LOWER):
        _report_rules(recs, staff)
    _report_placement(recs)
    if args.csv:
        _write_csv(recs, Path(args.csv))


if __name__ == "__main__":
    main()
