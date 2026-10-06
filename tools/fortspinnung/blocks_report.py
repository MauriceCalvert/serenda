# lawcheck: M008 a measurement script (analysis tool, operator ruling 2026-08-18)
"""The sequenced-block dry run's report against its registered prediction (design_fortspinnung.md S8.12.2).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\blocks_report.py <dry-run json>
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

_ARGC: int = 2


def _row(r: dict) -> str:
    head = f"{r['piece']:<20} bar {r['bar']:>2} x{r['bars']} step {r['step']:>2} {r['device']:<16} {r['key']:<3}"
    if "skipped" in r:
        return f"{head} SKIPPED ({r['skipped']})"
    refusals = " ".join(f"{k}:{v}" for k, v in sorted(r["refusals"].items(), key=lambda kv: -kv[1]))
    return (f"{head} cand {r['candidates']:>4} lawful {r['lawful']:>4} (alone {r['lawful_alone']:>4}) "
            f"bass-fit {r['bass_fit']:>4} fitting {r['fitting']:>3} models {len(r['models']):>2}/"
            f"{len(r['fit_models'])} | {refusals}")


def main() -> None:
    assert len(sys.argv) == _ARGC, "usage: blocks_report.py <dry-run json>"
    data = json.loads(Path(sys.argv[1]).read_text())
    recs = [r for r in data["episodes"] if "skipped" not in r]
    for r in data["episodes"]:
        print(_row(r))
    n = len(recs)
    lawful = sum(1 for r in recs if r["lawful"])
    fitting = sum(1 for r in recs if r["fitting"])
    alone = sum(r["lawful_alone"] for r in recs)
    seam = (alone - sum(r["lawful"] for r in recs)) / alone if alone else 0.0
    kinds: Counter = Counter()
    for r in recs:
        kinds.update(r["refusals"])
    per_piece: dict[str, set] = defaultdict(set)
    for r in recs:
        per_piece[r["piece"]].update(r["models"])
    apb = [median(r["bass_attacks_per_beat"]) for r in recs if r["bass_attacks_per_beat"]]
    steps = [median(r["bass_steps"]) for r in recs if r["bass_steps"]]
    print(f"\nepisodes read {n} (skipped {len(data['episodes']) - n}); run {data['seconds']} s")
    print(f"P1 lawful >= 1: {lawful}/{n} = {lawful / n:.0%} (predicted >= 90%)")
    print(f"P2 lawful and fitting >= 1: {fitting}/{n} = {fitting / n:.0%} (predicted >= 70%)")
    print(f"   bass-fit only >= 1: {sum(1 for r in recs if r['bass_fit'])}/{n}")
    print(f"P3 refusal kinds (candidates refused per kind): {dict(kinds.most_common())}")
    print(f"P4 entry seam refuses {seam:.0%} of what the episode alone admits (predicted < 30%)")
    print(f"P5 distinct lawful models per piece: {dict((k, len(v)) for k, v in sorted(per_piece.items()))} (>= 3)")
    if apb:
        print(f"P6 foundation attacks/beat, per-episode medians: min {min(apb):.2f} median {median(apb):.2f} "
              f"max {max(apb):.2f} (predicted 1.5-3); step share median {median(steps):.2f}")
    fit_kinds: Counter = Counter()
    for r in recs:
        fit_kinds.update(r["fit_fault_kinds"])
    clean = sum(1 for r in recs if r["fit_clean"])
    per_fit = [min(r["fit_fault_counts"]) for r in recs if r["fit_fault_counts"]]
    print(f"EXTRA every checker kind on fitting candidates: an episode with a fault-free one {clean}/{n}; fewest "
          f"faults per episode median {median(per_fit) if per_fit else '-'}; kinds (fitting candidates carrying each) "
          f"{dict(fit_kinds.most_common())}")
    agree = [r for r in recs if r["sequence_agrees"] is not None]
    print(f"plan sequences agreeing with sequence_offset: {sum(1 for r in agree if r['sequence_agrees'])}/{len(agree)}")


if __name__ == "__main__":
    main()
