# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""How often does a composed line RESTATE the pitch it just sounded? The census behind #0491.

Read-then-report over a composed ``.note``. A RUN is a maximal stretch of consecutive onsets
sounding one pitch; a run of length L contributes L-1 repeat LINKS. An onset that sounds more than
one pitch (the solo line's final chord) is a sonority, not a restatement, and breaks every run.

The open string is the corpus's own discriminator (#0491): all six of BWV 1007/1008/1009's runs of
three are on the open A, and a STOPPED pitch never sounds three times running in 2283 onsets. It is
read here from the instrument file's own bow geometry -- ``data/instruments/<name>.yaml``,
``actuators[].reach.strings`` -- never named again in this tool.

Bach's numbers are #0491's and are NOT re-derived here: over BWV 1007/1008/1009, 25 links in 2280
(0.0110), 18 of 2283 onsets inside a run of three or more, longest run 3, and 0 of 6 three-runs on
a stopped pitch.

Usage:
    .venv/Scripts/python tools/research/probe_repeat_runs.py output/f0491/base/*.note
"""
import argparse
import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import yaml

_INSTRUMENTS: Path = Path(__file__).resolve().parents[2] / "data" / "instruments"
_LONG_RUN: int = 3              # the run length #0491's spine scopes to the open string
_BACH: str = ("Bach (#0491, not re-derived): 25 links / 2280 = 0.0110; 18 / 2283 onsets inside a "
              "run of 3+; longest run 3; 0 of 6 three-runs on a stopped pitch.")


@dataclass(frozen=True)
class Run:
    """One maximal run of onsets on a single pitch: where it starts, how long, on what."""
    bar:    int
    beat:   float
    midi:   int
    length: int

    @property
    def on_the_beat(self) -> bool:
        """Whether it opens on the FIRST onset of a beat (BWV 1012's elevenfold habit, #0491)."""
        return self.beat == int(self.beat)


@dataclass(frozen=True)
class Census:
    """One piece's repeat census."""
    name:   str
    notes:  int
    onsets: int
    runs:   tuple[Run, ...]

    @property
    def links(self) -> int:
        return sum(one.length - 1 for one in self.runs)

    @property
    def long_runs(self) -> tuple[Run, ...]:
        return tuple(one for one in self.runs if one.length >= _LONG_RUN)

    @property
    def in_long(self) -> int:
        return sum(one.length for one in self.long_runs)


def open_strings(*, instrument: str) -> frozenset[int]:
    """The instrument's open-string MIDI, from its own bow geometry."""
    path: Path = _INSTRUMENTS / f"{instrument}.yaml"
    assert path.is_file(), f"{path}: no such instrument file"
    data: dict = yaml.safe_load(path.read_text(encoding="utf-8"))
    found: set[int] = set()
    for actuator in data["actuators"]:
        reach: dict = actuator.get("reach") or {}
        found.update(int(midi) for midi in (reach.get("strings") or {}).values())
    assert found, f"{path}: declares no open strings; this census needs a bowed body"
    return frozenset(found)


def groups(*, note: Path) -> list[tuple[int, float, tuple[int, ...]]]:
    """The piece's onsets in order, each as `(bar, beat, the pitches sounding)`."""
    with note.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows, f"{note}: no notes"
    found: dict[str, tuple[int, float, list[int]]] = {}
    for row in rows:
        seen = found.setdefault(row["offset"], (int(row["bar"]), float(row["beat"]), []))
        seen[2].append(int(row["midi"]))
    return [(bar, beat, tuple(midis)) for bar, beat, midis in found.values()]


def runs_of(*, note: Path) -> Census:
    """One piece's whole census. A multi-pitch onset breaks the run it would otherwise join."""
    onsets = groups(note=note)
    found: list[Run] = []
    run: list[tuple[int, float, tuple[int, ...]]] = []
    for one in onsets + [(0, 0.0, ())]:
        joins = bool(run) and len(one[2]) == 1 and len(run[-1][2]) == 1 and one[2] == run[-1][2]
        if not joins:
            if len(run) > 1:
                found.append(Run(bar=run[0][0], beat=run[0][1], midi=run[0][2][0], length=len(run)))
            run = []
        run.append(one)
    return Census(name=note.stem, notes=sum(len(one[2]) for one in onsets), onsets=len(onsets),
                  runs=tuple(found))


def report(*, found: list[Census], opens: frozenset[int]) -> None:
    """The census table, one row per piece, then the pooled verdict against Bach's."""
    print(f"{'piece':30} {'notes':>6} {'links':>6} {'per_note':>9} {'in3+':>5} {'share3+':>8} "
          f"{'longest':>7} {'stopped3+':>9}")
    for one in found:
        stopped = sum(1 for r in one.long_runs if r.midi not in opens)
        longest = max((r.length for r in one.runs), default=1)
        print(f"{one.name:30} {one.notes:6} {one.links:6} {one.links / one.notes:9.4f} "
              f"{one.in_long:5} {one.in_long / one.notes:8.4f} {longest:7} {stopped:9}")
    notes = sum(one.notes for one in found)
    links = sum(one.links for one in found)
    longs = [r for one in found for r in one.long_runs]
    in_long = sum(one.in_long for one in found)
    print(f"\npooled: {links} links / {notes} notes = {links / notes:.4f}; "
          f"{in_long} / {notes} onsets inside a run of {_LONG_RUN}+ = {in_long / notes:.4f}; "
          f"longest run {max((r.length for one in found for r in one.runs), default=1)}")
    print(f"        runs of {_LONG_RUN}+: {len(longs)}, of which "
          f"{sum(1 for r in longs if r.midi not in opens)} on a STOPPED pitch and "
          f"{sum(1 for r in longs if r.on_the_beat)} opening on a beat")
    print(f"        run lengths: {dict(sorted(Counter(r.length for one in found for r in one.runs).items()))}")
    print(_BACH)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("notes", nargs="+", type=Path, help="composed .note files")
    parser.add_argument("--instrument", default="cello", help="instrument file naming the open strings")
    args = parser.parse_args()
    report(found=[runs_of(note=one) for one in args.notes],
           opens=open_strings(instrument=args.instrument))


if __name__ == "__main__":
    main()
