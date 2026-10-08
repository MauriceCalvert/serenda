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
from weave.weave_deployed import WovenBody
from weave.weave_gate import Span, gate_faults, relaxed_kinds
from weave.weave_leading_tone import dropped_slots
from weave.weave_march_plan import planned_levels
from weave.weave_note import Placed, last_pitches, overlaps, surface_sorted, to_notes
from weave.weave_record import owned
from weave.weave_search_budget import SearchBudget, variation_report
from weave.weave_stamp import WovenStamp, as_heard, pending_stamp, stamp_candidates, stamp_spans
from weave.weave_station_key import station_at_key, station_complex
from weave.weaver_episode import march_candidates
from weave.weaver_exposition import exposition_candidates
from weave.weaver_search_steps import Unplaceable, _end, march_chunk, recorded, stretto_room
from weave.weaver_station_stretto import StrettoRoom
from weave.weaver_station import VARIED_TAG, entry_candidates
from weave.weave_veto import veto_faults

_logger: logging.Logger = logging.getLogger(__name__)

# The backtracking search's node budget; exhaustion is the honest refuse. MEASURED (plan_fidelity_spec.md S28, 473
# weaves): successful assemblies spend a median of 47 nodes, the largest 911; a refusal that returns, at most 246.
# The old 20,000 only ever bit as an hour's grind on a subject that could neither assemble nor prove itself
# Unplaceable; 1,000 keeps every measured success and refuses such a subject in minutes.
_NODE_CAP: int = 1000             # backtracking-search node budget; exhaustion refuses the piece
_GATE_WINDOW_BARS: int = 6   # every hard fault is local (parallels/masked/range within a bar or two;
#                              literal-repeat over <=4 consecutive bars), so a block can only fault
#                              against the last few bars -- the full surface is gated once at the end.

Candidates = Iterator[tuple[list[Placed], tuple]]
Fixed = tuple[str, Callable[[], Candidates]]   # a fixed station's name, and its NOVELTY-BLIND stream


def _added_faults(cx: WeaveComplex, prefix: list[Placed], block: list[Placed],
                  known: dict[Fraction, frozenset[tuple]], cadences: tuple[Span, ...],
                  grid: HarmonicGrid | None = None) -> frozenset[tuple]:
    """The hard faults ``block`` ADDS (empty == clean) to the surface at the DEPLOYMENT compass (counterpoint
    AND range -- the same gate ``weave_realise`` runs at the end). Gated over a local WINDOW: the new
    block against the last ``_GATE_WINDOW_BARS`` bars, since every hard fault is local (a block can
    only clash with nearby material). The full-surface gate at the end is the final authority.

    The block is judged by the faults it ADDS -- the window's with it, less the same window's without
    it -- because the window's cut is not music: it drops the note that approaches a dissonance at its
    left edge, so a prepared dissonance there reads as unprepared and was charged to every block judged
    against it. Sinfonia G seed 2004 (published B_007's brief): one pool subject's bar-13 stretto had 12
    candidates clean on their own, each refused for a bar-7 dissonance six bars back, and the search
    re-enumerated ~1460 prefixes until its 20000-node budget ran out (771 s). A fault the block causes,
    at the seam or earlier in the window, is new and still refuses.

    *known* holds the window's faults WITHOUT a block, by window start, for this one *prefix*: every
    candidate of a station opens its window at the same place, so the context's faults are the same
    for all of them and are read once (the caller owns one map per prefix). Organ trio C seed 4 gated
    ~20000 candidates at ~86 ms each, re-reading that same context every time (13% of the CPU).

    A block one of whose parts runs into a note the prefix still sounds in that part is refused outright
    (``weave_note.overlaps``): a part is monophonic, and no gate can read such a surface (fugue4 Dm 5 on one
    harpsichordist: a stretto follower entering on bar 17's last beat ran into the bar-18 entry in the same part)."""
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    since: Fraction = min((p.onset for p in block), default=Fraction(0)) - _GATE_WINDOW_BARS * bar
    context: list[Placed] = [p for p in prefix if p.off > since]
    if not block or overlaps(context, block):
        return overlaps(context, block)
    if since not in known:
        known[since] = _window_faults(cx, context, cadences, grid)
    return _window_faults(cx, context + block, cadences, grid) - known[since]


