"""L's transitions: which candidates a node may take at a layer, and what each one leaves behind
(docs/Tier3_Design/figure_memory.md S4.3).

A node's KEY is exactly what the edge tests read (S4.3 "The state"): the family's ranker state after its
last note (the previous note for `tier`, `melodic`, `tritone`, `move`; the peer's `prev_dir`; `want`),
the quality tones of G's that L has stated so far in the window (item 6), and the pitches of the
DEPARTURES that a later unit still reads. A note equal to G's needs no storage, because G is fixed, so
two paths with equal departures in reach have equal history and the representation is exact.

An edge is refused when it leaves a protection worse than G's:
- an edge key (the prefix keys that read the previous note), compared key by key under L's own state
  against G's under G's (item 3);
- a relational instance (D013, items 8-12) that reads a departure: its notes differ from every one of G's,
  so it is L-only (S4.3 "Instances");
- a window closing short of a quality tone G states there (item 6);
- the domain D_d, where one is given: more than d departures read at one transition (A.0 R23).
The edge's CLASS charge is the metric-class arrivals charged at the layer that its pitches make members.
"""
from collections.abc import Callable, Hashable, Iterator, Mapping
from dataclasses import dataclass

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.line_kernel_types import no_worse
from planner.line_kernel_segment import Check, Prepared

# The departures a node remembers: (layer, the pitch L sounds there), in layer order.
Carried = tuple[tuple[int, int], ...]
# A node's key: the ranker state, the window's stated quality tones, the departures in reach.
Key = tuple[Hashable | None, frozenset[int], Carried]
# The key before a segment's first layer.
START: Key = (None, frozenset(), ())
# The rankers, memoised per (layer, state): each position's rank in the family's full order.
Memo = dict[tuple[int, Hashable | None], dict[int, int]]


@dataclass(frozen=True)
class Edge:
    """One admissible transition: the position taken, the key it leaves, the class members it charges,
    and its rank in the family's order under the node's state (the per-layer ordinal's second half)."""
    pick: int
    key: Key
    members: int
    rank: int


def ranker(prep: Prepared, m: int, prior: Hashable | None) -> Hashable | None:
    """The ranker state at layer *m*: the window's start where it opens (reset at a span's first onset)."""
    layer = prep.layers[m]
    if layer.adapter is None:
        return None
    if not prep.opens[m]:
        return prior
    return layer.adapter.start(window=layer.window, state=None if layer.resets else prior)


def _order(prep: Prepared, m: int, state: Hashable | None, memo: Memo) -> Mapping[int, int]:
    """Each position's rank in the family's full order under *state*, memoised per (layer, state)."""
    layer = prep.layers[m]
    if layer.adapter is None:
        return {layer.pick: 0}
    if (m, state) not in memo:
        memo[(m, state)] = {pos: i for i, pos in enumerate(layer.adapter.ordered(onset=layer.onset, state=state))}
        assert set(prep.cands[m]) <= set(memo[(m, state)]), (
            f"layer {m}: the family's order under {state!r} leaves out a candidate -- `ordered` ranks EVERY one")
    return memo[(m, state)]


def _sounding(prep: Prepared, m: int, pitch: int, held: Mapping[int, int]) -> Callable[[int], int]:
    """A slot's SOUNDING pitch on this path (A.0 R33): fixed, the candidate's at *m*, a remembered departure, or
    G's."""
    def at(slot: int) -> int:
        if slot >= 0:
            return slot
        return pitch if ~slot == m else held.get(~slot, prep.g_sounds[~slot])
    return at


def _clean(checks: tuple[Check, ...], at: Callable[[int], int], departed: frozenset[int]) -> bool:
    """No unit charged here forms an instance that reads a departure."""
    return not any(any(s < 0 and ~s in departed for s in slots) and test(tuple(at(s) for s in slots))
                   for slots, test in checks)


def class_charge(arrivals: tuple[tuple[Check, ...], ...], at: Callable[[int], int]) -> int:
    """The class arrivals charged here that this path's pitches make members (any grid pair sampling it)."""
    return sum(1 for arrival in arrivals if any(test(tuple(at(s) for s in slots)) for slots, test in arrival))


def _stated(prep: Prepared, m: int, stated: frozenset[int], pitch: int) -> frozenset[int] | None:
    """Item 6: G's window quality tones L has stated so far; None where the window closes short of them."""
    pc: int = pitch % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 midi -> pitch class
    says: frozenset[int] = (frozenset() if prep.opens[m] else stated) | (frozenset({pc}) & prep.wants[m])
    if not prep.closes[m]:
        return says
    return frozenset() if says == prep.wants[m] else None


def carry(prep: Prepared, m: int, carried: Carried, departs: bool, pitch: int) -> Carried:
    """The departures a later unit still reads, this layer's included where it departs."""
    kept: Carried = tuple((j, p) for j, p in carried if prep.need[j] > m)
    return kept + ((m, pitch),) if departs and prep.need[m] > m else kept


def edges(prep: Prepared, m: int, key: Key, *, domain: int | None, memo: Memo) -> Iterator[Edge]:
    """Every admissible transition into layer *m* from the node keyed *key*, in candidate order."""
    layer = prep.layers[m]
    prior, stated, carried = key
    state: Hashable | None = ranker(prep, m, prior)
    order: Mapping[int, int] = _order(prep, m, state, memo)
    held: dict[int, int] = dict(carried)
    for pick in prep.cands[m]:
        departs: bool = pick != layer.pick
        if domain is not None and len(held) + departs > domain:
            continue
        if layer.adapter is not None and not no_worse(
                mine=layer.adapter.edge_marks(onset=layer.onset, state=state, pos=pick), ref=prep.g_edge[m]):
            continue
        sound: int = prep.sounds[m][pick]
        at: Callable[[int], int] = _sounding(prep, m, sound, held)
        says: frozenset[int] | None = _stated(prep, m, stated, prep.midis[m][pick])
        if says is None or not _clean(prep.units[m], at, frozenset(held) | ({m} if departs else frozenset())):
            continue
        after: Hashable | None = (None if layer.adapter is None
                                  else layer.adapter.advance(state=state, onset=layer.onset, pos=pick))
        yield Edge(pick=pick, key=(after, says, carry(prep, m, carried, departs, sound)),
                   members=class_charge(prep.arrivals[m], at), rank=order[pick])
