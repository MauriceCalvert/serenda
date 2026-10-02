# lawcheck: M008 analysis tool -- T1's dark plan census over trio seeds: the rotation law's turns on trio_sonata
"""t1_trio_census -- the trio sonata's PLAN census (T1: output/nvoice_parts/t1/design.md S7, S13 F-m5), plan-only.

Before T2 no consort binds `trio_sonata`, so the census plans the three-line imitative Form (the `sinfonia` genre)
with `lead_strategy: rotation` and swaps the resolved scoring's formation for `trio_sonata` in memory
(`nvoice_plan_read.plan_read(scoring_hook=)`, the `tests/formed_scoring` precedent); the instruments stay the
genre's. It stops before the weave, so it reads NO crossings (surface crossing, fusion and collision are T2's).

Per seed: the refusal (stage and line), or the owner turns, each part's lead-bar share and longest turn, the
tenures, and the exact-cycle share (rotating leads that follow a fixed A-B-C cycle). Diagnostics beside Bach
(nvoice_parts.md S7.1: lead changes 4.0 per 10 bars on all turns; tenure 2/3/6; every part a 2+ bar turn in 5 of 8
movements), never targets.

    .venv\\Scripts\\python.exe tools\\t1_trio_census.py <first seed> <last seed>
"""
from __future__ import annotations

import sys
from dataclasses import replace

from common.formation_load import load_formation
from nvoice_plan_read import DONE, plan_read


def _trio(scoring):
    return replace(scoring, formation=load_formation("trio_sonata"))


def main(argv: list[str]) -> int:
    first, last = int(argv[0]), int(argv[1])
    rows, refused = [], 0
    for seed in range(first, last + 1):
        read = plan_read("sinfonia", seed, None, overlay={"lead_strategy": "rotation"}, scoring_hook=_trio)
        if read.stage_reached != DONE or read.plan is None:
            refused += 1
            print(f"seed {seed}: REFUSED at {read.stage_reached}: {str(read.refusal)[:300]}")
            continue
        turns = read.plan.owner_schedule.turns
        body = sum(t.bars for t in turns)
        share = {p: sum(t.bars for t in turns if t.owner == p) / body for p in range(3)}
        longest = {p: max([t.bars for t in turns if t.owner == p], default=0) for p in range(3)}
        tenures = sorted(t.bars for t in turns if t.bars >= 2)
        leads = [t.owner for t in turns]
        cycle = sum(1 for a, b, c in zip(leads, leads[1:], leads[2:]) if len({a, b, c}) == 3)
        changes = sum(1 for a, b in zip(leads, leads[1:]) if a != b)
        rows.append((seed, body, share, longest, tenures, cycle, max(len(leads) - 2, 1), changes))
        print(f"seed {seed}: {body} bars, {len(turns)} turns ({changes} lead changes, "
              f"{10 * changes / body:.1f}/10 bars), share "
              f"{' '.join(f'p{p}={share[p]:.2f}' for p in range(3))}, longest "
              f"{' '.join(f'p{p}={longest[p]}' for p in range(3))}, tenures {tenures}, "
              f"3-cycles {cycle}/{max(len(leads) - 2, 1)}")
    print(f"TOTAL: {len(rows)} planned, {refused} refused of {last - first + 1}")
    if rows:
        mean = {p: sum(r[2][p] for r in rows) / len(rows) for p in range(3)}
        print(f"mean lead share {' '.join(f'p{p}={mean[p]:.2f}' for p in range(3))}; every part a 2+ bar turn in "
              f"{sum(1 for r in rows if all(r[3][p] >= 2 for p in range(3)))} of {len(rows)}; mean changes/10 bars "
              f"{sum(10 * r[7] / r[1] for r in rows) / len(rows):.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