def _window_faults(cx: WeaveComplex, window: list[Placed], cadences: tuple[Span, ...],
                  grid: HarmonicGrid | None = None) -> frozenset[tuple]:
    """The hard faults of *window*: the pair gate's, keyed (kind, onset, voices) -- every weave's admitting
    the piece standard's silent kinds off the interior *cadences* (``weave_gate.relaxed_kinds``) -- then the woven
    fusion / collision veto's hits on the complex's vetoed pairs (stage M4), keyed by the hit itself (its families
    report different records; the same notes give the same record) -- and every minor dominant slot of *grid* the
    window attacks that sounds its leading tone's natural and never the leading tone (his R23,
    ``weave_leading_tone``; none with no grid, the grid-free path's)."""
    if not window:
        return frozenset()
    notes = to_notes(surface_sorted(window), cx.key)
    gate = {(f.kind, f.onset, tuple(f.voices)) for f in gate_faults(
        notes=notes, metre=cx.metre, compass=cx.compass, relaxed=relaxed_kinds(),
        cadences=cadences)}
    veto = {("veto", repr(hit)) for hit in veto_faults(notes=notes, metre=cx.metre, veto=cx.veto)}
    return frozenset(gate | veto) | dropped_slots(notes=notes, grid=grid)   # his R23: a minor V's leading tone


def _assemble(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
              k: int, used: frozenset, budget: SearchBudget,
              grid: HarmonicGrid | None, stamps: tuple[WovenStamp, ...] = ()) -> WovenBody | Unplaceable | None:
    """Step-3 global gate-repair as a backtracking first-fit. ``k`` is the next development entry to
    place (the tail follows ``k == len(entries)``). At each step: fill the gap toward the next block
    with a MARCH (its whole certified model table, novelty-guarded), else place the ENTRY (its whole
    certified candidate progression). Keep the first candidate that leaves the surface clean AND lets
    the rest assemble; else advance it, and on exhaustion backtrack to the offending earlier block.
    The complete assembly is a ``WovenBody`` with no stretto yet: each ``_try`` on the way back
    records the stretto it accepted (``recorded``). ``None`` when no clean assembly exists within the
    node budget -- the honest refuse; ``Unplaceable`` when a fixed station (an exposition step, an
    entry) proves that none exists at all.

    Every block's candidates are drawn against its STATION complex (``weave_station_key``): ``cx``
    read in the key the plan sounds at that block's onset, so the block is a REAL transposition to
    its station and sounds the station's own scale (#0411). ``cx`` itself stays the HOME complex --
    the compass, the metre and the surface gate are key-independent.

    A block that holds a DWELL (a march, a stretto) is also handed ``last_pitches(prefix)`` -- each
    voice's last sounding pitch -- so its first held tone continues the dwell voice's own line
    instead of restarting at the floor of its lane (#0430). The novelty-blind stream a FIXED station
    is probed with passes an EMPTY map, which drops the reach bound and so enumerates a superset:
    ``Unplaceable`` stays a proof."""
    n: int = len(cx.parts.order)   # the exposition states the subject once in every part
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    half: Fraction = bar / 2
    if k < n:
        onset: Fraction = (entries[k].bar - 1) * bar
        # The exposition entry's key is the ENTRY's, never the grid slot under it: a tonal
        # answer's grid slot at this very downbeat is the HOME key by design (its head answers at
        # the fourth), and reading it there made the answer an exact octave copy of the subject.
        at: WeaveComplex = station_at_key(cx=cx, key=entries[k].local_key)
        stream = exposition_candidates(cx=at, entries=entries, k=k, onset=onset, used=used,
                                       last=last_pitches(prefix))
        fixed: Fixed = (f"exposition step {k + 1} (bar {entries[k].bar})", partial(
            exposition_candidates, cx=at, entries=entries, k=k, onset=onset, used=frozenset(), last={}))
        return _try(cx, entries, body_bars, prefix, k + 1, used, budget, stream, fixed, grid, stamps)
    cursor: Fraction = _end(prefix)
    last: dict[int, int] = last_pitches(prefix)
    target: Fraction = (entries[k].bar - 1) * bar if k < len(entries) else body_bars * bar
    stamp: WovenStamp | None = pending_stamp(stamps, prefix, before=target)   # an interior cadence before it
    chunk, busy = march_chunk(prefix, target if stamp is None else stamp.start, half)   # S25 / S36's overhang
    if chunk is not None:
        onset, copies = chunk
        direction: int = -1 if int(onset / half) % 2 == 0 else 1  # lawcheck: L028 half-bar index parity, a plain count not a musical unit
        stream = march_candidates(cx=station_complex(cx=cx, grid=grid, onset=onset), onset=onset,
                                  copies=copies, direction=direction, seed=int(onset / half),
                                  levels=planned_levels(cx=cx, grid=grid, onset=onset, copies=copies),
                                  used=used, last=last, busy=busy)
        return _try(cx, entries, body_bars, prefix, k, used, budget, stream, None, grid, stamps)
    if stamp is not None:
        return _try(cx, entries, body_bars, prefix, k, used, budget,
                    stamp_candidates(cx=cx, stamp=stamp, cursor=cursor, last=last, grid=grid), None, grid, stamps)
    if k >= len(entries):
        return WovenBody(surface=prefix)
    entry: EntrySpec = entries[k]
    at = station_complex(cx=cx, grid=grid, onset=target)
    room: StrettoRoom = stretto_room(entries=entries, k=k, stamps=stamps, target=target, bar=bar, body_bars=body_bars)
    stream = entry_candidates(cx=at, entry=entry, onset=target, used=used, last=last, room=room)
    fixed = (f"the bar-{entry.bar} {entry.treatment} entry ({entry.local_key}, subject in voice "
             f"{entry.lead_voice})", partial(entry_candidates, cx=at, entry=entry, onset=target,
                                            used=frozenset(), last={}, room=room))
    return _try(cx, entries, body_bars, prefix, k + 1, used, budget, stream, fixed, grid, stamps)


