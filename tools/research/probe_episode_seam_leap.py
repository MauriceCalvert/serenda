"""How far does an episode's FIRST rep leap from the stamp it follows, per realiser? (#0414)

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_episode_seam_leap.py <output-prefix>

It globs `output/<prefix>_*` and reads ONE piece per directory, so compose the sweep with a
distinct `--out output/<prefix>_<key><seed>` per piece. For every episode it takes the realiser
the trace names for REP 0 (`L2e Episode bar N (rep 0, ...): realised by ...`) and measures each
voice's leap from its own last note before the episode to its own first note inside it.

It exists because #0414's Chaz attribution named a mechanism -- *"the certified exchange seats
its register afresh at the episode's first rep, and nothing bounds the leap from the stamp's last
note"* -- and left "whether it recurs across the duetto pool" unmeasured. It does. Measured
2026-09-21 on ten duetti (C/1014-1021) and twelve inventions (C/G/Am/Dm x 1000-1002):

| rep-0 realiser | duetto median / >12st | invention median / >12st |
|---|---|---|
| certified exchange | 5.0 / 6 of 32 | 5.0 / 1 of 8 |
| transform | 8.0 / 2 of 20 | 5.0 / 9 of 66 |
| certified arpeggio | 2.5 / 1 of 60 | 4.0 / 1 of 110 |

The split is not about which episodes each realiser gets: the CERTIFIED ARPEGGIO is the only
rep-0 realiser that reads the episode's arrival register at all
(`render_carrier_frame.register_frame`). The certified exchange seats at
`EpisodeSpec.opening_octave` and the transform reps at their own planner octaves -- both
predecessor-blind, which `register_authority.md` S1.2 names as the duetto-crash mechanism -- and
both leap.

**This measures REP 0 ONLY, and rep 0 is mostly not where the fault is** (#0414, 2026-09-21). Four
of the five leaps blind Bob named in duetto G/1005 are INTERNAL joints, rep k -> rep k+1, and at
those the certified arpeggio is disjoint as often as anything else -- so the split in the table
above is about the episode's entry seam, not about which realiser behaves. For the internal joints
read `tools/research/probe_sequence_joint_register.py`, which measures the same pieces against Bach.

Mechanical only: it reports where the seams are, never whether they belong there.
"""  # lawcheck: M008 a measurement script -- one function per statistic
import csv
import pathlib
import re
import statistics
import sys
from collections import defaultdict

_REP0 = re.compile(r'L2e Episode bar (\d+) \(rep 0,[^)]*\): realised by ([^(\n]+)')
_EPISODE = re.compile(r'L2 Episode bars (\d+)-(\d+) ')
_KINDS = ('certified arpeggio', 'certified exchange', 'compound carrier', 'transform',
          'joint solve', 'pedal', 'chord', 'tail')


def realiser_kind(name: str) -> str:
    """The trace's realiser phrase reduced to one of the known kinds."""
    lowered: str = name.strip().lower()
    for tag in _KINDS:
        if tag in lowered:
            return tag
    return lowered.split()[0]


def sounded(note_path: pathlib.Path) -> list[tuple[int, int, int]]:
    """(bar, voice, midi) for every note, in onset order."""
    with note_path.open(encoding="utf-8") as fh:
        rows = [(float(r["offset"]), int(r["bar"]), int(r["track"]), int(r["midi"]))
                for r in csv.DictReader(fh)]
    return [(bar, voice, midi) for _o, bar, voice, midi in sorted(rows)]


def seams(folder: pathlib.Path) -> list[tuple[str, int, int, str, int, int]]:
    """(piece, bar, voice, realiser, last-before, first-inside) for each episode's rep 0."""
    traces, notes = list(folder.glob("*.trace")), list(folder.glob("*.note"))
    if not traces or not notes:
        return []
    text: str = traces[0].read_text(encoding="utf-8", errors="replace")
    starts: set[int] = {int(a) for a, _b in _EPISODE.findall(text)}
    heard = sounded(notes[0])
    out: list[tuple[str, int, int, str, int, int]] = []
    for raw_bar, name in _REP0.findall(text):
        bar: int = int(raw_bar)
        if bar not in starts:
            continue
        for voice in sorted({v for _b, v, _m in heard}):
            before = [m for b, v, m in heard if v == voice and b < bar]
            inside = [m for b, v, m in heard if v == voice and b >= bar]
            if before and inside:
                out.append((folder.name, bar, voice, realiser_kind(name), before[-1], inside[0]))
    return out


def report(prefix: str) -> None:
    """Print the per-realiser seam-leap distribution over every composed piece matching."""
    rows = [r for d in sorted(pathlib.Path("output").glob(prefix + "_*")) for r in seams(d)]
    assert rows, f"no composed piece with a trace and a .note under output/{prefix}_*"
    by_kind: dict[str, list[int]] = defaultdict(list)
    for _piece, _bar, _voice, kind, lo, hi in rows:
        by_kind[kind].append(abs(hi - lo))
    print(f"{'rep-0 realiser':<22} {'seams':>6} {'median':>7} {'mean':>6} {'max':>5} {'>12st':>6}")
    for kind, vals in sorted(by_kind.items(), key=lambda kv: -statistics.mean(kv[1])):
        print(f"{kind:<22} {len(vals):>6} {statistics.median(vals):>7.1f} "
              f"{statistics.mean(vals):>6.1f} {max(vals):>5} "
              f"{sum(1 for x in vals if x > 12):>6}")
    print("\nlargest seams:")
    for piece, bar, voice, kind, lo, hi in sorted(rows, key=lambda r: -abs(r[5] - r[4]))[:12]:
        print(f"  {piece:<12} bar {bar:<3} v{voice}  {kind:<20} {lo:>3} -> {hi:>3} ({hi - lo:+d})")


report(prefix=sys.argv[1] if len(sys.argv) > 1 else "du")
