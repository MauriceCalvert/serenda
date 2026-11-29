"""Where does an episode repetition go SILENT in a voice? (#0439 class 1)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_episode_hole.py <output-prefix>

Reads composed pieces under `output/<prefix>_*`. Each `L2e Episode bar N (rep R, ... span A-B):
realised by PATH` trace line gives one repetition's exact span; for each voice the probe measures
the longest stretch inside that span during which nothing sounds, and reports it in sixteenths
alongside the realiser that produced the rep.

The unit is the REPETITION, not the bar, because a statement span is not a bar: #0439's own
measurement counted bars and so could not say which rep owned a hole. A rep is silent in a voice
when its material is shorter than its span -- a fragmented rep states n of the skeleton's notes
and still advances a whole statement -- so the statistic to read is `max hole` by realiser.

Mechanical only: it reports where nothing sounds, never whether the silence is wanted.
"""  # lawcheck: M008 a measurement script -- one function per statistic
import csv
import pathlib
import re
import sys
from collections import defaultdict
from fractions import Fraction

_REP = re.compile(
    r"L2e Episode bar (\d+) \(rep (\d+),[^)]*span ([-\d/]+)-([-\d/]+)\): realised by (.+)"
)
_SIXTEENTH = Fraction(1, 16)


def rep_spans(text: str) -> list[tuple[int, int, Fraction, Fraction, str]]:
    """(bar, rep, onset, end, realiser) for every repetition the trace names."""
    return [
        (int(bar), int(rep), Fraction(lo), Fraction(hi), path.strip())
        for bar, rep, lo, hi, path in _REP.findall(text)
    ]


def sounding(note_path: pathlib.Path) -> dict[int, list[tuple[Fraction, Fraction]]]:
    """voice -> its (onset, end) intervals, in onset order."""
    out: dict[int, list[tuple[Fraction, Fraction]]] = defaultdict(list)
    with note_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            onset: Fraction = Fraction(row["offset"])
            out[int(row["track"])].append((onset, onset + Fraction(row["duration"])))
    for voice in out:
        out[voice].sort()
    return out


def longest_hole(
    intervals: list[tuple[Fraction, Fraction]], lo: Fraction, hi: Fraction
) -> Fraction:
    """The longest stretch of [lo, hi) covered by no interval."""
    worst: Fraction = Fraction(0)
    cursor: Fraction = lo
    for onset, end in intervals:
        if end <= lo or onset >= hi:
            continue
        worst = max(worst, min(onset, hi) - cursor) if onset > cursor else worst
        cursor = max(cursor, min(end, hi))
    return max(worst, hi - cursor)


def report(prefix: str) -> None:
    """Print every rep whose silence reaches a beat, then the per-realiser worst."""
    by_realiser: dict[str, Fraction] = defaultdict(Fraction)
    counted: dict[str, int] = defaultdict(int)
    reps: int = 0
    for trace in sorted(pathlib.Path("output").glob(f"{prefix}_*/*.trace")):
        note: pathlib.Path = trace.with_suffix(".note")
        voices: dict[int, list[tuple[Fraction, Fraction]]] = sounding(note_path=note)
        for bar, rep, lo, hi, path in rep_spans(text=trace.read_text(encoding="utf-8")):
            reps += 1
            for voice, intervals in sorted(voices.items()):
                hole: Fraction = longest_hole(intervals=intervals, lo=lo, hi=hi)
                by_realiser[path] = max(by_realiser[path], hole)
                if hole < _SIXTEENTH * 4:
                    continue
                counted[path] += 1
                print(
                    f"{trace.parent.name:22} bar {bar:3} rep {rep} v{voice} "
                    f"hole {hole / _SIXTEENTH}/16 of span {hi - lo} -- {path}"
                )
    print(f"\n{reps} repetitions over {prefix}_*")
    for path in sorted(by_realiser):
        print(
            f"  max hole {str(by_realiser[path] / _SIXTEENTH):>5}/16  "
            f"({counted[path]} rep-voices at or over a beat)  {path}"
        )


if __name__ == "__main__":
    assert len(sys.argv) == 2, "usage: probe_episode_hole.py <output-prefix>"
    report(prefix=sys.argv[1])
