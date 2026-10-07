"""Tier A tests of the device-fidelity family (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, S9; checks E6-E10, E13).

The shared faithful piece has no device, so each device fixture here re-plans its bar-3 entry (a stretto, a mirror
stretto or an inversion, by ``a_entry_spec``) and re-lays that bar by the fixture's own ``lay`` -- never by the
engine. Bar 3 is C major, bar = one whole note, the subject C D E C in crotchets: the lead in part 0 at onset 2, the
follower in part 1. The default stretto here keeps 3 of the 4 follower notes -- a head stretto recorded
HEAD_STRETTO, UNLAWFUL since his R3 (a planned stretto's follower states the whole subject, plan_fidelity_spec.md S25);
a follower stating all 4 is the admit. DEVICE_SUBSTITUTED, DELAY_RECHOSEN and HEAD_STRETTO are unlawful,
INVERSION_UNCERTIFIED lawful (R22).
"""
from dataclasses import replace
from fractions import Fraction

from checker.woven_device_fidelity import device_breaches
from checker.woven_fidelity_types import BreachStatus, FidelityInput
from common.domain import Note
from common.domain_deviation import Deviation
from common.domain_realisation_entry import EntryRealisation, Recorded
from common.testing.dto_builders import a_entry_spec, a_episode_spec, a_grid, a_pair, a_slot
from counterpoint.inversion_counter import inversion_counter
from tests.woven_surface_fixture import (BAR, a_line, an_entry_row, faithful, fidelity_input, lay, subject, without)

Q: Fraction = Fraction(1, 4)
LEAD_AT: Fraction = 2 * BAR
HEAD: Recorded = Recorded(Deviation.HEAD_STRETTO, "follower kept 3/4")
UNRECORDED, PENDING, UNLAWFUL = BreachStatus.UNRECORDED, BreachStatus.PENDING, BreachStatus.UNLAWFUL


def _lead(*, inverted: bool = False, first_degree: int = 1) -> list[Note]:
    """The bar-3 lead: the subject (inverted about the axis that puts its head on *first_degree*) in part 0."""
    pair = a_pair()
    return lay(degrees=[first_degree], levels=pair.subject_pitch_levels, durations=pair.subject_durations, voice=0,
               onset=LEAD_AT, key="C", octave=5, inverted=inverted)


def _follower(*, delay: Fraction = Q, count: int = 3, inverted: bool = False) -> list[Note]:
    return subject(a_pair(), voice=1, onset=LEAD_AT + delay, key="C", octave=4, inverted=inverted)[:count]


def _cs1() -> list[Note]:
    """The faithful piece's bar-3 companion: CS1 in part 1."""
    return [n for n in faithful().notes if n.voice == 1 and n.onset >= LEAD_AT]


def _counter() -> list[Note]:
    """The certified counter-line ``inversion_counter`` builds for the default pair, laid in part 1 at bar 3."""
    line = inversion_counter(a_pair())
    assert line is not None, "the default pair admits an inversion entry"
    return lay(degrees=list(line.degrees), levels=line.pitch_levels, durations=line.durations, voice=1,
               onset=LEAD_AT, key="C", octave=4)


def _piece(*, treatment: str, bar3: list[Note], row: EntryRealisation, planned: Fraction | None = None,
           combination: int | None = None, episodes: tuple = ()) -> FidelityInput:
    """The faithful piece with its bar-3 entry planned as *treatment* (delay *planned*, ledger *combination*), its
    bar-3 notes *bar3* and its bar-3 record *row* (the record's body is the faithful one: this family never reads
    it)."""
    base = faithful()
    entry = replace(a_entry_spec(bar=3, local_key="C", lead_voice=0, treatment=treatment, delay=planned,
                                 cause="arrival"), combination=combination)
    plan = replace(base.plan, entries=list(base.plan.entries[:2]) + [entry], episodes=list(episodes))
    if max(n.onset for n in bar3) >= 3 * BAR:   # a whole stretto follower overhangs bar 3: the grid runs a bar on
        plan = replace(plan, harmonic_grid=a_grid(slots=plan.harmonic_grid.slots + (
            a_slot(start=3 * BAR, end=4 * BAR, local_key="C"),)))
    notes = sorted([n for n in base.notes if n.onset < LEAD_AT] + bar3, key=lambda n: (n.onset, n.voice))
    record = replace(base.record, entries=base.record.entries[:2] + (row,))
    return fidelity_input(plan=plan, pair=base.pair, notes=notes, record=record)


def _row(*, kind: str, treatment: str, follower: int | None = 1, delay: Fraction | None = Q, kept: int | None = 3,
         axis: int | None = None, deviations: tuple = (HEAD,)) -> EntryRealisation:
    return an_entry_row(bar=3, lead=0, lines=(a_line(0), a_line(1)), kind=kind, treatment=treatment,
                        follower=follower, delay=delay, kept=kept, axis=axis, deviations=deviations)


