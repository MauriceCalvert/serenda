# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Step 3 of the weave: the EXECUTOR (weaver_algorithm.md sec 7; docs/Tier3_Design/plan_execute.md S2, S7.3).

``weave_itinerary`` lays the itinerary left to right -- the staggered exposition, then the development entries with
voice-exchanged marches and interior cadences' stamps filling the gaps between them (``weave_next_block``) -- and at
each block COMMITS the first candidate that adds no hard fault to the surface before it, keeps the drawn homes
(``weave_home_steer``) and leaves the block after it a clean candidate (``weave_next_block.plays``). It never
backtracks and keeps no budget: the subject's certificate (``weave_certificate``, read before the subject is taken)
and the block-after-it fact are what make a step's option exist, so a block with no passing candidate is a BUG of the
plan or of those facts, and asserts with the station, what it drew and the fault kinds that refused it. Every candidate
is a certified image of the complex, walked in a fixed order; no RNG (L025).

It returns a ``WovenBody``: the surface, and every stretto the executor DEPLOYED in it, recorded where the stretto
candidate is committed (``weaver_search_steps.recorded``, docs/Tier3_Design/nvoice_parts.md S10.6 item 150) -- only the
executor knows which parts a planned stretto deployed on. The march-gap steps live in ``weaver_search_steps`` (M008).
"""
from collections.abc import Callable, Iterator
from dataclasses import replace
from fractions import Fraction
from functools import partial

from common.domain import EntrySpec, HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_next_block import Fixed, next_block, plays
from weave.weave_window_faults import added_faults as _added_faults
from weave.weave_home_steer import HomeSteer
from weave.weave_deployed import WovenBody
from weave.weave_note import Placed, surface_sorted
from weave.weave_record import owned
from weave.weave_varied_tally import VariedTally, variation_report
from weave.weave_stamp import WovenStamp, as_heard, stamp_spans
from weave.weaver_search_steps import _end, recorded
from weave.weaver_station import VARIED_TAG

_HOME_BRANCH: int = 6         # passing candidates priced for their homes where the first leaves one

Candidates = Iterator[tuple[list[Placed], tuple]]


def _assemble(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
              k: int, used: frozenset, tally: VariedTally,
              grid: HarmonicGrid | None, stamps: tuple[WovenStamp, ...] = (),
              home: HomeSteer | None = None) -> WovenBody:
    """The executor's step: the next block (``weave_next_block``: the exposition step, the march into the next entry,
    an interior cadence's stamp or the entry, ``k`` the next development entry), placed by ``_try``. The complete body
    is a ``WovenBody``; each ``_try`` on the way back records the stretto it committed (``recorded``)."""
    block = next_block(cx=cx, entries=entries, body_bars=body_bars, prefix=prefix, k=k, used=used, grid=grid,
                       stamps=stamps)
    if block is None:
        return WovenBody(surface=prefix)
    return _try(cx, entries, body_bars, prefix, block.next_k, used, tally, block.stream, block.fixed, grid, stamps,
                home, partial(plays, cx, entries, body_bars, grid, stamps, block.next_k))


def _try(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
         next_k: int, used: frozenset, tally: VariedTally, stream: Candidates,
         fixed: Fixed | None, grid: HarmonicGrid | None,
         stamps: tuple[WovenStamp, ...] = (), home: HomeSteer | None = None,
         plays: Callable[..., bool] | None = None) -> WovenBody:
    """One block COMMITTED (module docstring): the first candidate of ``stream`` whose sounded block adds no hard
    fault, after which the block that follows still *plays* and, where *home* walks, the walked episode after it can
    open; where that candidate leaves a drawn part's running median outside its home, up to ``_HOME_BRANCH`` passing
    candidates are priced and the least drift taken (``weave_home_steer``). The rest is assembled after it. A block no
    candidate passes asserts: the plan, the certificate or the block-after-it fact is wrong there."""
    known: dict[Fraction, frozenset[tuple]] = {}   # this prefix's window faults, by window start (_added_faults)
    drawn: int = 0
    kinds: dict[str, int] = {}
    passing: list[tuple[float, int, list[Placed], tuple, list[Placed]]] = []
    for block, coord in stream:
        drawn += 1
        heard: list[Placed] = as_heard(block, grid=grid, rests=cx.rests)
        added = _added_faults(cx, prefix, heard, known, stamp_spans(stamps), grid)
        if VARIED_TAG in coord:
            tally.seat(heard, added)
        if added:
            for fault in added:
                kinds[str(fault[0])] = kinds.get(str(fault[0]), 0) + 1
            continue
        mine: list[Placed] = prefix + owned(heard, coord, bar=entries[next_k - 1].bar, block=block)
        if plays is not None and not plays(mine, used | {coord}, why=kinds):
            kinds["the block after it dead"] = kinds.get("the block after it dead", 0) + 1
            continue
        if home is not None and home.walk is not None and not home.walk.opens(mine, heard):
            kinds["the episode after it cannot open"] = kinds.get("the episode after it cannot open", 0) + 1
            continue
        drift: float = 0.0 if home is None else home.drift(prefix + heard)
        passing.append((drift, len(passing), block, coord, heard))
        if drift == 0.0 or len(passing) >= _HOME_BRANCH:
            break
    assert passing, _dead(cx, prefix, fixed, f"entry {next_k}/{len(entries)}", drawn, kinds)
    _drift, _rank, block, coord, heard = min(passing, key=lambda t: (t[0], t[1]))
    done = _assemble(cx, entries, body_bars, prefix + owned(heard, coord, bar=entries[next_k - 1].bar, block=block),
                     next_k, used | {coord}, tally, grid, stamps, home)
    return recorded(done, coord, entries=entries, next_k=next_k, block=block, heard=heard, cx=cx, grid=grid,
                    stamps=stamps)


def _dead(cx: WeaveComplex, prefix: list[Placed], fixed: Fixed | None, at: str, drawn: int,
          kinds: dict[str, int]) -> str:
    """The refusal of a block no candidate passes (``_try``): where, what it drew and the kinds that refused it. Where
    every candidate left the block after it dead, the fault lies in THAT block's station (empty, or emptied by this
    one): the executor reads it before committing, so it refuses here, one block early, never by backing out."""
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    return (f"weave {cx.key}: no candidate for the block at bar {int(_end(prefix) / bar) + 1} "
            f"({'march/stamp' if fixed is None else fixed[0]}, {at}): drew {drawn} "
            f"(novelty-blind {-1 if fixed is None else sum(1 for _c in fixed[1]())}), refused by "
            f"{dict(sorted(kinds.items(), key=lambda kv: -kv[1]))} -- the executor commits and never backtracks "
            f"(plan_execute.md S2), so the subject's certificate (weave_certificate) or the block before this one, "
            f"which read its candidates (weave_next_block.plays), vouched for a block that has none: fix that fact")


def weave_itinerary(
    *, cx: WeaveComplex, entries: list[EntrySpec], body_bars: int,
    grid: HarmonicGrid | None = None, stamps: tuple[WovenStamp, ...] = (), home: HomeSteer | None = None,
) -> WovenBody:
    """The woven body for a bare entry itinerary against ``cx`` (pre-fragmentation, pre-gate), laid by the executor
    (module docstring): a ``WovenBody`` whose surface is in onset order and whose ``strettos`` are the planned
    strettos the executor DEPLOYED -- every one, since a device station yields its device or nothing (his R1) -- in
    bar order. The engine core: ``weaver.weave`` adapts a ``FormalPlan`` onto it, and a concocted reference plan
    drives it directly.

    ``grid`` is the plan's harmonic grid -- the carrier of the key journey, which decides each
    block's STATION key AND, per note, the raise each slot warrants (#0411, ``weave_station_key``
    and ``weave_alteration``). Omitting it weaves every block in ``cx.key`` with no alteration, the
    pre-station behaviour the grid-free frame/prototype path keeps.

    ``stamps`` are the plan's INTERIOR cadences (``weave_stamp``), in bar order: the executor marches into each,
    places it as a fixed block, each of its parts at the octave nearest its own line, the chord filled in the parts it
    leaves free; the body carries the placed stamps (the cadence stage stamps only the final)."""
    n: int = len(cx.parts.order)
    assert len(entries) >= n, f"exposition needs >= {n} entries, itinerary has {len(entries)}"
    tally: VariedTally = VariedTally()
    body: WovenBody = _assemble(cx, entries, body_bars, [], 0, frozenset(), tally, grid, stamps, home)
    return replace(body, surface=surface_sorted(body.surface),
                   variations=variation_report(tally, entries, body.entries, cx.metre))
