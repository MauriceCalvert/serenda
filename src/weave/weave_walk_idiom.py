"""The mined EPISODE IDIOM a walking-bass episode reads (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3; the table
data/mined/nvoice/episode_idiom/episode_idiom.yaml, mined by tools/fortspinnung/episode_idiom_mine.py).

Per Bach POPULATION (`FormalPlan.episode_idiom`): the REST the next entry's part takes before its entry (`bar`, `beat`
or `episode`) and the walk's SEAT TABLE (W1: the chord member Bach seats on, by the root motion into the seat). Pooled
over the populations: Bach's four-quaver bass FIGURES (W3) as diatonic offsets from the seat, keyed by the root motion
into the next half bar and the seat interval, each key's figures in Bach's order -- and the POOLED order (every figure
by its summed count) that follows a key's own figures, or stands alone where Bach's key is missing (S8.13.8 B9).
External data: every read asserts its shape.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache

import yaml

from common.constants_root import MINED_DIR

_TABLE = MINED_DIR / "nvoice" / "episode_idiom" / "episode_idiom.yaml"
_RESTS: frozenset[str] = frozenset({"bar", "beat", "episode"})
_FIGURE_NOTES: int = 3          # a figure: the three quavers after its seat
# The root motion into the next half bar, in semitones mod 12, named as the miner keys it.
MOTION: dict[int, str] = {0: "same", 1: "up step", 2: "up step", 3: "up 3rd", 4: "up 3rd", 5: "up 4th", 6: "tritone",
                          7: "down 4th", 8: "down 3rd", 9: "down 3rd", 10: "down step", 11: "down step"}

Figure = tuple[int, ...]


@dataclass(frozen=True)
class WalkIdiom:
    """One population's rest and seat table, and the pooled figures (module docstring)."""
    rest: str
    preferred: Mapping[str, str]                 # root-motion class -> the member Bach prefers there
    figures: Mapping[str, tuple[Figure, ...]]    # "motion|+interval" -> Bach's figures there, in his order
    pooled: tuple[Figure, ...]                   # every figure, by its summed count, then by its offsets


def _figures(doc: dict) -> tuple[dict[str, tuple[Figure, ...]], tuple[Figure, ...]]:
    keys: object = (doc.get("figures") or {}).get("keys")
    assert isinstance(keys, dict) and keys, f"{_TABLE}: `figures.keys` must map figure keys to their order"
    exact: dict[str, tuple[Figure, ...]] = {}
    counts: dict[Figure, int] = {}
    for name, row in keys.items():
        order: object = (row or {}).get("order")
        assert isinstance(order, list), f"{_TABLE}: figures key {name!r} has no `order` list"
        for o in order:
            offs: Figure = tuple(o.get("offsets") or ())
            assert len(offs) == _FIGURE_NOTES and all(isinstance(x, int) for x in offs) and isinstance(o.get("n"), int), (
                f"{_TABLE}: figures key {name!r}: a figure is three integer offsets and a count, got {o!r}")
            counts[offs] = counts.get(offs, 0) + o["n"]
        exact[name] = tuple(tuple(o["offsets"]) for o in order)
    return exact, tuple(o for o, _n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


@cache
def walk_idiom(population: str) -> WalkIdiom:
    """*population*'s idiom (module docstring), read once."""
    assert population, "a walking-bass episode needs the genre's `episode_idiom:` population; none was named"
    assert _TABLE.is_file(), f"missing {_TABLE}: run tools/fortspinnung/episode_idiom_mine.py"
    doc: object = yaml.safe_load(_TABLE.read_text(encoding="utf-8"))
    assert isinstance(doc, dict), f"{_TABLE}: not a mapping"
    block: object = (doc.get("populations") or {}).get(population)
    assert isinstance(block, dict), f"{_TABLE}: no population {population!r}; fix the genre's `episode_idiom:`"
    assert block.get("rest") in _RESTS, f"{_TABLE}: {population}.rest must be one of {sorted(_RESTS)}"
    table: object = block.get("seat_table")
    assert isinstance(table, dict) and all(isinstance(v, dict) and v.get("preferred") in ("root", "third")
                                           for v in table.values()), (
        f"{_TABLE}: {population}.seat_table must give each root-motion class a `preferred` root or third")
    exact, pooled = _figures(doc)
    return WalkIdiom(rest=block["rest"], preferred={k: v["preferred"] for k, v in table.items()},
                     figures=exact, pooled=pooled)


def figure_order(idiom: WalkIdiom, motion: int, interval: int) -> list[Figure]:
    """The figures for a half bar whose root moves *motion* semitones (mod 12) into the next and whose seat moves
    *interval* diatonic steps: Bach's own for that key first, then every other in the pooled order."""
    first: tuple[Figure, ...] = idiom.figures.get(f"{MOTION[motion]}|{interval:+d}", ())
    return list(first) + [o for o in idiom.pooled if o not in first]
