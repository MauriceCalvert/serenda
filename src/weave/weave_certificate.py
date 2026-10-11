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
from dataclasses import replace
from fractions import Fraction

from common.domain import EntrySpec, FormalPlan
from weave.weave_complex import WeaveComplex
from weave.weave_stamp import WovenStamp
from weave.weave_station_key import station_at_key, station_complex
from weave.weaver import register_planned
from weave.weaver_exposition import exposition_candidates
from weave.weave_expo_plan import exposition_assembles
from weave.weaver_search_steps import stretto_room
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
        if not _exists(cx=planned, plan=plan, stamps=stamps, k=k, bar=bar):
            return (f"the bar-{entry.bar} {'exposition' if k < len(cx.parts.order) else entry.treatment} entry "
                    f"({entry.local_key}, subject in voice {entry.lead_voice}) has no candidate")
    if not exposition_assembles(cx=planned, entries=entries, grid=plan.harmonic_grid, stamps=stamps):
        return "the exposition does not assemble: a step leaves the next none that sounds clean against it"
    return None


def _exists(*, cx: WeaveComplex, plan: FormalPlan, stamps: tuple[WovenStamp, ...], k: int, bar: Fraction) -> bool:
    """Whether station *k* offers a candidate, read as ``weaver_search._assemble`` would draw it, novelty-blind and
    context-free (``_entry_exists``: no ranking)."""
    entries: list[EntrySpec] = plan.entries
    onset: Fraction = (entries[k].bar - 1) * bar
    if k < len(cx.parts.order):
        return next(exposition_candidates(cx=station_at_key(cx=cx, key=entries[k].local_key), entries=entries, k=k,
                                          onset=onset, used=frozenset(), last={}), None) is not None
    room = stretto_room(entries=entries, k=k, stamps=stamps, target=onset, bar=bar, body_bars=plan.body_bars)
    return _entry_exists(cx=station_complex(cx=cx, grid=plan.harmonic_grid, onset=onset), entry=entries[k],
                        onset=onset, room=room)


def _entry_exists(*, cx: WeaveComplex, entry: EntrySpec, onset: Fraction, room: object = None) -> bool:
    """Whether the station's novelty-blind, context-free stream (`weaver_station.entry_candidates` with nothing used and no last
    pitches) yields a candidate -- read WITHOUT ranking its variants: a statement's or an inversion's stream is its
    variants' and the plain complex's, so it yields exactly when one of them does, the plain first, the cheapest (the
    certificate's reading, plan_execute.md S4.2: ranking every variant by a full check_piece took 38 s of a work)."""
    if entry.treatment in ("stretto", "mirror_stretto"):
        return next(entry_candidates(cx=cx, entry=entry, onset=onset, used=frozenset(), last={}, room=room),
                    None) is not None
    inverted: bool = entry.treatment == "inversion"
    one = _inversion if inverted else _statement
    want: int = level_for_key(cx.key, entry.local_key)
    offered = (entry.varied or ())[:_VARIANTS_OFFERED] if inverted else (entry.varied or ())  # as each stream offers
    variants = [(k, replace(cx, lines=tuple(relevelled(ln, lv) for ln, lv in zip(cx.lines, variant))))
                for k, variant in enumerate(offered)]
    return any(next(one(cx=vcx, entry=entry, onset=onset, used=frozenset(), last={}, tag=tag), None) is not None
               for vcx, tag in [(cx, ())] + [(v, (VARIED_TAG, k)) for k, v in variants
                                             if inverted or level_feasible(v, want)])
