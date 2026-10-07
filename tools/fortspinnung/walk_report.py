# lawcheck: M008 a measurement script (analysis tool, operator ruling 2026-08-18)
"""The walking-bass dry run's report (`walk_run.py dryrun`) against its registered prediction (design_fortspinnung.md
S8.13.6, S8.13.18): every episode's status (OK, BEST, EMPTY, BUDGET) and score, nodes and seconds, the complete share per genre, the walks' P2.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\walk_report.py <walk dry-run dir>
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

_ARGC: int = 2
TRIOS: tuple[str, ...] = ("organ_trio", "trio_sonata")


def main() -> None:
    assert len(sys.argv) == _ARGC, "usage: walk_report.py <walk dry-run dir>"
    pieces = [json.loads(f.read_text()) for f in sorted(Path(sys.argv[1]).glob("*.json"))]
    data = {"pieces": pieces, "seconds": round(sum(p["seconds"] for p in pieces), 1)}
    by_genre: dict[str, Counter] = defaultdict(Counter)
    walks: list[dict] = []
    seconds: list[float] = []
    for piece in data["pieces"]:
        genre = piece["piece"].rsplit("_", 2)[0]
        for e in piece["episodes"]:
            by_genre[genre][e["status"]] += 1
            seconds.append(e["seconds"])
            if e["walk"]:
                walks.append(e["walk"])
            print(f"{piece['piece']:<18} bar {e['bar']:>2} x{e['bars']} {e['status']:<6} {e['nodes']:>5} nodes "
                  f"{e['seconds']:>6}s {e['progression']} score {e.get('score')}")
        print(f"  {piece['piece']}: {piece['seconds']} s")
    total = sum(sum(c.values()) for c in by_genre.values())
    ok = sum(c["OK"] + c["BEST"] for c in by_genre.values())
    trio_n = sum(sum(by_genre[g].values()) for g in TRIOS)
    trio_ok = sum(by_genre[g]["OK"] + by_genre[g]["BEST"] for g in TRIOS)
    print(f"\npieces' summed seconds {data['seconds']} s; per episode median {median(seconds):.1f} s, max {max(seconds):.1f} s")
    print(f"P1 complete episodes: {ok}/{total} = {ok / total:.0%} (registered >= 90%); trios {trio_ok}/{trio_n} "
          f"(registered >= 80%)")
    for g, c in sorted(by_genre.items()):
        print(f"   {g}: {dict(c)}")
    if walks:
        print(f"P2 walks {len(walks)}: steps median "
              f"{median(w['steps'] for w in walks):.2f} (registered .40-.60); repeats {sum(w['repeats'] for w in walks)}; "
              f"circles per walk max {max(w['circles'] for w in walks)}")


if __name__ == "__main__":
    main()
