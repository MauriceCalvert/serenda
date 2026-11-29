"""Which episode realiser sounds outside the band the plan gives it? (#0518)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_episode_band_overflow.py <output-prefix>

Reads composed pieces under `output/<prefix>_*`: attributes each episode BAR to the realiser the
trace names for its reps (`L2e Episode bar N (rep R, ...): realised by ...`), and measures how
many of that bar's notes sit outside the episode's planned band (`L2 Episode ... band v0=(lo,hi)`).
A bar whose reps use more than one realiser is counted in the total and left out of the
apportionment, because the trace cannot split its notes between them.

Mechanical only -- it reports where the notes are, never whether they belong there. It exists
because #0518's first diagnosis was wrong (it read the band as a bound the renderers are given,
when the certified arpeggio takes its own from the voice's realised seam pitches), and the thing
that corrected it was apportioning the number rather than arguing about it.
"""  # lawcheck: M008 a measurement script -- one function per statistic
import csv
import pathlib
import re
import statistics
import sys
from collections import defaultdict

_REALISED = re.compile(r'L2e Episode bar (\d+) \(rep \d+,[^)]*\): realised by ([^(\n]+)')
_EPISODE = re.compile(r'L2 Episode bars (\d+)-(\d+) .*band ((?:v\d+=\(-?\d+,-?\d+\) ?)+)')
_BAND = re.compile(r'v(\d+)=\((-?\d+),(-?\d+)\)')
_KINDS = ('certified arpeggio', 'certified exchange', 'transform', 'joint solve',
          'pedal', 'chord', 'tail')


def realiser_kind(name: str) -> str:
    """The trace's realiser phrase reduced to one of the known kinds."""
    lowered: str = name.strip().lower()
    for tag in _KINDS:
        if tag in lowered:
            return tag
    return lowered.split()[0]


def planned_bands(text: str) -> dict[tuple[int, int], tuple[int, int]]:
    """(bar, voice) -> the episode band covering that bar, off the `L2 Episode` lines."""
    out: dict[tuple[int, int], tuple[int, int]] = {}
    for first, last, blob in _EPISODE.findall(text):
        for voice, lo, hi in _BAND.findall(blob):
            for bar in range(int(first), int(last) + 1):
                out[(bar, int(voice))] = (int(lo), int(hi))
    return out


def sounded(note_path: pathlib.Path) -> dict[tuple[int, int], list[int]]:
    """(bar, voice) -> the pitches that sounded there."""
    out: dict[tuple[int, int], list[int]] = defaultdict(list)
    with note_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[(int(row["bar"]), int(row["track"]))].append(int(row["midi"]))
    return out


def report(prefix: str) -> None:
    """Print the apportionment over every composed piece matching *prefix*."""
    by_kind: dict[str, list[float]] = defaultdict(list)
    overall: list[float] = []
    mixed: int = 0
    for folder in sorted(pathlib.Path("output").glob(prefix + "_*")):
        traces, notes = list(folder.glob("*.trace")), list(folder.glob("*.note"))
        if not traces or not notes:
            continue
        text: str = traces[0].read_text(encoding="utf-8", errors="replace")
        bands, heard = planned_bands(text), sounded(notes[0])
        kinds: dict[int, set[str]] = defaultdict(set)
        for bar, name in _REALISED.findall(text):
            kinds[int(bar)].add(realiser_kind(name))
        for bar, bar_kinds in kinds.items():
            for voice in (0, 1):
                if (bar, voice) not in bands or (bar, voice) not in heard:
                    continue
                low, high = bands[(bar, voice)]
                pitches = heard[(bar, voice)]
                share = sum(1 for p in pitches if p < low or p > high) / len(pitches)
                overall.append(share)
                if len(bar_kinds) == 1:
                    by_kind[next(iter(bar_kinds))].append(share)
                else:
                    mixed += 1
    print(f"{'realiser':<22} {'bar-voices':>10}  outside the episode's own band")
    for kind, shares in sorted(by_kind.items(), key=lambda kv: -statistics.mean(kv[1])):
        print(f"{kind:<22} {len(shares):>10}  {100 * statistics.mean(shares):>5.0f}%")
    assert overall, f"no composed piece under output/{prefix}_*"
    print(f"\nall episode bar-voices: {len(overall)}, "
          f"{100 * statistics.mean(overall):.0f}% outside ({mixed} in mixed-realiser bars)")


report(prefix=sys.argv[1] if len(sys.argv) > 1 else "ap")