def _try(cx: WeaveComplex, entries: list[EntrySpec], body_bars: int, prefix: list[Placed],
         next_k: int, used: frozenset, budget: SearchBudget, stream: Candidates,
         fixed: Fixed | None, grid: HarmonicGrid | None,
         stamps: tuple[WovenStamp, ...] = ()) -> WovenBody | Unplaceable | None:
    """Take the first candidate ``(block, coord)`` from ``stream`` that keeps the surface clean and
    lets the rest assemble; else advance. Records the coordinate so the novelty rule holds. A result
    that is not ``None`` -- the woven body, or an ``Unplaceable`` from deeper in -- returns at once,
    the accepted candidate's stretto (if it is one) recorded on the body (``recorded``): only this
    successful path records, so a stretto drawn and then backtracked out of never is.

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
    known: dict[Fraction, frozenset[tuple]] = {}   # this prefix's window faults, by window start (_added_faults)
    for block, coord in stream:
        drawn = True
        if budget.spent():
            return None
        heard: list[Placed] = as_heard(block, grid=grid, rests=cx.rests)
        if budget.refuses(prefix, heard, _added_faults(cx, prefix, heard, known, stamp_spans(stamps), grid),
                          varied=VARIED_TAG in coord):
            continue
        done = _assemble(cx, entries, body_bars, prefix + owned(heard, coord, bar=entries[next_k - 1].bar, block=block),
                         next_k, used | {coord}, budget, grid, stamps)
        if done is not None:
            return recorded(done, coord, entries=entries, next_k=next_k, block=block, heard=heard, cx=cx, grid=grid,
                            stamps=stamps)
    if drawn or fixed is None:
        return None
    station, blind = fixed
    return Unplaceable(station=station) if next(blind(), None) is None else None


def weave_itinerary(
    *, cx: WeaveComplex, entries: list[EntrySpec], body_bars: int,
    grid: HarmonicGrid | None = None, stamps: tuple[WovenStamp, ...] = (),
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
    body: WovenBody | Unplaceable | None = _assemble(cx, entries, body_bars, [], 0, frozenset(), budget, grid, stamps)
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
