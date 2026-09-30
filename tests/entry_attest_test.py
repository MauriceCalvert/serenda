"""Tests for entry attestation (#0500): does a planned entry SOUND the line the plan owes it?

Two halves, and both are falsifiable in both directions -- every REJECT fixture below is one the
gate must refuse, and every ACCEPT fixture pins a shape it must NOT report, because an instrument
that cries wolf gets ignored.

The real defect it must catch: a stretto entry granted `ceil(subject_span / bar_length)` bars owes
`delay + subject_span`, and the renderer emits the follower against the LEADER's end, so the
follower's last `delay` worth of notes is dropped entirely.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from checker.entry_attest import attest_entries, missing_onsets, span_shortfalls
from common.testing.dto_builders import a_entry_spec, a_note, a_pair, a_plan

_Q: Fraction = Fraction(1, 4)
# A 4-note subject filling one bar of 4/4 -- the shape every committed row has, and the shape
# that makes `slack` zero so the follower loses exactly the delay.
_DURS: list[Fraction] = [_Q, _Q, _Q, _Q]


def _pair():
    return a_pair(subject_durations=list(_DURS))


def _stretto_plan(*, delay: Fraction, entry_bars: int = 1, bar: int = 1):
    return a_plan(entries=[a_entry_spec(
        bar=bar, treatment="stretto", lead_voice=1, delay=delay, entry_bars=entry_bars,
        octaves={0: [0] * 4, 1: [0] * 4})])


def _line(*, voice: int, start: Fraction, count: int) -> list:
    """`count` notes of the subject's rhythm laid from *start* -- a complete line when
    count == 4, a clipped one below that."""
    return [a_note(pitch=60 + i, onset=start + i * _Q, duration=_Q, voice=voice)
            for i in range(count)]


# ---- the plan-only half: can the window hold the line? --------------------------------------

def check_rejects_a_delayed_entry_whose_window_cannot_hold_it() -> None:
    """THE defect. A 1-bar window, a 1-bar subject and a half-bar delay: the follower owes 1 1/2
    bars and is granted 1, so its last two notes start at or past the end."""
    breaches = span_shortfalls(plan=_stretto_plan(delay=Fraction(1, 2)), pair=_pair())
    assert len(breaches) == 1, breaches
    assert breaches[0].sounded == 2 and breaches[0].owed == 4, breaches[0]
    assert "cannot hold the line" in breaches[0].detail


def check_the_shortfall_scales_with_the_delay() -> None:
    """A quarter-bar delay loses one note of four, not two -- the loss is `delay - slack`, and
    slack is zero when the subject fills its bars. This is why a 1/4-delay stretto reads as a
    stretto with a clipped tail and a 1/2-delay one reads as antiphony."""
    assert span_shortfalls(plan=_stretto_plan(delay=_Q), pair=_pair())[0].sounded == 3


def check_admits_a_window_widened_to_hold_the_delay() -> None:
    """ACCEPT: the same entry granted two bars holds `delay + span`, so nothing is owed. This is
    the shape the fix must produce, pinned here before the fix exists."""
    assert span_shortfalls(plan=_stretto_plan(delay=Fraction(1, 2), entry_bars=2),
                           pair=_pair()) == []


def check_admits_an_undelayed_entry() -> None:
    """ACCEPT: a statement or inversion shifts nothing, so its 1-bar window holds it -- which is
    why bar 13's inversion sounds whole while bar 33's stretto does not."""
    plan = a_plan(entries=[a_entry_spec(treatment="inversion", octaves={0: [0] * 4, 1: [0] * 4})])
    assert span_shortfalls(plan=plan, pair=_pair()) == []


# ---- the note-reading half: did it sound? ----------------------------------------------------

def check_rejects_a_follower_that_does_not_sound_its_line() -> None:
    """REJECT: the leader sounds whole, the follower enters on time and stops after two notes --
    exactly what the surface shows at the invention's bar 33."""
    plan = _stretto_plan(delay=Fraction(1, 2))
    notes = _line(voice=1, start=Fraction(0), count=4) + _line(
        voice=0, start=Fraction(1, 2), count=2)
    breaches = missing_onsets(plan=plan, pair=_pair(), notes=notes)
    assert len(breaches) == 1, breaches
    assert (breaches[0].role, breaches[0].voice) == ("follower", 0)
    assert breaches[0].sounded == 2 and breaches[0].owed == 4


def check_rejects_a_leader_that_does_not_sound_its_line() -> None:
    """REJECT, symmetrically: the gate reads the LEAD line too, so a clipped statement is caught
    by the same rule and needs no second gate."""
    plan = a_plan(entries=[a_entry_spec(lead_voice=0, octaves={0: [0] * 4, 1: [0] * 4})])
    breaches = missing_onsets(plan=plan, pair=_pair(),
                              notes=_line(voice=0, start=Fraction(0), count=3))
    assert len(breaches) == 1 and breaches[0].role == "leader", breaches


