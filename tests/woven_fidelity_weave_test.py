"""Tier B of the plan-fidelity checks (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S9): the REAL weave on hand-built
itineraries over Example A (``weave_itinerary`` with a hand grid: no rest pass, demud or FRAGEN, so the rest, stage
and FRAGEN families are out of scope here), its realisation record assembled as the woven path assembles it, read by
the entry and device families. A statement, a stretto and a mirror stretto itinerary each show NO unrecorded breach:
whatever the weave did differently from the plan, it recorded. A planned inversion that cannot seat is a station
with no candidate, and the executor asserts there (his R1: no plain statement as a device's substitute; plan_execute.md
S7.3: the subject's certificate keeps such a plan from being woven at all). A planned stretto sounds its planned lead (R19), its
planned delay (R2) and its follower's whole subject (R3) -- three plain tests since the stretto step (S25)."""
from dataclasses import replace
from fractions import Fraction

import pytest

from checker.woven_fidelity import woven_breaches
from checker.woven_fidelity_types import BreachStatus, FidelityBreach
from common.domain import EntrySpec, FormalPlan
from common.domain_deviation import Deviation
from common.testing.dto_builders import a_grid, a_pair, a_plan, a_slot
from tests.woven_surface_fixture import fidelity_input
from weave.weave_complex import WeaveComplex, example_a
from weave.weave_note import to_notes
from weave.weave_record_body import woven_record
from weave.weave_stretto import stretto_entries
from weave import weaver_station
from weave.weaver_search import weave_itinerary

_CX: WeaveComplex = example_a()
_BODY_BARS: int = 9
_BAR: Fraction = Fraction(1)
_SCOPE: frozenset[str] = frozenset({"entries", "devices"})
_MIRROR_DELAYS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 8), Fraction(1, 8))


def _entry(bar: int, lead: int, treatment: str = "statement", delay: Fraction | None = None) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=lead, treatment=treatment, register={}, delay=delay,
                     entry_bars=1, octaves={}, cause="exposition" if bar <= 3 else "arrival")


def _itinerary(fourth: EntrySpec) -> list[EntrySpec]:
    """The staggered exposition (bars 1-3), the planned entry at bar 4, a statement at bar 7."""
    return [_entry(1, 0), _entry(2, 1), _entry(3, 2), fourth, _entry(7, 1)]


def _breaches(entries: list[EntrySpec]) -> list[FidelityBreach]:
    grid = a_grid(slots=tuple(a_slot(start=Fraction(b), end=Fraction(b + 1), local_key="Am", root_pc=9,
                                     chord_pcs=frozenset({9, 0, 4})) for b in range(_BODY_BARS)))
    body = weave_itinerary(cx=_CX, entries=entries, body_bars=_BODY_BARS, grid=grid)
    plan: FormalPlan = a_plan(voice_count=3, total_bars=_BODY_BARS, entries=entries, cadences=[], harmonic_grid=grid)
    s, cs1 = _CX.lines[0], _CX.lines[1]
    pair = a_pair(subject_degrees=list(s.degrees), subject_durations=list(s.durations),
                  subject_pitch_levels=list(s.pitch_levels), cs1_degrees=list(cs1.degrees),
                  cs1_durations=list(cs1.durations), cs1_pitch_levels=list(cs1.pitch_levels), home_key="Am")
    record = woven_record(body=body, rested=body.surface, plan=plan, bar=_BAR)
    inp = fidelity_input(plan=plan, pair=pair, notes=to_notes(body.surface, _CX.key), record=record)
    return woven_breaches(inp, scope=_SCOPE)


def _unrecorded(found: list[FidelityBreach]) -> list[FidelityBreach]:
    return [b for b in found if b.status == BreachStatus.UNRECORDED]


def check_a_statement_itinerary_sounds_its_plan() -> None:
    found = _breaches(_itinerary(_entry(4, 0)))
    assert not _unrecorded(found), found


def check_a_stretto_itinerary_records_what_it_does_not_sound() -> None:
    delay: Fraction = stretto_entries(_CX, 0)[0]
    found = _breaches(_itinerary(_entry(4, 0, "stretto", delay)))
    assert not _unrecorded(found), found


@pytest.mark.parametrize("delay", _MIRROR_DELAYS)
def check_a_mirror_itinerary_records_what_it_does_not_sound(delay: Fraction) -> None:
    found = _breaches(_itinerary(_entry(4, 0, "mirror_stretto", delay)))
    assert not _unrecorded(found), found


