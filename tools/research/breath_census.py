# lawcheck: M008 analysis tool -- the breath report's census over a Q1 root: one measurement per composed piece through the module the driver traces (checker.breath_report), its per-genre table and its rows, printed as one report
"""breath_census -- the breath report over every composed piece of a Q1 root (docs/Tier4_Specs/breath_report.md).

    .venv\\Scripts\\python.exe tools\\research\\breath_census.py D:\\q1\\br1_after
    .venv\\Scripts\\python.exe tools\\research\\breath_census.py D:\\q1\\br1_after --pieces --json out.json

Every `<set>/<stem>.note` under the root (or `<stem>.note` in it: one compose's folder, as D/23's) is measured by
`checker.breath_report.measure_breath` -- the same module the driver runs beside its final gate and traces one line
of -- at its `.brief`'s `tempo_bpm` (the one clock) and metre:
the stretches of unbroken motion between interruptions (a runner rest of a quaver or more, a general hold of a felt
beat, an articulated arrival), from the start to the last attack. Read from the piece's own files, exact:

  * the notes: the `.note`'s columns as written (`checker.note_stream_reader.read_voices`, exact Fractions);
  * the plan's runner per bar: the `.trace`'s texture turns (`turn bA-B  runner vN`), the runner the driver passes
    (`driver_pipeline._runner_by_bar`); a piece whose trace names none (no texture preset) runs on the busiest voice;
  * the planned phrase breaths: the `.trace`'s `L2br Breath b<bar>: ... span <S> (...)` lines (stage BR), each
    landing a span before its barline; a trace with none planned none.

Printed: a table per genre over DISTINCT pieces (by the `.note`'s md5; the Q1 sets share composes) -- pieces, the
longest stretch's median and maximum in seconds, the pieces with a stretch past 30 s and past the 65 s ceiling, the
planned breaths and those MISSED (no interruption between landing and barline) -- then every piece's report line
(`--pieces`). `--json` writes one row per composed piece for a reader that compares (a gate's script). No genre is
labelled one arc (the BR design S12 Q3 is his, undecided). Read-only on the root; exit 0 always: a measurement, not a
gate.
"""
import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path
from statistics import median

import yaml

from checker.breath_report import BreathReport, breath_report_line, measure_breath
from checker.note_stream_reader import read_voices
from common.constants_breath import BREATH_AFTER_SECONDS, BREATH_CEILING_SECONDS
from planner.phrase_breath_trace import BREATH_TAG
from theory.metre import bar_length

# The trace's texture turn (the owner turns, flat and tree mode alike) and the BR breath line
# (`planner.phrase_breath_trace.breath_line`): the two plan facts the report reads that a `.note` does not carry.
_TURN = re.compile(r"turn b(\d+)-(\d+)\s+runner v(\d+)")
_BREATH = re.compile(re.escape(BREATH_TAG) + r"(\d+): \w+ at .*?; approach from .*?, span (\d+(?:/\d+)?) \(")


def runners_of(trace: str) -> dict[int, int] | None:
    """The plan's runner per bar from the trace's texture turns; None where it names none."""
    out = {bar: int(v) for lo, hi, v in _TURN.findall(trace) for bar in range(int(lo), int(hi) + 1)}
    return out or None


def planned_of(trace: str, bl: Fraction) -> tuple[tuple[int, Fraction, Fraction], ...]:
    """The planned phrase breaths (bar, landing, barline) from the trace's `L2br Breath b..` lines."""
    lines = [line[line.index(BREATH_TAG):] for line in trace.splitlines() if BREATH_TAG in line]
    found = [_BREATH.match(line) for line in lines]
    assert all(found), (f"breath_census: a breath line the census cannot read: "
                        f"{[line for line, m in zip(lines, found) if m is None][:1]} -- `planner.phrase_breath_trace` "
                        f"changed its format: update `_BREATH` to it")
    return tuple((int(m[1]), int(m[1]) * bl - Fraction(m[2]), int(m[1]) * bl) for m in found)