def check_admits_a_complete_stretto() -> None:
    """ACCEPT: both lines sound every owed onset, so nothing is reported. The follower runs PAST
    the leader's bar here, which is precisely what the current renderer forbids."""
    plan = _stretto_plan(delay=Fraction(1, 2), entry_bars=2)
    notes = _line(voice=1, start=Fraction(0), count=4) + _line(
        voice=0, start=Fraction(1, 2), count=4)
    assert missing_onsets(plan=plan, pair=_pair(), notes=notes) == []


def check_reads_the_follower_beyond_the_granted_window() -> None:
    """The recovery must NOT use the entry's granted span as its search window, or it is blind in
    exactly the way `device_attest_recover` is: it bounds its read by `entry.entry_bars` and so
    could never see whether the follower's tail sounded."""
    plan = _stretto_plan(delay=Fraction(1, 2))          # granted ONE bar
    notes = _line(voice=1, start=Fraction(0), count=4) + _line(
        voice=0, start=Fraction(1, 2), count=4)          # follower runs to 1 1/2
    assert missing_onsets(plan=plan, pair=_pair(), notes=notes) == [], (
        "a complete follower must attest even where the plan granted it too little room")


def check_fragmentation_is_out_of_scope() -> None:
    """ACCEPT: fragmentation lays repeated HEAD cells by design, not the whole subject, so the
    whole-subject rule does not apply and must not report it."""
    plan = a_plan(entries=[a_entry_spec(treatment="fragmentation",
                                        octaves={0: [0] * 4, 1: [0] * 4})])
    assert missing_onsets(plan=plan, pair=_pair(), notes=[]) == []
    assert span_shortfalls(plan=plan, pair=_pair()) == []


def check_a_subjectless_form_owes_nothing() -> None:
    """ACCEPT: a Form that states no subject has no pair, and attesting it would be vacuous."""
    assert attest_entries(plan=_stretto_plan(delay=_Q), pair=None, notes=[]) == []


def check_the_report_names_the_bar_the_role_and_the_count() -> None:
    """The line a reader acts on: which entry, which voice's role, and how much of it sounded."""
    lines = attest_entries(plan=_stretto_plan(delay=Fraction(1, 2), bar=33), pair=_pair(),
                           notes=_line(voice=1, start=Fraction(32), count=4))
    assert lines and all(line.startswith("L2a Entry attest: bar 33 stretto") for line in lines)
    assert any("2/4 notes" in line for line in lines)


def check_a_woven_surface_is_not_attested() -> None:
    """ACCEPT: the N-voice weave lays one continuous body and MERGES owed attacks, so this rule's
    premise -- that an entry sounds `subject_durations` verbatim -- is not its contract. Reporting
    it would be an instrument that cries wolf (#0501 carries the observation instead)."""
    plan = _stretto_plan(delay=Fraction(1, 2))
    assert attest_entries(plan=plan, pair=_pair(), notes=[], woven=True) == []
    assert attest_entries(plan=plan, pair=_pair(), notes=[], woven=False) != []


# ---- the follower is the plan's seated companion (nvoice_parts.md S10.6 item 122) --------------

def check_the_follower_is_the_part_the_plan_seated_beside_the_lead() -> None:
    """ACCEPT: the follower line is read in the one part the entry plan seats besides its lead (the
    `octaves` key that is not the lead), whichever index it has: a lead-0 stretto owes its follower in
    part 1, a lead-1 stretto in part 0."""
    notes = _line(voice=0, start=Fraction(0), count=4) + _line(voice=1, start=Fraction(1, 2), count=2)
    plan = a_plan(entries=[a_entry_spec(
        treatment="stretto", lead_voice=0, delay=Fraction(1, 2), entry_bars=2,
        octaves={0: [0] * 4, 1: [0] * 4})])
    breaches = missing_onsets(plan=plan, pair=_pair(), notes=notes)
    assert [(b.role, b.voice) for b in breaches] == [("follower", 1)], breaches


def check_an_entry_seating_two_parts_beside_its_lead_is_refused() -> None:
    """REJECT: the entry plan seats at most one companion beside a lead; an entry naming two has no one
    follower to attest, and is refused by name rather than read as its lower-numbered part."""
    plan = a_plan(entries=[a_entry_spec(
        treatment="stretto", lead_voice=1, delay=Fraction(1, 2), entry_bars=2,
        octaves={1: [0] * 4, 0: [0] * 4, 2: [0] * 4})])
    # The seating rule is common.imitative_parts.entry_parts (WS2, item 164), so its message is `entry_parts`'.
    with pytest.raises(AssertionError, match=r"entry at bar 1 seats \[0, 2\] beside lead 1"):
        missing_onsets(plan=plan, pair=_pair(), notes=[])
