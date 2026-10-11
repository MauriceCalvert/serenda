# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Step 3 of the weave: the global gate-repair, a backtracking first-fit (weaver_algorithm.md sec 7).

``weave_itinerary`` assembles the itinerary left to right -- the staggered exposition, then the
development entries with voice-exchanged marches filling the gaps between them -- gating each block
against the surface before it, keeping the first candidate that leaves the surface hard-fault clean and
lets the rest assemble, else advancing it and backtracking to the offending earlier block. Every
candidate is a certified image of the complex, walked in a fixed order; no RNG (L025).

It refuses honestly (``None``) in two ways. The node budget can run out. Or a FIXED station -- an
exposition step or a development entry, placed at its plan bar, whose candidates do not depend on
anything placed before it -- has no candidate at all: every complete assembly must place it, so no
earlier choice can help, and the search stops at its first arrival (``Unplaceable``) instead of
re-enumerating every block in front of it (finding #0376: that enumeration was the tens-of-minutes
refusal). A march is never fixed -- its onset and length follow the real end of the block before it.

It returns a ``WovenBody``: the surface, and every stretto the search DEPLOYED in it, recorded where
the stretto candidate is accepted (``weaver_search_steps.recorded``, docs/Tier3_Design/nvoice_parts.md
S10.6 item 150) -- only the search knows which parts a planned stretto deployed on.
The refusal and the march-gap steps live in ``weaver_search_steps`` (M008).
"""
import logging
from collections.abc import Callable, Iterator
from dataclasses import replace
from fractions import Fraction
from functools import partial

from common.domain import EntrySpec, HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_next_block import next_block, plays
from weave.weave_window_faults import added_faults as _added_faults
from weave.weave_home_steer import HomeSteer
from weave.weave_deployed import WovenBody
from weave.weave_note import Placed, surface_sorted
from weave.weave_record import owned
from weave.weave_search_budget import SearchBudget, variation_report
from weave.weave_stamp import WovenStamp, as_heard, stamp_spans
from weave.weaver_search_steps import Unplaceable, _end, recorded
from weave.weaver_station import VARIED_TAG

_logger: logging.Logger = logging.getLogger(__name__)

# The backtracking search's node budget; exhaustion is the honest refuse. MEASURED (plan_fidelity_spec.md S28, 473
# weaves): successful assemblies spend a median of 47 nodes, the largest 911; a refusal that returns, at most 246.
# The old 20,000 only ever bit as an hour's grind on a subject that could neither assemble nor prove itself
# Unplaceable; 1,000 keeps every measured success and refuses such a subject in minutes.
_NODE_CAP: int = 1000             # backtracking-search node budget; exhaustion refuses the piece
_HOME_BRANCH: int = 6         # passing candidates priced for their homes where the first leaves one

Candidates = Iterator[tuple[list[Placed], tuple]]
Fixed = tuple[str, Callable[[], Candidates]]   # a fixed station's name, and its NOVELTY-BLIND stream


def _assemble(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
              k: int, used: frozenset, budget: SearchBudget,
              grid: HarmonicGrid | None, stamps: tuple[WovenStamp, ...] = (),
              home: HomeSteer | None = None) -> WovenBody | Unplaceable | None:
    """The EXECUTOR's step (plan_execute.md S7.3): the next block (``weave_next_block``: the exposition step, the march
    into the next entry, an interior cadence's stamp or the entry, ``k`` the next development entry), its first
    candidate that adds no hard fault, keeps the drawn homes and leaves the block AFTER it a clean candidate
    (``weave_next_block.plays``) committed -- no backtracking. The complete body is a ``WovenBody``; each ``_try`` on
    the way back records the stretto it committed (``recorded``)."""
    block = next_block(cx=cx, entries=entries, body_bars=body_bars, prefix=prefix, k=k, used=used, grid=grid,
                       stamps=stamps)
    if block is None:
        return WovenBody(surface=prefix)
    return _try(cx, entries, body_bars, prefix, block.next_k, used, budget, block.stream, block.fixed, grid, stamps,
                home, partial(plays, cx, entries, body_bars, grid, stamps, block.next_k))


def _try(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
         next_k: int, used: frozenset, budget: SearchBudget, stream: Candidates,
         fixed: Fixed | None, grid: HarmonicGrid | None,
         stamps: tuple[WovenStamp, ...] = (), home: HomeSteer | None = None,
         plays: Callable[[list[Placed], frozenset], bool] | None = None) -> WovenBody | Unplaceable | None:
    """MEASUREMENT (plan_execute.md S7.3, phase 2 step 1): the EXECUTOR -- the first candidate of ``stream`` whose
    sounded block adds no hard fault is COMMITTED and the rest assembled after it; no backtracking, no budget. A
    station no candidate passes ASSERTS with what it drew and the fault kinds that refused them."""
    known: dict[Fraction, frozenset[tuple]] = {}   # this prefix's window faults, by window start (_added_faults)
    drawn: int = 0
    kinds: dict[str, int] = {}
    passing: list[tuple[float, int, list[Placed], tuple, list[Placed]]] = []
    for block, coord in stream:
        drawn += 1
        heard: list[Placed] = as_heard(block, grid=grid, rests=cx.rests)
        added = _added_faults(cx, prefix, heard, known, stamp_spans(stamps), grid)
        if budget.refuses(prefix, heard, added, varied=VARIED_TAG in coord):
            for fault in added:
                kinds[str(fault[0])] = kinds.get(str(fault[0]), 0) + 1
            continue
        if plays is not None and not plays(prefix + owned(heard, coord, bar=entries[next_k - 1].bar, block=block),
                                           used | {coord}):
            kinds["the block after it dead"] = kinds.get("the block after it dead", 0) + 1
            continue
        if home is not None and home.walk is not None and not home.walk.opens(
                prefix + owned(heard, coord, bar=entries[next_k - 1].bar, block=block), heard):
            kinds["the episode after it cannot open"] = kinds.get("the episode after it cannot open", 0) + 1
            continue
        drift: float = 0.0 if home is None else home.drift(prefix + heard)
        passing.append((drift, len(passing), block, coord, heard))
        if drift == 0.0 or len(passing) >= _HOME_BRANCH:
            break
    if passing:
        _drift, _rank, block, coord, heard = min(passing, key=lambda t: (t[0], t[1]))
        done = _assemble(cx, entries, body_bars, prefix + owned(heard, coord, bar=entries[next_k - 1].bar, block=block),
                         next_k, used | {coord}, budget, grid, stamps, home)
        return recorded(done, coord, entries=entries, next_k=next_k, block=block, heard=heard, cx=cx, grid=grid,
                        stamps=stamps)
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    blind: int = -1 if fixed is None else sum(1 for _c in fixed[1]())
    raise AssertionError(
        f"EXECUTOR DEAD weave {cx.key}: at bar {int(_end(prefix) / bar) + 1} "
        f"({'march/stamp' if fixed is None else fixed[0]}, entry {next_k}/{len(entries)}): drew {drawn} "
        f"(novelty-blind {blind}), refused by {dict(sorted(kinds.items(), key=lambda kv: -kv[1]))}")


def weave_itinerary(
    *, cx: WeaveComplex, entries: list[EntrySpec], body_bars: int,
    grid: HarmonicGrid | None = None, stamps: tuple[WovenStamp, ...] = (), home: HomeSteer | None = None,
) -> WovenBody | None:
    """The woven body for a bare entry itinerary against ``cx`` (pre-fragmentation, pre-gate),
    assembled by the Step-3 global gate-repair: a ``WovenBody`` whose surface is in onset order and
    whose ``strettos`` are the planned strettos the search DEPLOYED -- every one, since a device station yields its
    device or nothing (his R1) -- in bar order. The engine core: ``weaver.weave`` adapts a
    ``FormalPlan`` onto it, and a concocted reference plan drives it directly. Returns ``None`` -- the
    HONEST REFUSE -- when no gate-clean assembly exists in budget, or when a fixed station has no
    candidate at all (logged, naming the station): the complex does not admit this itinerary. The
    driver then SUBSTITUTES the next pool subject (operator ruling 2026-08-31).

    ``grid`` is the plan's harmonic grid -- the carrier of the key journey, which decides each
    block's STATION key AND, per note, the raise each slot warrants (#0411, ``weave_station_key``
    and ``weave_alteration``). Omitting it weaves every block in ``cx.key`` with no alteration, the
    pre-station behaviour the grid-free frame/prototype path keeps.

    ``stamps`` are the plan's INTERIOR cadences (``weave_stamp``), in bar order: the search marches into each, places
    it as a fixed block, each of its parts at the octave nearest its own line, the chord filled in the parts it leaves
    free; the body carries the placed stamps (the cadence stage stamps only the final)."""
    n: int = len(cx.parts.order)
    assert len(entries) >= n, f"exposition needs >= {n} entries, itinerary has {len(entries)}"
    budget: SearchBudget = SearchBudget(nodes=_NODE_CAP)
    body: WovenBody | Unplaceable | None = _assemble(cx, entries, body_bars, [], 0, frozenset(), budget, grid, stamps, home)
    if isinstance(body, Unplaceable):
        _logger.info(
            "weave: %s has no candidate for this complex (%s) under any earlier choice -- the "
            "itinerary cannot be assembled; refused without re-searching the blocks before it",
            body.station, cx.key)
        return None
    if body is None:
        _logger.info(
            "weave: no gate-clean assembly for this complex (%s) -- %s; %s", cx.key,
            f"the {_NODE_CAP}-node search budget ran out" if budget.nodes < 0 else "every candidate path was exhausted",
            budget.report(cx.metre))
        return None
    return replace(body, surface=surface_sorted(body.surface),
                   variations=variation_report(budget, entries, body.entries, cx.metre))
