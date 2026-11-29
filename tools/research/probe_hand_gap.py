"""Our per-bar inter-hand gap, on the basis Bach's own mine uses (#0521).

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_hand_gap.py <output-prefix> <label>

It globs `output/<output-prefix>_*` and reads ONE piece per directory, so compose the sweep with
a distinct `--out output/<prefix>_<key><seed>` per piece, never all of them into one folder.
`<label>` is the name printed on the result row.

`data/mined/<slice>/register_frame.yaml` carries a `gap_q` per movement -- the per-bar
(upper minus lower) p10/p50/p90 of Bach's two hands, `mine_register_m1.measure`. This computes
the same statistic over composed pieces so the two are comparable: bar -> MEAN midi per hand
(`mine_register_common.per_bar_centres`, not a median), and the close window plus the final
cadence bar dropped, exactly as that mine drops them.

It exists because the comparison it makes overturned a campaign premise. #0466 held that the
invention's hands lurch and that a register PLAN should steady them. Measured: Bach's own gap
swings about 14 semitones within a single invention, master lands inside half a semitone of him
at p10 and p50 (1.8 NARROW at p90), and seating the entries from the plan moved p10 and p50 about
two semitones WIDER. Two marginals cannot reproduce a joint distribution -- which is #0521.

Read the result SIGNED, never rounded: on p90 and on the within-piece spread -- the two
statistics master misses by most -- the plan-seated build is the CLOSER of the two. The target is
real and falsifiable and it does NOT rank the two candidates, which is why #0521 carries a
direction ruling rather than a build.

Mechanical only: it reports where the hands are, never whether they belong there.
"""  # lawcheck: M008 a measurement script -- one function per statistic
import csv, pathlib, re, statistics, sys
from collections import defaultdict
_LEAD_IN = 3
def one(folder):
    notes, traces = list(folder.glob('*.note')), list(folder.glob('*.trace'))
    if not notes or not traces: return None
    text = traces[0].read_text(encoding='utf-8', errors='replace')
    m = re.search(r'L1 Plan: (\d+) bars', text)
    if not m: return None
    total = int(m.group(1))
    drop = set(range(total - _LEAD_IN, total + 1))
    by = defaultdict(list)
    for r in csv.DictReader(open(notes[0], encoding='utf-8')):
        if int(r['bar']) not in drop:
            by[(int(r['bar']), int(r['track']))].append(int(r['midi']))
    centres = {k: statistics.mean(v) for k, v in by.items()}
    bars = {b for b, _ in centres}
    gaps = [centres[(b, 0)] - centres[(b, 1)] for b in sorted(bars)
            if (b, 0) in centres and (b, 1) in centres]
    if len(gaps) < 4: return None
    q = statistics.quantiles(gaps, n=10, method='inclusive')
    return (q[0], statistics.median(gaps), q[8])
assert len(sys.argv) == 3, (
    f"probe_hand_gap needs <output-prefix> <label>, got {sys.argv[1:]} -- e.g. "
    f"`probe_hand_gap.py f0521 master` over output/f0521_C1000, output/f0521_C1001, ...")
rows = [r for d in sorted(pathlib.Path('output').glob(sys.argv[1] + '_*')) for r in [one(d)] if r]
assert rows, f"probe_hand_gap: no readable piece under output/{sys.argv[1]}_* (one piece per directory)"
p10 = [r[0] for r in rows]; p50 = [r[1] for r in rows]; p90 = [r[2] for r in rows]
print(f"{sys.argv[2]:<12} n={len(rows):>2}   p10 {statistics.median(p10):>5.1f}"
      f"   p50 {statistics.median(p50):>5.1f}   p90 {statistics.median(p90):>5.1f}"
      f"   spread {statistics.median([h-l for h,l in zip(p90,p10)]):>5.1f}")