def _members(found: list[FidelityBreach], bar: int) -> set[Deviation]:
    return {b.member for b in found if b.bar == bar and b.member is not None}


def check_a_planned_inversion_that_cannot_seat_is_a_station_with_no_candidate(monkeypatch) -> None:
    """His R1 (2026-10-05): a planned bar-4 inversion that does not seat (no mirror axis: Example A's own seats since
    the tables admit the dearer tier, plan_execute.md S7.3.4), and the station yields no plain statement as its
    substitute -- the station is empty, so the block before it (exposition step 3, which reads it before committing)
    asserts (the certificate, read before a subject is taken, keeps such a plan from reaching the weave). The same
    itinerary with a plain bar-4 statement assembles (the refusal is the device's, not the itinerary's)."""
    grid = a_grid(slots=tuple(a_slot(start=Fraction(b), end=Fraction(b + 1), local_key="Am", root_pc=9,
                                     chord_pcs=frozenset({9, 0, 4})) for b in range(_BODY_BARS)))
    assert weave_itinerary(cx=_CX, entries=_itinerary(_entry(4, 0, "inversion")), body_bars=_BODY_BARS,
                           grid=grid).surface                             # the fixture is live: it seats with axes
    monkeypatch.setattr(weaver_station, "_INVERSION_AXES", ())
    with pytest.raises(AssertionError, match=r"exposition step 3 .*'after the bar-4 inversion entry \(Am, subject in voice 0\): empty'"):
        weave_itinerary(cx=_CX, entries=_itinerary(_entry(4, 0, "inversion")), body_bars=_BODY_BARS, grid=grid)
    assert weave_itinerary(cx=_CX, entries=_itinerary(_entry(4, 0)), body_bars=_BODY_BARS, grid=grid).surface


def check_the_planned_stretto_lead_sounds() -> None:
    """The planned lead (part 0) leads the stretto (his R19), never the fixed geometry's foundation."""
    found = _breaches(_itinerary(_entry(4, 0, "stretto", stretto_entries(_CX, 0)[0])))
    assert Deviation.STRETTO_PARTS_FIXED not in _members(found, 4)


def check_the_planned_stretto_follower_sounds_whole() -> None:
    found = _breaches(_itinerary(_entry(4, 0, "stretto", stretto_entries(_CX, 0)[0])))
    assert Deviation.HEAD_STRETTO not in _members(found, 4)


def check_the_planned_stretto_delay_sounds() -> None:
    """A stretto planned at a delay the weave's table holds, but not first: the planned one sounds (his R2)."""
    found = _breaches(_itinerary(_entry(4, 0, "stretto", stretto_entries(_CX, 0)[1])))
    assert Deviation.DELAY_RECHOSEN not in _members(found, 4)


def check_an_unrecorded_substitution_is_caught_on_the_weave() -> None:
    """The REJECT half: a plain bar-4 statement under a plan that names an inversion there, its row carrying no
    deviation (a substituted device left unrecorded), is an unrecorded breach."""
    grid = a_grid(slots=tuple(a_slot(start=Fraction(b), end=Fraction(b + 1), local_key="Am", root_pc=9,
                                     chord_pcs=frozenset({9, 0, 4})) for b in range(_BODY_BARS)))
    body = weave_itinerary(cx=_CX, entries=_itinerary(_entry(4, 0)), body_bars=_BODY_BARS, grid=grid)
    entries = _itinerary(_entry(4, 0, "inversion"))
    plan = a_plan(voice_count=3, total_bars=_BODY_BARS, entries=entries, cadences=[], harmonic_grid=grid)
    s = _CX.lines[0]
    pair = a_pair(subject_degrees=list(s.degrees), subject_durations=list(s.durations),
                  subject_pitch_levels=list(s.pitch_levels), home_key="Am")
    lying = replace(body, entries=tuple(replace(e, kind="statement", deviations=()) if e.bar == 4 else e
                                        for e in body.entries))
    record = woven_record(body=lying, rested=lying.surface, plan=plan, bar=_BAR)
    inp = fidelity_input(plan=plan, pair=pair, notes=to_notes(lying.surface, _CX.key), record=record)
    assert any(b.bar == 4 and b.status == BreachStatus.UNRECORDED for b in woven_breaches(inp, scope=_SCOPE))
