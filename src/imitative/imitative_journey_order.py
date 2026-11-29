"""The ORDER of a woven journey's development areas: the one Bach's key-area transitions attest
(docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S30).

`imitative_journey.draw_route` draws a SET of development areas from the inventions' mined alphabet and used to order
it by dwell rank, so an area could follow one Bach never leaves for it -- iii -> v, V -> IV, V -> VI: Bob's "the key
change at bars 19-20 with no pivot" (S20). For the woven genres (a three-line frame) the set is ordered instead by the
transitions Bach takes between consecutive key areas (`data/mined/woven/journey_transitions.yaml`,
`tools/research/mine_journey_transitions.py`): the dwell order stands wherever its chain -- the exposition's last area, the
development, the closing tonic -- is attested end to end (the route the draw always made, unchanged); otherwise the
order whose chain has the largest product of attested counts, ties to the dwell order; a set no order of which is
attested end to end is not a route. Additive: only a route Bach never takes is reordered or dropped. Consecutive repeats are one area (the itinerary is
run-collapsed), so they cost no transition.
"""
import itertools
import math
from functools import lru_cache
from pathlib import Path

from common.yaml_cache import read_yaml

from common.constants import MINED_DIR

WOVEN_TRANSITIONS_PATH: Path = MINED_DIR / "woven" / "journey_transitions.yaml"
_SCHEMA: str = "journey_transitions/1"
_MODES: tuple[str, ...] = ("major", "minor")
Transitions = dict[str, dict[str, int]]


def load_transitions(path: Path) -> dict[str, Transitions]:
    """`{home mode -> {from -> {to -> count}}}` from the mined artefact; untrusted, every fault thrown with the regen
    command."""
    assert path.exists(), f"{path} not found -- run tools/research/mine_journey_transitions.py --db <main>/corpus/canonical.db"
    data: object = read_yaml(path)
    assert isinstance(data, dict) and data.get("schema") == _SCHEMA, f"{path}: schema must be {_SCHEMA}"
    raw: object = data.get("transitions")
    assert isinstance(raw, dict) and all(isinstance(raw.get(m), dict) and raw[m] for m in _MODES), (
        f"{path}: transitions must map each of {_MODES} to a non-empty table")
    for mode in _MODES:
        for frm, row in raw[mode].items():
            assert isinstance(row, dict) and all(type(n) is int and n > 0 for n in row.values()), (
                f"{path}: transitions.{mode}.{frm} must map areas to positive counts, got {row!r}")
    return {m: {str(a): {str(b): n for b, n in row.items()} for a, row in raw[m].items()} for m in _MODES}


@lru_cache(maxsize=1)
def woven_transitions() -> dict[str, Transitions]:
    """The mined woven transitions, loaded once."""
    return load_transitions(WOVEN_TRANSITIONS_PATH)


def _chain_score(chain: list[str], table: Transitions) -> int:
    collapsed: list[str] = [a for i, a in enumerate(chain) if i == 0 or a != chain[i - 1]]
    return math.prod(table.get(a, {}).get(b, 0) for a, b in zip(collapsed, collapsed[1:]))


def attested_order(*, areas: list[str], before: str, tonic: str, table: Transitions) -> list[str] | None:
    """*areas* (given in dwell order) as they are when their chain `before -> areas -> tonic` is attested, else the
    order whose chain Bach's transitions attest with the largest product of counts, the earliest in dwell order on a
    tie; None when no order is attested."""
    if _chain_score([before, *areas, tonic], table):
        return list(areas)
    best: tuple[int, list[str]] | None = None
    for order in itertools.permutations(areas):
        score: int = _chain_score([before, *order, tonic], table)
        if score and (best is None or score > best[0]):
            best = (score, list(order))
    return None if best is None else best[1]
