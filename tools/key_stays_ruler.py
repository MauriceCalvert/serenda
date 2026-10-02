# lawcheck: M008 a measurement report: one flat function per reading (Bach's held areas, our plan's, our sounding ones), cut apart they scatter away from the one table they build
"""The KEY-STAY ruler of the key plan (fingerprints charter item 33; `output/key_plan/design.md` in the key-plan
lane): how long a piece stays in one key between arrivals, read the same way on Bach and on our output.

  bach   canonical.db's `tKeyArea` per movement, read HELD exactly as `analysis.form.panel_layout` reads it (a new
         area only at an area of `MODULATE_MIN_BARS`+ bars in a new key, `held_arrivals` over
         `journey_stations.areas_from_rows`), with each interior area's length in bars and whether a PAC/IAC in its
         own key closes it (`tCadence`), grouped by METRE CLASS (a whole-note bar or not: the detector works in bars).
  plan   OUR planned key areas, off each `.trace`'s `L1 KeyJourney` and `L1 SeedForm: bars=` lines.
  sound  OUR sounding key areas: the SAME detector (`corpus.tools.canonical.interpret_keyarea.key_areas`) on the
         `.note`, read held the same way.

Interior = neither the first area nor the last. A diagnostic beside Bach's numbers, never a target.

  .venv\\Scripts\\python.exe tools\\key_stays_ruler.py bach --works 772-786 --corpus D:\\projects\\serenda\\corpus
  .venv\\Scripts\\python.exe tools\\key_stays_ruler.py plan <piece.trace> [...]
  .venv\\Scripts\\python.exe tools\\key_stays_ruler.py sound <piece.note> [...]
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import statistics
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Sequence

from analysis.form.journey_stations import areas_from_rows
from analysis.form.panel_layout import held_arrivals
from analysis.io.corpus_reader import open_ro
from corpus.tools.canonical.interpret_keyarea import key_areas

CLOSING_CADENCES = ("PAC", "IAC")
WHOLE_NOTE_BAR = "whole-note bar"
OTHER_BARS = "other"
_JOURNEY = re.compile(r"^L1 KeyJourney: (.+)$", re.MULTILINE)
_BODY = re.compile(r"^L1 SeedForm: bars=(\d+)", re.MULTILINE)


def held_spans(rows: Sequence[tuple[int, int, str]]) -> list[tuple[int, int]]:
    """The held areas partitioning the rows' bars at the held arrivals, as (first bar, last bar)."""
    areas = areas_from_rows(rows=list(rows))
    starts = [areas[0].bar_lo] + [b for b in held_arrivals(areas=areas) if b != areas[0].bar_lo]
    return list(zip(starts, [s - 1 for s in starts[1:]] + [areas[-1].bar_hi]))


def interior(spans: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
    return list(spans[1:-1])


def plan_spans(trace: str) -> list[tuple[int, int]]:
    """The plan's key areas from a `.trace`: each arrival to the bar before the next, the last to the body's end."""
    journey, body = _JOURNEY.search(trace), _BODY.search(trace)
    assert journey and body, "a .trace carries `L1 KeyJourney:` and `L1 SeedForm: bars=` lines; this one does not"
    starts = [int(token.rsplit("@", 1)[1]) for token in journey.group(1).split()]
    assert starts == sorted(starts) and starts[0] == 1, f"key arrivals {starts} must ascend from bar 1"
    return list(zip(starts, [s - 1 for s in starts[1:]] + [int(body.group(1))]))


def sound_rows(note: str) -> list[tuple[int, int, str]]:
    """The detector's `(bar_lo, bar_hi, key)` rows on a `.note`'s text."""
    lines = note.splitlines()
    head = lines[0].split(",")
    i_midi, i_dur, i_bar = head.index("midi"), head.index("duration"), head.index("bar")
    notes = [SimpleNamespace(midi=int(f[i_midi]), duration=float(f[i_dur]), bar=int(f[i_bar]))
             for f in (line.split(",") for line in lines[1:])]
    return [(a.bar_lo, a.bar_hi, a.key) for a in key_areas(notes)]


def summary(label: str, lengths: list[int], counts: list[int]) -> str:
    s = sorted(lengths)
    assert s, f"{label}: no interior area to summarise"
    return (f"== {label}: pieces {len(counts)}; interior areas/piece p50 {statistics.median(counts)}; interior bars "
            f"n={len(s)} p50 {statistics.median(s)} p90 {s[max(0, -(-9 * len(s) // 10) - 1)]} max {s[-1]}")


def bach(corpus: Path, works: Sequence[str]) -> None:
    conn: sqlite3.Connection = open_ro(str(corpus / "canonical.db"))
    by_class: dict[str, tuple[list[int], list[int], list[bool]]] = {}
    for number in works:
        mov, num, den = conn.execute(
            "select m.ID, m.time_num, m.time_den from tMovement m join tFile f on m.file = f.ID join tWork w on "
            "f.work = w.ID where w.catalog = 'BWV' and w.catalog_number = ? and m.preferred = 1", (number,)).fetchone()
        rows = conn.execute("select bar_lo, bar_hi, key from tKeyArea where movement = ? order by bar_lo",
                            (mov,)).fetchall()
        cadences = conn.execute("select bar, key from tCadence where movement = ? and type in (?, ?)",
                                (mov, *CLOSING_CADENCES)).fetchall()
        spans = held_spans(rows)
        keys = {lo: key for lo, _hi, key in rows}
        lengths, counts, closed = by_class.setdefault(WHOLE_NOTE_BAR if num == den else OTHER_BARS, ([], [], []))
        counts.append(len(interior(spans)))
        for lo, hi in interior(spans):
            lengths.append(hi - lo + 1)
            closed.append(any(lo <= bar <= hi + 1 and key == keys.get(lo) for bar, key in cadences))
        print(f"BWV {number} {num}/{den}: held areas {[hi - lo + 1 for lo, hi in spans]}")
    for cls, (lengths, counts, closed) in by_class.items():
        print(summary(f"Bach {cls}", lengths, counts) + f"; closed by their own PAC/IAC {sum(closed)} of {len(closed)}")


def ours(kind: str, paths: Sequence[str]) -> None:
    lengths, counts = [], []
    for path in paths:
        text = Path(path).read_text(encoding="utf-8")
        spans = plan_spans(text) if kind == "plan" else held_spans(sound_rows(text))
        counts.append(len(interior(spans)))
        lengths += [hi - lo + 1 for lo, hi in interior(spans)]
        print(f"{Path(path).stem}: {kind} areas {[hi - lo + 1 for lo, hi in spans]}")
    print(summary(f"ours {kind}", lengths, counts))


def _works(spec: str) -> list[str]:
    lo, _, hi = spec.partition("-")
    assert lo.isdigit() and (not hi or hi.isdigit()), f"--works takes N or N-M catalogue numbers, got {spec!r}"
    return [str(n) for n in range(int(lo), int(hi or lo) + 1)]


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="The key-stay ruler (module docstring).")
    ap.add_argument("kind", choices=("bach", "plan", "sound"))
    ap.add_argument("paths", nargs="*", help="plan: .trace files; sound: .note files")
    ap.add_argument("--works", help="bach: BWV numbers, N or N-M")
    ap.add_argument("--corpus", type=Path, help="bach: the MAIN checkout's corpus folder")
    ns = ap.parse_args(argv)
    if ns.kind == "bach":
        assert ns.works and ns.corpus, "bach needs --works and --corpus"
        bach(ns.corpus, _works(ns.works))
        return 0
    assert ns.paths, f"{ns.kind} needs one or more files"
    ours(ns.kind, ns.paths)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
