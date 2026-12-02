# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The weave's NEXT BLOCK: what the executor places after a prefix (``weaver_search``), built without placing it --
the exposition step, the march into the next entry, an interior cadence's stamp, or the entry itself, each drawn
against its STATION complex (``weave_station_key``). Split out of ``weaver_search._assemble`` so the executor can
read the block after a candidate before committing it (plan_execute.md S7.3.1: fugue4 F/1018, Fm/1011, Gm/1007 died
at a march whose every candidate struck parallels against the entry just committed before it).
"""
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import partial

from common.domain import EntrySpec, HarmonicGrid
from weave.weave_complex import WeaveComplex
from weave.weave_march_copies import marchable_copies
from weave.weave_march_plan import planned_levels
from weave.weave_note import Placed, last_pitches
from weave.weave_stamp import WovenStamp, as_heard, pending_stamp, stamp_candidates, stamp_spans
from weave.weave_station_key import station_at_key, station_complex
from weave.weave_window_faults import added_faults
from weave.weaver_episode import march_candidates
from weave.weaver_exposition import exposition_candidates
from weave.weaver_search_steps import _end, march_chunk, stretto_room
from weave.weaver_station import entry_candidates

Candidates = Iterator[tuple[list[Placed], tuple]]
Fixed = tuple[str, Callable[[], Candidates]]   # a fixed station's name, and its NOVELTY-BLIND stream


@dataclass(frozen=True)
class Block:
    """The next block's candidate stream, the fixed station it is (None: a march or a stamp) and the entry index
    after it."""
    stream: Candidates
    fixed: Fixed | None
    next_k: int


def next_block(*, cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed], k: int,
               used: frozenset, grid: HarmonicGrid | None, stamps: tuple[WovenStamp, ...]) -> Block | None:
    """The block after *prefix* (module docstring); None where the body is complete."""
    n: int = len(cx.parts.order)   # the exposition states the subject once in every part
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    half: Fraction = bar / 2
    if k < n:
        onset: Fraction = (entries[k].bar - 1) * bar
        # The exposition entry's key is the ENTRY's, never the grid slot under it: a tonal answer's grid slot at this
        # very downbeat is the HOME key by design (its head answers at the fourth).
        at: WeaveComplex = station_at_key(cx=cx, key=entries[k].local_key)
        return Block(exposition_candidates(cx=at, entries=entries, k=k, onset=onset, used=used,
                                           last=last_pitches(prefix)),
                     (f"exposition step {k + 1} (bar {entries[k].bar})", partial(
                         exposition_candidates, cx=at, entries=entries, k=k, onset=onset, used=frozenset(), last={})),
                     k + 1)
    last: dict[int, int] = last_pitches(prefix)
    target: Fraction = (entries[k].bar - 1) * bar if k < len(entries) else body_bars * bar
    stamp: WovenStamp | None = pending_stamp(stamps, prefix, before=target)   # an interior cadence before it
    chunk, busy = march_chunk(prefix, target if stamp is None else stamp.start, half)   # S25 / S36's overhang
    if chunk is not None:
        onset, copies = chunk
        station: WeaveComplex = station_complex(cx=cx, grid=grid, onset=onset)
        copies = marchable_copies(cx=station, plan_cx=cx, grid=grid, onset=onset, copies=copies,
                                  total=int(((target if stamp is None else stamp.start) - onset) / half))
        direction: int = -1 if int(onset / half) % 2 == 0 else 1  # lawcheck: L028 half-bar index parity, a plain count not a musical unit
        return Block(march_candidates(cx=station, onset=onset, copies=copies,
                                      direction=direction, seed=int(onset / half),
                                      levels=planned_levels(cx=cx, grid=grid, onset=onset, copies=copies),
                                      used=used, last=last, busy=busy), None, k)
    if stamp is not None:
        return Block(stamp_candidates(cx=cx, stamp=stamp, cursor=_end(prefix), last=last, grid=grid), None, k)
    if k >= len(entries):
        return None
    entry: EntrySpec = entries[k]
    at = station_complex(cx=cx, grid=grid, onset=target)
    room = stretto_room(entries=entries, k=k, stamps=stamps, target=target, bar=bar, body_bars=body_bars)
    return Block(entry_candidates(cx=at, entry=entry, onset=target, used=used, last=last, room=room),
                 (f"the bar-{entry.bar} {entry.treatment} entry ({entry.local_key}, subject in voice "
                  f"{entry.lead_voice})", partial(entry_candidates, cx=at, entry=entry, onset=target,
                                                 used=frozenset(), last={}, room=room)),
                 k + 1)


def plays(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, grid: HarmonicGrid | None,
          stamps: tuple[WovenStamp, ...], k: int, prefix: list[Placed], used: frozenset,
          why: dict[str, int] | None = None) -> bool:
    """Whether the block after *prefix* (entry index *k*) has a candidate whose sounded block adds no hard fault --
    the fact a block reads before it commits; True where the body is complete. Where it has none, *why* (when given)
    counts the fault kinds that refused that block's candidates, keyed ``after <station>: <kind>`` (``empty`` for a
    stream with no candidate at all): the executor's refusal names what killed the block after."""
    block = next_block(cx=cx, entries=entries, body_bars=body_bars, prefix=prefix, k=k, used=used, grid=grid,
                       stamps=stamps)
    if block is None:
        return True
    known: dict[Fraction, frozenset[tuple]] = {}
    seen: dict[str, int] = {}
    for block_, _coord in block.stream:
        added = added_faults(cx, prefix, as_heard(block_, grid=grid, rests=cx.rests), known, stamp_spans(stamps), grid)
        if not added:
            return True
        for kind in {str(fault[0]) for fault in added}:
            seen[kind] = seen.get(kind, 0) + 1
    station: str = "march/stamp" if block.fixed is None else block.fixed[0]
    for kind, n in (seen or {"empty": 1}).items():
        if why is not None:
            why[f"after {station}: {kind}"] = why.get(f"after {station}: {kind}", 0) + n
    return False
