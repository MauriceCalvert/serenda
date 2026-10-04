# lawcheck: M008 a mining script: one read per statistic (analysis tool, operator ruling 2026-08-18)
"""Mine the spun episode's texture BOUND from Bach's middle episodes (`bach_episodes.json`, written by
`bach_episodes.py` over canonical.db): per population -- the slices the woven genres name as `episode_sequences` --
the p90 of each episode's INTERLOCK, the share of the follower's attacks struck together with the leader's (the
report's quantile, `bach_episodes_report.q`). The spun episode's canon (texture C) is refused above it, and a half
whose busiest pair always strikes together is refused where it is below 1 (design_fortspinnung.md S2.2).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\episode_texture_mine.py
writes data/mined/nvoice/episode_texture/episode_texture.yaml and its provenance.json.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bach_episodes_report import q  # noqa: E402

REPO = HERE.parents[1]
OUT = REPO / "data" / "mined" / "nvoice" / "episode_texture"


def main() -> int:
    source = REPO / "output" / "fortspinnung" / "bach_episodes.json"
    rows = json.loads(source.read_text(encoding="utf-8"))
    locks: dict[str, list[float]] = defaultdict(list)
    movements: dict[str, list[str]] = defaultdict(list)
    for movement in (m for m in rows if "skip" not in m):   # a skipped movement measured nothing
        movements[movement["pop"]].append(str(movement["bwv"]))
        locks[movement["pop"]].extend(e["interlock"] for e in movement["episodes"]
                                      if e["kind"] == "middle" and e.get("interlock") is not None)
    slices = {pop: {"episodes": len(xs), "interlock_p90": round(q(xs, 0.9), 2)} for pop, xs in sorted(locks.items())}
    OUT.mkdir(parents=True, exist_ok=True)
    rule = ("Bach's MIDDLE episodes (tools/fortspinnung/bach_episodes.py over canonical.db): per population, "
            "the p90 of the episode INTERLOCK -- the share of the follower's attacks (the part with the second most "
            "attacks) struck together with the leader's (the most). The spun episode's canon is refused above it.")
    (OUT / "episode_texture.yaml").write_text(yaml.safe_dump({"rule": rule, "slices": slices}, sort_keys=False),
                                              encoding="utf-8")
    (OUT / "provenance.json").write_text(json.dumps({
        "tool": "tools/fortspinnung/episode_texture_mine.py",
        "source": "output/fortspinnung/bach_episodes.json (tools/fortspinnung/bach_episodes.py, canonical.db)",
        "movements": {pop: sorted(ms) for pop, ms in sorted(movements.items())}}, indent=1), encoding="utf-8")
    print(yaml.safe_dump(slices, sort_keys=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
