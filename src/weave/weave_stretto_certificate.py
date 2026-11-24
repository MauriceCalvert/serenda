"""Certify the complete registered stretto itinerary before committing a woven plan."""
from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction

from common.domain import EntrySpec, FormalPlan
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed
from weave.weave_stamp import WovenStamp, as_heard, stamp_spans
from weave.weave_station_key import station_complex
from weave.weave_stretto import mirror_line
from weave.weave_stretto_plan import stretto_blocks, stretto_followers
from weave.weave_stretto_seats import subject_seats
from weave.weave_window_faults import added_faults
from weave.weaver import register_planned
from weave.weaver_key import level_for_key
from weave.weaver_search_steps import stretto_room
from weave.weaver_station import StrettoCoord, _levels, entry_candidates
from weave.weaver_station_stretto import STRETTO_KINDS, StrettoOption


def _blocks(cx: WeaveComplex, entry: EntrySpec, onset: Fraction) -> Iterator[tuple[list[Placed], StrettoCoord]]:
    assert entry.delay is not None and entry.delay > 0, f"bar {entry.bar}: missing certified stretto delay"
    mirror = entry.treatment == "mirror_stretto"
    answer = mirror_line(cx.lines[0]) if mirror else cx.lines[0]
    lead = entry.lead_voice
    for level in _levels(cx, level_for_key(cx.key, entry.local_key)):
        for follower in stretto_followers(cx.parts, lead):
            coord = StrettoCoord(entry.treatment, level, entry.delay, lead, follower)
            for octaves in subject_seats(cx=cx, answer=answer, lead=lead, follower=follower, level=level):
                for block in stretto_blocks(
                    cx=cx, delta=entry.delay, lead=lead, follower=follower, level=level, onset=onset,
                    prov=f"{'mst' if mirror else 'st'}.b{entry.bar}", last={}, answer=answer, octaves=octaves,
                ):
                    yield block, coord


def _option(coord: StrettoCoord, notes: list[Placed]) -> StrettoOption:
    supporting: dict[int, Placed] = {}
    for note in notes:
        if note.voice not in (coord.lead, coord.follower):
            supporting.setdefault(note.voice, note)
    return StrettoOption(coord, tuple(notes), tuple(supporting.values()))


def _options(cx: WeaveComplex, plan: FormalPlan, k: int, stamps: tuple[WovenStamp, ...]
             ) -> tuple[tuple[StrettoOption, ...], str | None]:
    entry = plan.entries[k]
    onset = (entry.bar - 1) * plan.bar_length
    grid, spans = plan.harmonic_grid, stamp_spans(stamps)
    local = station_complex(cx=cx, grid=grid, onset=onset)
    room = stretto_room(entries=plan.entries, k=k, stamps=stamps, target=onset,
                        bar=plan.bar_length, body_bars=plan.body_bars)
    successor = local if room.soft is None else station_complex(cx=cx, grid=grid, onset=room.soft)
    supported = timed = clean = False
    options: list[StrettoOption] = []
    for block, coord in _blocks(local, entry, onset):
        supported = True
        if not room.admits(successor, block, coord.follower):
            continue
        timed = True
        heard = as_heard(block, grid=grid, rests=cx.rests)
        if added_faults(cx, [], heard, {}, spans, grid):
            continue
        clean = True
        if room.soft is not None and max(p.off for p in heard) > room.soft:
            known: dict[Fraction, frozenset[tuple]] = {}
            following = entry_candidates(cx=successor, entry=plan.entries[k + 1], onset=room.soft,
                                         used=frozenset(), last={})
            if all(added_faults(cx, heard, as_heard(next_block, grid=grid, rests=cx.rests), known, spans, grid)
                   for next_block, _ in following):
                continue
        options.append(_option(coord, block))
    if options:
        return tuple(options), None
    reason = ("no complete block with support in the registered seats" if not supported else
              f"no supported block fits the available time (hard end {room.hard}, next entry {room.soft}, "
              f"next lead {room.soft_lead})" if not timed else
              "no supported block passes the sounding checker" if not clean else
              "no supported block leaves a clean dovetail into the next entry")
    return (), f"bar {entry.bar} {entry.treatment} at {entry.delay} ({local.key}, lead v{entry.lead_voice}): {reason}"


def certify_strettos(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...]
                    ) -> tuple[FormalPlan, str | None]:
    """Accept all stretto obligations together, using the same layout, register, grid and cadence horizons."""
    registered = register_planned(cx, plan)
    entries = list(plan.entries)
    refusals: list[str] = []
    for k, entry in enumerate(entries):
        if entry.treatment not in STRETTO_KINDS:
            continue
        options, refusal = _options(registered, plan, k, stamps)
        if refusal is None:
            entries[k] = replace(entry, stretto_options=options)
        else:
            refusals.append(refusal)
    return (plan, "; ".join(refusals)) if refusals else (replace(plan, entries=entries), None)
