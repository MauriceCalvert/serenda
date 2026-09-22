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
"""
import logging
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import partial

from common.domain import EntrySpec, HarmonicGrid
from weave.weave_alteration import sounded
from weave.weave_complex import WeaveComplex
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, last_pitches, surface_sorted, to_notes
from weave.weave_stated_dominant import stating
from weave.weave_station_key import station_at_key, station_complex
from weave.weaver_episode import march_candidates
from weave.weaver_exposition import exposition_candidates
from weave.weaver_station import entry_candidates

_logger: logging.Logger = logging.getLogger(__name__)

_NODE_CAP: int = 20000            # backtracking-search node budget; exhaustion refuses the piece
_MAX_MARCH_COPIES: int = 4        # a stepped march leaves the register beyond this (the reference's ceiling)
_GATE_WINDOW_BARS: int = 6   # every hard fault is local (parallels/masked/range within a bar or two;
#                              literal-repeat over <=4 consecutive bars), so a block can only fault
#                              against the last few bars -- the full surface is gated once at the end.

Candidates = Iterator[tuple[list[Placed], tuple]]
Fixed = tuple[str, Callable[[], Candidates]]   # a fixed station's name, and its NOVELTY-BLIND stream


@dataclass(frozen=True)
class Unplaceable:
    """The search's proven refusal: the fixed ``station`` has no candidate under any prefix, so the
    itinerary has no assembly at all. It is not ``None``, so it returns through every ``_try`` at
    once, drawing no further candidate."""
    station: str


def _end(placed: list[Placed]) -> Fraction:
    """The latest note-off in ``placed`` -- the real end of the material, which drives the next gap
    (a stretto/delayed treatment occupies MORE than one bar, a breath LESS, so the plan's bar count
    cannot be trusted for episode placement)."""
    return max((p.off for p in placed), default=Fraction(0))


def _clean_with(cx: WeaveComplex, prefix: list[Placed], block: list[Placed]) -> bool:
    """True iff ``block`` keeps the surface hard-fault clean at the DEPLOYMENT compass (counterpoint
    AND range -- the same gate ``weave_realise`` runs at the end). Gated over a local WINDOW: the new
    block against the last ``_GATE_WINDOW_BARS`` bars, since every hard fault is local (a block can
    only clash with nearby material). The full-surface gate at the end is the final authority."""
    if not block:
        return True
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    since: Fraction = min(p.onset for p in block) - _GATE_WINDOW_BARS * bar
    window: list[Placed] = [p for p in prefix if p.off > since] + block
    return not gate_faults(notes=to_notes(surface_sorted(window), cx.key), metre=cx.metre,
                           compass=cx.compass)


def _next_chunk(cursor: Fraction, target: Fraction, half: Fraction) -> tuple[Fraction, int] | None:
    """The next march chunk ``(onset, copies)`` filling toward ``target``, END-ANCHORED so the last
    chunk abuts ``target`` and any sub-half-bar remainder is a breath at the START (after the previous
    block), never a dead gap before the entry. ``None`` when under a half-bar-pair remains -- too
    small to march, so the caller places the entry (a breath at most a minim, absorbed by its seat)."""
    total: int = int((target - cursor) / half)
    if total < 2:
        return None
    onset: Fraction = target - total * half
    copies: int = min(_MAX_MARCH_COPIES, total)
    if total - copies == 1:
        copies -= 1
    return onset, copies


def _assemble(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
              k: int, used: frozenset, budget: list[int],
              grid: HarmonicGrid | None) -> list[Placed] | Unplaceable | None:
    """Step-3 global gate-repair as a backtracking first-fit. ``k`` is the next development entry to
    place (the tail follows ``k == len(entries)``). At each step: fill the gap toward the next block
    with a MARCH (its whole certified model table, novelty-guarded), else place the ENTRY (its whole
    certified candidate progression). Keep the first candidate that leaves the surface clean AND lets
    the rest assemble; else advance it, and on exhaustion backtrack to the offending earlier block.
    ``None`` when no clean assembly exists within the node budget -- the honest refuse; ``Unplaceable``
    when a fixed station (an exposition step, an entry) proves that none exists at all.

    Every block's candidates are drawn against its STATION complex (``weave_station_key``): ``cx``
    read in the key the plan sounds at that block's onset, so the block is a REAL transposition to
    its station and sounds the station's own scale (#0411). ``cx`` itself stays the HOME complex --
    the compass, the metre and the surface gate are key-independent.

    A block that holds a DWELL (a march, a stretto) is also handed ``last_pitches(prefix)`` -- each
    voice's last sounding pitch -- so its first held tone continues the dwell voice's own line
    instead of restarting at the floor of its lane (#0430). The novelty-blind stream a FIXED station
    is probed with passes an EMPTY map, which drops the reach bound and so enumerates a superset:
    ``Unplaceable`` stays a proof.

    A MARCH is offered only where it SOUNDS the leading tone of every planned dominant it
    completes (``weave_stated_dominant.stating``, #0411): an episode's harmony is authored, so the
    march that lays it must state it. Entries and the exposition are not gated -- their bar's chord
    is read from their own line -- so no fixed station's proof changes."""
    n: int = len(cx.lines)
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    half: Fraction = bar / 2
    if k < n:
        onset: Fraction = (entries[k].bar - 1) * bar
        # The exposition entry's key is the ENTRY's, never the grid slot under it: a tonal
        # answer's grid slot at this very downbeat is the HOME key by design (its head answers at
        # the fourth), and reading it there made the answer an exact octave copy of the subject.
        at: WeaveComplex = station_at_key(cx=cx, key=entries[k].local_key)
        stream = exposition_candidates(cx=at, entries=entries, k=k, onset=onset, used=used)
        fixed: Fixed = (f"exposition step {k + 1} (bar {entries[k].bar})", partial(
            exposition_candidates, cx=at, entries=entries, k=k, onset=onset, used=frozenset()))
        return _try(cx, entries, body_bars, prefix, k + 1, used, budget, stream, fixed, grid)
    cursor: Fraction = _end(prefix)
    last: dict[int, int] = last_pitches(prefix)
    target: Fraction = (entries[k].bar - 1) * bar if k < len(entries) else body_bars * bar
    chunk = _next_chunk(cursor, target, half)
    if chunk is not None:
        onset, copies = chunk
        direction: int = -1 if int(onset / half) % 2 == 0 else 1  # lawcheck: L028 half-bar index parity, a plain count not a musical unit
        stream = stating(stream=march_candidates(
            cx=station_complex(cx=cx, grid=grid, onset=onset), onset=onset, copies=copies,
            direction=direction, seed=int(onset / half), used=used, last=last),
            prefix=prefix, grid=grid)
        return _try(cx, entries, body_bars, prefix, k, used, budget, stream, None, grid)
    if k >= len(entries):
        return prefix
    entry: EntrySpec = entries[k]
    at = station_complex(cx=cx, grid=grid, onset=target)
    stream = entry_candidates(cx=at, entry=entry, onset=target, used=used, last=last)
    fixed = (f"the bar-{entry.bar} {entry.treatment} entry ({entry.local_key}, subject in voice "
             f"{entry.lead_voice})", partial(entry_candidates, cx=at, entry=entry, onset=target,
                                            used=frozenset(), last={}))
    return _try(cx, entries, body_bars, prefix, k + 1, used, budget, stream, fixed, grid)


def _try(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
         next_k: int, used: frozenset, budget: list[int], stream: Candidates,
         fixed: Fixed | None, grid: HarmonicGrid | None) -> list[Placed] | Unplaceable | None:
    """Take the first candidate ``(block, coord)`` from ``stream`` that keeps the surface clean and
    lets the rest assemble; else advance. Records the coordinate so the novelty rule holds. A result
    that is not ``None`` -- the surface, or an ``Unplaceable`` from deeper in -- returns at once.

    A drawn block is first SOUNDED (``weave_alteration.sounded``): the raise the plan's own slots
    warrant, applied before the gate sees it, so the search certifies the pitches that sound rather
    than the natural ones the station key mints (#0411). A raise can make a block fault, and the
    search then advances to the next candidate exactly as it does for any other fault. With no grid,
    or with every covered warrant empty, the block is returned unchanged and nothing moves.

    ``fixed`` names a FIXED station and yields its candidates with the novelty set EMPTY. When
    ``stream`` yields nothing, a march (``fixed`` None) is an ordinary dead end, and so is a fixed
    station whose novelty-blind stream still yields (a stretto or inversion skips a used coordinate;
    a plain statement never does). A fixed station with no novelty-blind candidate is ``Unplaceable``:
    no prefix can place it."""
    drawn: bool = False
    for block, coord in stream:
        drawn = True
        budget[0] -= 1
        if budget[0] < 0:
            return None
        heard: list[Placed] = sounded(block=block, grid=grid)
        if not _clean_with(cx, prefix, heard):
            continue
        done = _assemble(cx, entries, body_bars, prefix + heard, next_k, used | {coord}, budget,
                         grid)
        if done is not None:
            return done
    if drawn or fixed is None:
        return None
    station, blind = fixed
    return Unplaceable(station=station) if next(blind(), None) is None else None


def weave_itinerary(
    *, cx: WeaveComplex, entries: list[EntrySpec], body_bars: int,
    grid: HarmonicGrid | None = None,
) -> list[Placed] | None:
    """The woven body surface for a bare entry itinerary against ``cx`` (pre-fragmentation, pre-gate),
    assembled by the Step-3 global gate-repair. The engine core: ``weaver.weave`` adapts a
    ``FormalPlan`` onto it, and a concocted reference plan drives it directly. Returns ``None`` -- the
    HONEST REFUSE -- when no gate-clean assembly exists in budget, or when a fixed station has no
    candidate at all (logged, naming the station): the complex does not admit this itinerary. The
    driver then SUBSTITUTES the next pool subject (operator ruling 2026-08-31).

    ``grid`` is the plan's harmonic grid -- the carrier of the key journey, which decides each
    block's STATION key AND, per note, the raise each slot warrants (#0411, ``weave_station_key``
    and ``weave_alteration``). Omitting it weaves every block in ``cx.key`` with no alteration, the
    pre-station behaviour the grid-free frame/prototype path keeps."""
    n: int = len(cx.lines)
    assert len(entries) >= n, f"exposition needs >= {n} entries, itinerary has {len(entries)}"
    surface = _assemble(cx, entries, body_bars, [], 0, frozenset(), [_NODE_CAP], grid)
    if isinstance(surface, Unplaceable):
        _logger.info(
            "weave: %s has no candidate for this complex (%s) under any earlier choice -- the "
            "itinerary cannot be assembled; refused without re-searching the blocks before it",
            surface.station, cx.key)
        return None
    if surface is None:
        return None
    return surface_sorted(surface)
