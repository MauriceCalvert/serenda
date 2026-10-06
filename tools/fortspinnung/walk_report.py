# lawcheck: M008 a measurement script (analysis tool, operator ruling 2026-08-18)
"""The walking-bass dry run's report against its registered prediction (design_fortspinnung.md S8.13.6).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\walk_report.py <walk dry-run json>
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
    assert len(sys.argv) == _ARGC, "usage: walk_report.py <walk dry-run json>"
    data = json.loads(Path(sys.argv[1]).read_text())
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
            print(f"{piece['piece']:<18} bar {e['bar']:>2} x{e['bars']} {e['status']:<6} {e['seconds']:>6}s "
                  f"runs {len(e['runs'])} verify {e['verify']}")
        print(f"  {piece['piece']}: {piece['seconds']} s")
    total = sum(sum(c.values()) for c in by_genre.values())
    ok = sum(c["OK"] for c in by_genre.values())
    trio_n = sum(sum(by_genre[g].values()) for g in TRIOS)
    trio_ok = sum(by_genre[g]["OK"] for g in TRIOS)
    print(f"\nrun {data['seconds']} s; per episode median {median(seconds):.1f} s, max {max(seconds):.1f} s")
    print(f"P1 complete episodes: {ok}/{total} = {ok / total:.0%} (registered >= 90%); trios {trio_ok}/{trio_n} "
          f"(registered >= 80%)")
    for g, c in sorted(by_genre.items()):
        print(f"   {g}: {dict(c)}")
    if walks:
        print(f"P2 walks {len(walks)}: quaver share min {min(w['quaver_share'] for w in walks)}; steps median "
              f"{median(w['steps'] for w in walks):.2f} (registered .40-.60); repeats {sum(w['repeats'] for w in walks)}; "
              f"circles per walk max {max(w['circles'] for w in walks)}; seat within a step of the previous, median "
              f"{median(w['seat_within_step_of_previous'] for w in walks):.2f} (registered <= .30)")


if __name__ == "__main__":
    main()