def measure(note: Path) -> tuple[dict, BreathReport]:
    """One composed piece's row and report."""
    brief = yaml.safe_load(note.with_suffix(".brief").read_text(encoding="utf-8"))
    metre = (int(brief["metre"][0]), int(brief["metre"][1]))
    trace_path = note.with_suffix(".trace")
    assert trace_path.is_file(), f"breath_census: {note} has no .trace beside it: the runner and the breaths are there"
    trace = trace_path.read_text(encoding="utf-8")
    voices = read_voices(note)
    surface = {v: tuple(sorted(((r.onset, r.duration, r.midi) for r in rows), key=lambda x: (x[0], x[2])))
               for v, rows in voices.items()}
    report = measure_breath(surface=surface, metre=metre, tempo_bpm=int(brief["tempo_bpm"]),
                            runner_by_bar=runners_of(trace), planned=planned_of(trace, bar_length(metre)))
    longest = max(report.stretches, key=lambda s: s.length)
    row = {"set": note.parent.name, "stem": note.stem, "genre": str(brief["genre"]), "seed": brief.get("seed"),
           "metre": f"{metre[0]}/{metre[1]}", "tempo_bpm": report.tempo_bpm,
           "md5": hashlib.md5(note.read_bytes()).hexdigest(), "longest_s": round(float(longest.seconds), 2),
           "longest_from": str(longest.start), "longest_bars": round(float(longest.length / bar_length(metre)), 2),
           "stretches": [[str(s.start), str(s.length), round(float(s.seconds), 2)] for s in report.stretches],
           "past_30_s": [round(float(s.seconds - BREATH_AFTER_SECONDS), 2) for s in report.stretches
                         if s.seconds > BREATH_AFTER_SECONDS],
           "over_ceiling": any(s.seconds > BREATH_CEILING_SECONDS for s in report.stretches),
           "planned": report.planned, "missed": list(report.missed)}
    return row, report


def table(rows: list[dict]) -> list[str]:
    """The per-genre table over distinct pieces (by md5)."""
    distinct = list({r["md5"]: r for r in rows}.values())
    out = ["genre | pieces | longest s median / max (piece) | past 30 s | over 65 s | planned | missed",
           "---|---|---|---|---|---|---"]
    for genre in sorted({r["genre"] for r in distinct}):
        rs = [r for r in distinct if r["genre"] == genre]
        top = max(rs, key=lambda r: r["longest_s"])
        out.append(f"{genre} | {len(rs)} | {median(r['longest_s'] for r in rs):.1f} / {top['longest_s']:.1f} "
                   f"({top['set']}/{top['stem']}) | {sum(1 for r in rs if r['past_30_s'])} | "
                   f"{sum(1 for r in rs if r['over_ceiling'])} | {sum(r['planned'] for r in rs)} | "
                   f"{sum(len(r['missed']) for r in rs)}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path, help="a Q1 root (<root>/<set>/<stem>.note) or a compose's folder "
                                            "(<root>/<stem>.note), each .note with its .brief and .trace beside")
    ap.add_argument("--pieces", action="store_true", help="print every piece's report line")
    ap.add_argument("--json", type=Path, default=None, help="write one row per composed piece here")
    a = ap.parse_args()
    notes = sorted(a.root.glob("*.note")) + sorted(a.root.glob("*/*.note"))
    assert notes, f"breath_census: no <stem>.note or <set>/<stem>.note under {a.root}: pass a Q1 root or a compose's"
    measured = [measure(note) for note in notes]
    rows = [row for row, _r in measured]
    print(f"breath census over {a.root}: {len(rows)} composed pieces, {len({r['md5'] for r in rows})} distinct\n")
    print("\n".join(table(rows)))
    if a.pieces:
        print("\n" + "\n".join(f"{row['set']}/{row['stem']}: {breath_report_line(rep)}" for row, rep in measured))
    if a.json is not None:
        a.json.write_text(json.dumps({"root": str(a.root), "pieces": rows}, indent=1), encoding="utf-8")
        print(f"\nrows written: {a.json}")


if __name__ == "__main__":
    main()