def _stretto(*, planned: Fraction = Q, delay: Fraction = Q, follower: list[Note] | None = None, kept: int = 3,
             deviations: tuple = (HEAD,), combination: int | None = None) -> FidelityInput:
    return _piece(treatment="stretto", planned=planned, combination=combination,
                  bar3=_lead() + (_follower() if follower is None else follower),
                  row=_row(kind="stretto", treatment="stretto", delay=delay, kept=kept, deviations=deviations))


def _mirror(*, inverted: bool = True) -> FidelityInput:
    return _piece(treatment="mirror_stretto", planned=Q, bar3=_lead() + _follower(inverted=inverted),
                  row=_row(kind="mirror_stretto", treatment="mirror_stretto"))


def _inversion(*, lead: list[Note] | None = None, axis: int = 0, companion: list[Note] | None = None,
               deviations: tuple = ()) -> FidelityInput:
    return _piece(treatment="inversion", bar3=(_lead(inverted=True) if lead is None else lead)
                  + (_counter() if companion is None else companion),
                  row=_row(kind="inversion", treatment="inversion", follower=None, delay=None, kept=None, axis=axis,
                           deviations=deviations))


def _substituted(treatment: str, *, deviations: tuple = (), combination: int | None = None) -> FidelityInput:
    """A planned *treatment* at bar 3 that sounded the faithful statement (the subject over CS1)."""
    return _piece(treatment=treatment, planned=None if treatment == "inversion" else Q, combination=combination,
                  bar3=_lead() + _cs1(), row=_row(kind="statement", treatment=treatment, follower=None, delay=None,
                                                  kept=None, deviations=deviations))


def _found(inp: FidelityInput, fact: str) -> list[tuple[BreachStatus, Deviation | None]]:
    return [(b.status, b.member) for b in device_breaches(inp) if b.fact == fact]


# --- E6 device_deployed -------------------------------------------------------------------------------------------

def check_e6_admits_a_deployed_inversion_and_a_deployed_stretto() -> None:
    assert _found(_inversion(), "E6") == []
    assert _found(_stretto(), "E6") == []
    assert _found(_mirror(), "E6") == []


def check_e6_rejects_a_planned_mirror_stretto_sounding_a_statement_unrecorded() -> None:
    assert _found(_substituted("mirror_stretto"), "E6") == [(UNRECORDED, None)]


def check_e6_rejects_a_recorded_device_substitution_as_unlawful() -> None:
    sub = (Recorded(Deviation.DEVICE_SUBSTITUTED, "planned mirror_stretto, sounded a statement"),)
    assert _found(_substituted("mirror_stretto", deviations=sub), "E6") == [
        (UNLAWFUL, Deviation.DEVICE_SUBSTITUTED)]


def check_e6_rejects_a_planned_inversion_sounding_prime() -> None:
    assert _found(_substituted("inversion"), "E6") == [(UNRECORDED, None)]
    assert _found(_inversion(lead=_lead()), "E6") == [(UNRECORDED, None)]   # the record claims an inversion


def check_e6_rejects_a_stretto_whose_follower_sounds_no_subject() -> None:
    assert _found(_stretto(follower=_cs1()), "E6") == [(UNRECORDED, None)]


# --- E7 stretto_delay ---------------------------------------------------------------------------------------------

def check_e7_admits_record_and_notes_at_the_planned_delay() -> None:
    assert _found(_stretto(), "E7") == []


def check_e7_rejects_a_rechosen_delay_unrecorded_and_unlawful_recorded() -> None:
    assert _found(_stretto(planned=Fraction(3, 8)), "E7") == [(UNRECORDED, None)]
    rechosen = (HEAD, Recorded(Deviation.DELAY_RECHOSEN, "delay 1/4, planned 3/8"))
    assert _found(_stretto(planned=Fraction(3, 8), deviations=rechosen), "E7") == [
        (UNLAWFUL, Deviation.DELAY_RECHOSEN)]


def check_e7_rejects_a_record_whose_follower_enters_later() -> None:
    late = _stretto(follower=_follower(delay=Fraction(1, 2), count=2))
    assert (UNRECORDED, None) in _found(late, "E7")
    assert any("enters 1/2" in b.detail for b in device_breaches(late) if b.fact == "E7")


# --- E8 stretto_follower_whole ------------------------------------------------------------------------------------

def check_e8_admits_a_whole_follower() -> None:
    """All four follower notes: the last one starts past bar 3 (a whole follower overhangs by its delay)."""
    assert _found(_stretto(follower=_follower(count=4), kept=4, deviations=()), "E8") == []


