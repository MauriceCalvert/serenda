# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""The woven fugue's SUBJECT CERTIFICATE (docs/Tier3_Design/plan_execute.md S4.2, S7.3): before a subject is woven,
every FIXED station of its plan -- each exposition step and each development entry, placed at its plan bar -- must
offer at least one candidate. Read novelty-blind and context-free (no coordinate used, no last pitches: the stream is a
superset of any the executor will draw there), so a station with none is unplaceable under ANY earlier choice -- the
proof the search's old ``Unplaceable`` probe found only after weaving up to it, now read at plan time. The exposition, opening on nothing, must also ASSEMBLE as the executor lays it, each step
leaving the next a clean candidate (``weave_expo_plan.exposition_assembles``; F/1018: a first step whose one candidate
left the second none). Each gap's OPENING MARCH is read the same way (``_dead_march``; sinfonia Dm/4476: a march
that dropped the leading tone on its own killed 294 statement candidates in the executor, over 180 s). The 24-seed
measurement (phase 2 step 1): 19 of 24 strict weaves died at a station with no candidate at all, the subject's.

The planner takes the first subject whose plan is certified (``driver_weave.plannable``): the operator's "try another"
decided before a note is woven, never after a refusal.
"""
from collections.abc import Callable, Iterator
from dataclasses import replace
from fractions import Fraction

from common.domain import EntrySpec, FormalPlan
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed
from weave.weave_stamp import WovenStamp, as_heard, stamp_spans
from weave.weave_window_faults import added_faults
from weave.weave_station_key import station_at_key, station_complex
from weave.weaver import register_planned
from weave.weaver_exposition import exposition_candidates
from weave.weave_expo_plan import exposition_assembles
from weave.weave_march_copies import marchable_copies, unmarchable_gap
from weave.weave_march_plan import planned_levels
from weave.weaver_episode import march_candidates
from weave.weaver_search_steps import _next_chunk, stretto_room
from weave.weave_entry import level_feasible
from weave.weave_line import relevelled
from weave.weaver_key import level_for_key
from weave.weaver_station import VARIED_TAG, _VARIANTS_OFFERED, _inversion, _statement, entry_candidates


def uncovered(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...]) -> str | None:
    """The first fixed station of *plan* with no candidate against *cx* (named), None where every one has one."""
    planned: WeaveComplex = register_planned(cx, plan)
    entries: list[EntrySpec] = plan.entries
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    for k, entry in enumerate(entries):
        if entry.stretto_options:
            continue
        if not _exists(cx=planned, plan=plan, stamps=stamps, k=k, bar=bar):
            return (f"the bar-{entry.bar} {'exposition' if k < len(cx.parts.order) else entry.treatment} entry "
                    f"({entry.local_key}, subject in voice {entry.lead_voice}) has no candidate clean on its own")
    if gap := unmarchable_gap(cx=cx, plan_cx=planned, entries=entries, grid=plan.harmonic_grid):
        return gap
    if gap := _dead_march(cx=planned, plan=plan, stamps=stamps, bar=bar):
        return gap
    if not exposition_assembles(cx=planned, entries=entries, grid=plan.harmonic_grid, stamps=stamps):
        return "the exposition does not assemble: a step leaves the next none that sounds clean against it"
    return None


Clean = Callable[[Iterator[tuple[list[Placed], tuple]]], bool]   # whether a stream yields a block clean on its own


def _exists(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...], k: int, bar: Fraction) -> bool:
    """Whether station *k* offers a candidate CLEAN ON ITS OWN, read as the executor would draw it, novelty-blind and
    context-free (``_entry_exists``: no ranking). A candidate's own hard fault is one it adds to ANY surface (the
    executor gates a block by the faults it adds to its window, ``weave_window_faults.added_faults``), so a station
    whose every candidate faults alone is dead under every earlier choice (trio_sonata F/1018: a bar-8 inversion's
    three candidates, each striking an unresolved 2nd or a parallel within itself, killed every one of 89 marches
    before it)."""
    entries: list[EntrySpec] = plan.entries
    onset: Fraction = (entries[k].bar - 1) * bar
    spans = stamp_spans(stamps)

    def clean(stream: Iterator[tuple[list[Placed], tuple]]) -> bool:
        return any(not added_faults(cx, [], as_heard(block, grid=plan.harmonic_grid, rests=cx.rests), {}, spans,
                                    plan.harmonic_grid) for block, _coord in stream)
    if k < len(cx.parts.order):
        return clean(exposition_candidates(cx=station_at_key(cx=cx, key=entries[k].local_key), entries=entries, k=k,
                                           onset=onset, used=frozenset(), last={}))
    room = stretto_room(entries=entries, k=k, stamps=stamps, target=onset, bar=bar, body_bars=plan.body_bars)
    return _entry_exists(cx=station_complex(cx=cx, grid=plan.harmonic_grid, onset=onset), entry=entries[k],
                         onset=onset, clean=clean, room=room)


def _dead_march(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...], bar: Fraction) -> str | None:
    """The first gap whose OPENING march chunk offers no candidate clean on its own, named; None where each has one.

    `unmarchable_gap` asks only whether a sequence model exists; a model can exist whose every march still faults on
    its own (sinfonia Dm/4476, grail: each march into the bar-4 statement's gap drops the minor dominant's leading
    tone, `weave_leading_tone`), and the executor then refused all 294 statement candidates one by one, each by the
    dead march after it, for over 180 s. The chunk is sized, levelled and directed as `weave_next_block.next_block`
    draws it after a prefix that ends where the earlier entry's subject ends, and read like a fixed station
    (`_exists`): novelty-blind, context-free, the first clean candidate ends the read."""
    half: Fraction = bar / 2
    length: Fraction = sum(cx.lines[0].durations, Fraction(0))
    held: Fraction = -(-length // half) * half
    spans = stamp_spans(stamps)
    grid = plan.harmonic_grid
    for earlier, later in zip(plan.entries, plan.entries[1:]):
        target: Fraction = (later.bar - 1) * bar
        chunk = _next_chunk((earlier.bar - 1) * bar + held, target, half)
        # A gap holding an interior cadence marches toward its stamp instead (`next_block`): not read here.
        if chunk is None or any((earlier.bar - 1) * bar <= s.start < target for s in stamps):
            continue
        start, copies = chunk
        total: int = int((target - start) / half)
        station: WeaveComplex = station_complex(cx=cx, grid=grid, onset=start)
        copies = marchable_copies(cx=station, plan_cx=cx, grid=grid, onset=start, copies=copies, total=total)
        direction: int = -1 if int(start / half) % 2 == 0 else 1  # lawcheck: L028 half-bar index parity, as next_block
        stream = march_candidates(cx=station, onset=start, copies=copies, direction=direction, seed=int(start / half),
                                  levels=planned_levels(cx=cx, grid=grid, onset=start, copies=copies),
                                  used=frozenset(), last={}, busy={})
        if not any(not added_faults(cx, [], as_heard(block, grid=grid, rests=cx.rests), {}, spans, grid)
                   for block, _coord in stream):
            return (f"the march opening the gap before the bar-{later.bar} {later.treatment} entry "
                    f"({later.local_key}) has no candidate clean on its own")
    return None


def _entry_exists(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, clean: Clean, room: object = None) -> bool:
    """Whether the station's novelty-blind, context-free stream (`weaver_station.entry_candidates` with nothing used and
    no last pitches) yields a candidate *clean* on its own -- read WITHOUT ranking its variants: a statement's or an
    inversion's stream is its variants' and the plain complex's, so it yields one exactly when one of them does, the
    plain first, the cheapest (the certificate's reading, plan_execute.md S4.2: ranking every variant by a full
    check_piece took 38 s of a work)."""
    if entry.treatment in ("stretto", "mirror_stretto"):
        return clean(entry_candidates(cx=cx, entry=entry, onset=onset, used=frozenset(), last={}, room=room))
    inverted: bool = entry.treatment == "inversion"
    one = _inversion if inverted else _statement
    want: int = level_for_key(cx.key, entry.local_key)
    offered = (entry.varied or ())[:_VARIANTS_OFFERED] if inverted else (entry.varied or ())  # as each stream offers
    variants = [(k, replace(cx, lines=tuple(relevelled(ln, lv) for ln, lv in zip(cx.lines, variant))))
                for k, variant in enumerate(offered)]
    return any(clean(one(cx=vcx, entry=entry, onset=onset, used=frozenset(), last={}, tag=tag))
               for vcx, tag in [(cx, ())] + [(v, (VARIED_TAG, k)) for k, v in variants
                                             if inverted or level_feasible(v, want)])
