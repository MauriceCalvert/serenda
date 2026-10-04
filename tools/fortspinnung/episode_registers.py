# lawcheck: M008 a measurement report: one function per statistic (analysis tool, operator ruling 2026-08-18)
"""Episode parts by REGISTER (top / inner / bass by the part's mean pitch in the episode): who leads, and how the bass
moves against the inner parts -- the organ pedal and the trio bass's question (design_fortspinnung.md S1).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\episode_registers.py [--json name]
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output" / "fortspinnung"


def q(xs, p):
    xs = sorted(x for x in xs if x is not None)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else None


def qs(xs):
    v = [q(xs, p) for p in (0.1, 0.5, 0.9)]
    return "-" if v[0] is None else "/".join(f"{x:.2f}" for x in v)


def main(argv: list[str]) -> int:
    name = argv[argv.index("--json") + 1] if "--json" in argv else "bach_episodes.json"
    results = json.loads((OUT / name).read_text(encoding="utf-8"))
    by_pop = defaultdict(list)
    for r in results:
        if "episodes" in r:
            by_pop[r["pop"]].append(r)
    for pop, rs in by_pop.items():
        stats = defaultdict(lambda: defaultdict(list))
        lead = Counter()
        susp = Counter()
        bars = 0.0
        for r in rs:
            for e in r["episodes"]:
                if e["kind"] != "middle":
                    continue
                parts = {p: st for p, st in e["parts"].items() if st.get("mean_midi") is not None}
                if len(parts) < 2:
                    continue
                order = sorted(parts, key=lambda p: -parts[p]["mean_midi"])
                pos = {p: ("top" if i == 0 else "bass" if i == len(order) - 1 else "inner") for i, p in enumerate(order)}
                lead[pos[str(e["roles"]["leader"])]] += 1
                bars += e["bars"]
                for p, st in parts.items():
                    reg = pos[p]
                    for k in ("per_beat", "held", "stepwise", "leaps", "sounding", "inside_fifth", "span8"):
                        stats[reg][k].append(st[k])
                    mat = st["material"]
                    tot = sum(mat.values())
                    if tot:
                        stats[reg]["free"].append(mat.get("free", 0) / tot)
                    span = e["hi"] - e["lo"]
                    stats[reg]["laps"].append(sum(x["laps"] * x["unit"] for x in e["laps"].get(p, [])) / span)
                    susp[reg] += e["suspensions"].get(p, 0)
        print(f"## {pop}: leader by register {dict(lead)}; suspensions per episode bar by register "
              + ", ".join(f"{k} {v / max(bars, 1):.2f}" for k, v in susp.items()))
        for reg in ("top", "inner", "bass"):
            if reg in stats:
                print(f"- {reg}: " + "; ".join(f"{k} {qs(v)}" for k, v in stats[reg].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
