# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""The woven fugue's SUBJECT CERTIFICATE (docs/Tier3_Design/plan_execute.md S4.2, S7.3): before a subject is woven,
every FIXED station of its plan -- each exposition step and each development entry, placed at its plan bar -- must
offer at least one candidate. Read novelty-blind and context-free (no coordinate used, no last pitches: the stream is a
superset of any the executor will draw there), so a station with none is unplaceable under ANY earlier choice -- the
proof the search's ``Unplaceable`` probe found only after weaving up to it, now read at plan time. The exposition, opening on nothing, must also ASSEMBLE as the executor lays it, each step
leaving the next a clean candidate (``weave_expo_plan.exposition_assembles``; F/1018: a first step whose one candidate
left the second none). The 24-seed
measurement (phase 2 step 1): 19 of 24 strict weaves died at a station with no candidate at all, the subject's.

The planner takes the first subject whose plan is certified (``driver_weave.plannable``): the operator's "try another"
decided before a note is woven, never after a refusal.
"""
from collections.abc import Iterator
from fractions import Fraction

from common.domain import EntrySpec, FormalPlan
from weave.weave_complex import WeaveComplex
from weave.weave_stamp import WovenStamp
from weave.weave_station_key import station_at_key, station_complex
from weave.weaver import register_planned
from weave.weaver_exposition import exposition_candidates
from weave.weave_expo_plan import exposition_assembles
from weave.weaver_search_steps import stretto_room
from weave.weaver_station import entry_candidates


def uncovered(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...]) -> str | None:
    """The first fixed station of *plan* with no candidate against *cx* (named), None where every one has one."""
    planned: WeaveComplex = register_planned(cx, plan)
    entries: list[EntrySpec] = plan.entries
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    for k, entry in enumerate(entries):
        if next(_stream(cx=planned, plan=plan, stamps=stamps, k=k, bar=bar), None) is None:
            return (f"the bar-{entry.bar} {'exposition' if k < len(cx.parts.order) else entry.treatment} entry "
                    f"({entry.local_key}, subject in voice {entry.lead_voice}) has no candidate")
    if not exposition_assembles(cx=planned, entries=entries, grid=plan.harmonic_grid, stamps=stamps):
        return "the exposition does not assemble: a step leaves the next none that sounds clean against it"
    return None


def _stream(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...], k: int,
            bar: Fraction) -> Iterator[tuple]:
    """Station *k*'s novelty-blind, context-free candidate stream, as ``weaver_search._assemble`` draws it."""
    entries: list[EntrySpec] = plan.entries
    onset: Fraction = (entries[k].bar - 1) * bar
    if k < len(cx.parts.order):
        return exposition_candidates(cx=station_at_key(cx=cx, key=entries[k].local_key), entries=entries, k=k,
                                     onset=onset, used=frozenset(), last={})
    room = stretto_room(entries=entries, k=k, stamps=stamps, target=onset, bar=bar, body_bars=plan.body_bars)
    return entry_candidates(cx=station_complex(cx=cx, grid=plan.harmonic_grid, onset=onset), entry=entries[k],
                            onset=onset, used=frozenset(), last={}, room=room)