def check_e8_rejects_a_recorded_head_stretto_as_unlawful() -> None:
    assert _found(_stretto(), "E8") == [(UNLAWFUL, Deviation.HEAD_STRETTO)]


def check_e8_rejects_an_unrecorded_head_stretto() -> None:
    assert _found(_stretto(deviations=()), "E8") == [(UNRECORDED, None)]


def check_e8_rejects_a_follower_short_of_its_record() -> None:
    short = without(_lead() + _follower(), 1, LEAD_AT + 3 * Q)
    found = _found(_stretto(follower=[n for n in short if n.voice == 1]), "E8")
    assert found == [(UNRECORDED, None), (UNLAWFUL, Deviation.HEAD_STRETTO)]   # the record says 3, the notes sound 2


def check_e8_rejects_a_whole_follower_record_whose_notes_sound_fewer() -> None:
    found = _found(_stretto(follower=_follower(count=3), kept=4, deviations=()), "E8")
    assert found == [(UNRECORDED, None), (UNRECORDED, None)]   # the record says 4; the notes sound 3, unrecorded


# --- E9 paced_inversion_whole_and_certified -----------------------------------------------------------------------

def check_e9_admits_the_certified_axis_with_its_counter_line() -> None:
    assert _found(_inversion(), "E9") == []


def check_e9_rejects_an_inversion_missing_a_note() -> None:
    lead = without(_lead(inverted=True), 0, LEAD_AT + Q)
    assert _found(_inversion(lead=lead), "E9") == [(UNRECORDED, None)]


def check_e9_rejects_an_uncertified_axis_unrecorded_and_admits_it_recorded() -> None:
    """Unrecorded it is a breach; recorded it is lawful since his R22 (2026-10-05: any axis that fits)."""
    at_three = _lead(inverted=True, first_degree=4)              # the mirror about axis 3, sounded and recorded
    assert _found(_inversion(lead=at_three, axis=3), "E9") == [(UNRECORDED, None)]
    pend = (Recorded(Deviation.INVERSION_UNCERTIFIED, "axis 3, certified 0"),)
    assert _found(_inversion(lead=at_three, axis=3, deviations=pend), "E9") == []


def check_e9_rejects_a_record_naming_an_axis_the_notes_do_not_sound() -> None:
    lying = _inversion(lead=_lead(inverted=True, first_degree=4), axis=0)
    assert _found(lying, "E9") == [(UNRECORDED, None)]
    assert "notes sound axis 3" in next(b.detail for b in device_breaches(lying) if b.fact == "E9")


def check_e9_rejects_an_inversion_over_the_plain_countersubject() -> None:
    assert _found(_inversion(companion=_cs1()), "E9") == [(UNRECORDED, None)]


# --- E10 mirror_direction -----------------------------------------------------------------------------------------

def check_e10_admits_a_mirror_follower_moving_inverted() -> None:
    assert _found(_mirror(), "E10") == []


def check_e10_rejects_a_mirror_follower_moving_with_the_subject() -> None:
    assert _found(_mirror(inverted=False), "E10") == [(UNRECORDED, None)]


# --- E13 ledger_claims_match_sound --------------------------------------------------------------------------------

def check_e13_admits_a_ledger_claim_verified_on_the_notes() -> None:
    assert _found(_stretto(combination=0), "E13") == []


def check_e13_rejects_an_exhibited_mirror_stretto_sounded_as_a_statement() -> None:
    sub = (Recorded(Deviation.DEVICE_SUBSTITUTED, "planned mirror_stretto, sounded a statement"),)
    exhibited = _substituted("mirror_stretto", deviations=sub, combination=1)
    assert _found(exhibited, "E13") == [(UNLAWFUL, Deviation.DEVICE_SUBSTITUTED)]
    assert "L1 Exhibition claims mirror_stretto" in next(
        b.detail for b in device_breaches(exhibited) if b.fact == "E13")
    assert _found(_substituted("mirror_stretto", combination=1), "E13") == [(UNRECORDED, None)]


def check_e13_rejects_an_exhibited_device_the_notes_do_not_sound() -> None:
    assert _found(_stretto(follower=_cs1(), combination=0), "E13") == [(UNRECORDED, None)]


def check_e13_rejects_a_woven_ledger_listing_an_exchange() -> None:
    exchange = replace(a_episode_spec(start_bar=2, bars=1), exchange_at=1, exchange_interval=10)
    inp = _piece(treatment="stretto", planned=Q, bar3=_lead() + _follower(), row=_row(kind="stretto",
                 treatment="stretto"), episodes=(exchange,))
    assert _found(inp, "E13") == [(UNRECORDED, None)]
    generic = replace(exchange, exchange_interval=None)        # the block path's generic swap: no ledger claim
    assert _found(replace(inp, plan=replace(inp.plan, episodes=[generic])), "E13") == []
