"""Do consecutive units of a sequence OVERLAP in register, in Bach and in ours? (#0414)

    PYTHONPATH=. .venv/Scripts/python.exe tools/probe_sequence_joint_register.py <output-prefix>

ONE statistic, both corpora, so the comparison is like for like. A UNIT is the thing a sequence
repeats: one BAR of a mined sequence run for Bach (`data/mined/<slice>/sequence_spans.yaml` says
where the runs are, `decorated/` holds the notes and `piece/` names the work), one episode
REPETITION for us (the trace's `L2e Episode bar N (rep R, ... span A-B): realised by ...`). At each
joint between adjacent units it asks whether the two units' pitch ranges in that voice OVERLAP --
and, when they do not, how wide the hole is and whether ONE OCTAVE of correction would close it.

It exists because `probe_episode_seam_leap.py` measures REP 0 only, which is why #0414's first
pass attributed the fault to the episode's entry seam and missed that four of Bob's five named
leaps in duetto G/1005 are INTERNAL joints (rep k -> rep k+1). Measured 2026-09-21 on eight
pieces (duetto G/1005 + C/1014,1016,1019 + G/1002, invention G/1000-1001, sinfonia C/1000):

| consecutive units, one voice | Bach duetti | Bach inventions | ours |
|---|---|---|---|
| registers OVERLAP            | 91.1% (326/358) | 94.1% (447/475) | 80.8% (455/563) |
| DISJOINT, median hole        | 2 st | 2 st | 3 st |
| DISJOINT, widest hole        | 11 st | 10 st | 18 st |

Bach's register travel happens INSIDE the unit, so the units interlock; ours happens at the joint.
And the hole is an OCTAVE, not a drift: 25 of 49 large joints (>= 9 st, both units >= 3 notes) put
the incoming figure exactly one octave from where it would overlap the outgoing one by 2 st or
more. The rate splits by whose authority seats the unit -- a joint where the REALISER CHANGES is
disjoint about half the time (arpeggio <-> exchange, 13/26 and 13/24) against about a sixth when
it does not (14-17%), because the two realisers seat from unrelated register authorities.

Mechanical only: it reports where the registers are, never whether they belong there.
"""
# lawcheck: M008 a measurement script, one function per statistic, reporting a comparison that
# only means anything if BOTH corpora are read by the SAME code -- splitting it would put the
# two sides in different modules, which is the thing it exists to avoid. It sat at exactly 80
# by luck; adding the __main__ guard its ten siblings carry cost one statement and tipped it.
# Every function stays inside the 30-statement function cap on its own terms.
  # lawcheck: M008 a measurement script -- one function per statistic
from __future__ import annotations

import csv
import re
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import yaml

# A hole this wide or wider is a real interlock once an octave is taken off it: Bach's disjoint
# joints sit at a median hole of 2 semitones, so 2 is where "they touch" becomes "they overlap".
_INTERLOCK_SEMITONES: int = 2
# A unit of fewer notes than this has no register to speak of -- its range is a point, and the
# octave test would pass on any of them.
_MIN_UNIT_NOTES: int = 3
# Below this the joint is inside the one-octave band the carrier voices in; at or above it the ear
# hears a leap rather than a step, which is the class Bob names.
_LARGE_JOINT_SEMITONES: int = 9

_SEMITONE: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_PITCH = re.compile(r"^([A-G])([#b]*)(-?\d+)$")
_BAR = re.compile(r"^-- bar\s+(\d+)\s")
_VOICE = re.compile(r"^\s+([SATB]):\s+(.*)$")
_WORK = re.compile(r"(BWV \d+)")
_REP = re.compile(
    r"L2e Episode bar (\d+) \(rep (\d+),.*span ([-\d/]+)-([-\d/]+)\): realised by ([^(\n]+)")
_EPISODE = re.compile(r"L2 Episode bars (\d+)-(\d+) ")
_KINDS: tuple[str, ...] = ("certified arpeggio", "certified exchange", "compound carrier",
                           "transform", "joint solve")


def midi_of(token: str) -> int:
    """The MIDI number of a decorated file's pitch token (`A#4`, `Eb3`)."""
    assert (m := _PITCH.match(token)) is not None, f"unparsable pitch {token!r} in the corpus"
    return (12 * (int(m.group(3)) + 1) + _SEMITONE[m.group(1)]
            + sum(1 if c == "#" else -1 for c in m.group(2)))


def hole(lower: list[int], upper: list[int]) -> int:
    """The semitone gap between two units' pitch ranges -- 0 when they overlap at all."""
    return 0 if max(lower) >= min(upper) and max(upper) >= min(lower) else (
        min(upper) - max(lower) if min(upper) > max(lower) else min(lower) - max(upper))


def octave_would_interlock(lower: list[int], upper: list[int]) -> bool:
    """Whether shifting *upper* one octave toward *lower* overlaps them by `_INTERLOCK_SEMITONES`."""
    shift: int = 12 if min(upper) < min(lower) else -12
    return (min(max(lower), max(upper) + shift) - max(min(lower), min(upper) + shift)
            >= _INTERLOCK_SEMITONES)


def decorated_bars(path: Path) -> dict[int, dict[str, list[int]]]:
    """bar -> voice letter -> the bar's MIDI numbers, off one `decorated/<id>.txt`."""
    out: dict[int, dict[str, list[int]]] = {}
    bar: int = -1
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        header, voiced = _BAR.match(line), _VOICE.match(line)
        if header:
            bar = int(header.group(1))
            out[bar] = {}
        elif voiced and bar > 0:
            out[bar][voiced.group(1)] = [midi_of(t.split(":")[0]) for t in voiced.group(2).split()]
    return out


def bach_holes(slice_name: str) -> list[int]:
    """The register hole at every joint between adjacent bars of a mined sequence run, one voice."""
    root: Path = Path("data/mined") / slice_name
    spans = yaml.safe_load((root / "sequence_spans.yaml").read_text(encoding="utf-8"))
    named = {_WORK.search(p.read_text(encoding="utf-8").splitlines()[0]).group(1):  # type: ignore[union-attr]
             decorated_bars(root / "decorated" / p.name)
             for p in sorted((root / "piece").glob("*.txt"))}
    holes: list[int] = []
    for work, data in spans["per_work"].items():
        bars = named.get(_WORK.search(work).group(1), {})  # type: ignore[union-attr]
        for first, length, _step in data["runs_2"]:
            for voice in ("S", "A", "T", "B"):
                units = [bars.get(first + i, {}).get(voice, []) for i in range(length)]
                holes += [hole(a, b) for a, b in zip(units, units[1:]) if a and b]
    return holes


def our_joints(folder: Path) -> list[tuple[str, str, int, list[int], list[int]]]:
    """(piece, `before -> after` realiser pair, hole, the two units' MIDI numbers) per rep joint."""
    traces, notes = list(folder.glob("*.trace")), list(folder.glob("*.note"))
    if not traces or not notes:
        return []
    text: str = traces[0].read_text(encoding="utf-8", errors="replace")
    # each rep's realiser phrase reduced to one of the known kinds, the trace's own words
    reps = sorted((Fraction(a), Fraction(b),
                   next((n for n in _KINDS if n in k.strip().lower()), k.strip().lower().split()[0]))
                  for _bar, _r, a, b, k in _REP.findall(text))
    with notes[0].open(encoding="utf-8") as fh:
        rows = sorted((Fraction(r["offset"]), int(r["track"]), int(r["midi"]))
                      for r in csv.DictReader(fh))
    out: list[tuple[str, str, int, list[int], list[int]]] = []
    for first, last in [(int(a), int(b)) for a, b in _EPISODE.findall(text)]:
        inside = [r for r in reps if Fraction(first - 1) <= r[0] < Fraction(last)]
        for voice in (0, 1):
            for (a0, a1, k0), (b0, b1, k1) in zip(inside, inside[1:]):
                lo = [m for o, t, m in rows if t == voice and a0 <= o < a1]
                hi = [m for o, t, m in rows if t == voice and b0 <= o < b1]
                if lo and hi:
                    out.append((folder.name, f"{k0} -> {k1}", hole(lo, hi), lo, hi))
    return out


def line(label: str, holes: list[int]) -> str:
    """One corpus's overlap rate and hole width, the single comparable statistic."""
    assert (wide := [h for h in holes if h > 0]), f"{label}: every joint overlaps -- check the input"
    return (f"{label:<22} {len(holes):>4} joints  "
            f"overlap {100 * (len(holes) - len(wide)) / len(holes):5.1f}%  "
            f"disjoint {len(wide):>3} (median hole {statistics.median(wide):.0f}st, max {max(wide)}st)")


def report(prefix: str) -> None:
    """Bach's slices and our composed pool on the same statistic, then the octave-flip share."""
    for slice_name in ("duetti", "inventions"):
        print(line(f"BACH {slice_name}", bach_holes(slice_name)))
    rows = [r for d in sorted(Path("output").glob(prefix + "*")) for r in our_joints(d)]
    assert rows, f"no composed piece with a trace and a .note under output/{prefix}*"
    print(line(f"OURS {prefix}", [r[2] for r in rows]))
    by_pair: dict[str, list[int]] = defaultdict(list)
    for _piece, pair, gap, _lo, _hi in rows:
        by_pair[pair].append(gap)
    print(f"\n  {'rep k -> rep k+1 realiser':<48} {'joints':>6} {'disjoint':>10}")
    for pair, gaps in sorted(by_pair.items(), key=lambda kv: -len(kv[1])):
        apart: int = sum(1 for g in gaps if g > 0)
        print(f"  {pair:<48} {len(gaps):>6} {apart:>5} ({100 * apart / len(gaps):>3.0f}%)")
    large = [r for r in rows if min(len(r[3]), len(r[4])) >= _MIN_UNIT_NOTES
             and abs(r[4][0] - r[3][-1]) >= _LARGE_JOINT_SEMITONES]
    flips = [r for r in large if octave_would_interlock(r[3], r[4])]
    print(f"\n  joints of >= {_LARGE_JOINT_SEMITONES}st between units of >= {_MIN_UNIT_NOTES} notes:"
          f" {len(large)}, of which {len(flips)} ({100 * len(flips) / len(large):.0f}%) would overlap"
          f" by >= {_INTERLOCK_SEMITONES}st if the incoming figure moved ONE OCTAVE\n    "
          + "\n    ".join(f"{p:<26} {min(lo)}-{max(lo)} then {min(hi)}-{max(hi)} "
                          f"({hi[0] - lo[-1]:+d})  [{pair}]"
                          for p, pair, _g, lo, hi in sorted(
                              flips, key=lambda r: -abs(r[4][0] - r[3][-1]))[:10]))



if __name__ == "__main__":
    report(prefix=sys.argv[1] if len(sys.argv) > 1 else "du")
