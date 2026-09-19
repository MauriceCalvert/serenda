"""Two entries alike in (key, treatment, lead) must not render the same bars twice (S2b).

Blind Bob on invention C/1000, 2026-09-19: bars 17-18 recur from bars 3-4 and bars 28-29 from
bars 9-10 -- "of nine subject entries only five are distinct musical events". The seat search
returns the FIRST perfectly-rendering candidate, and that candidate does not depend on the bar,
so two entries in the same key with the same lead land on the same octaves. The grid searches
delay x lead-drop x CS-anchor and has seats to spare; the ledger spends one once.
"""
from planner.entry_planner_build import _build_entry
from planner.entry_seat_ledger import seat_key, seats_taken
from planner import arc_planner
from tests.formal_planner_fixtures import make_pair, make_scoring

_TOTAL_BARS: int = 34


def _entry(*, bar: int, seats):
    scoring = make_scoring()
    return _build_entry(
        bar=bar, local_key="C", lead_voice=0, treatment="statement", entry_bars=2,
        pair=make_pair(),
        arc=arc_planner.plan_arc(
            total_bars=_TOTAL_BARS, curve_name="arch", scoring=scoring),
        scoring=scoring, total_bars=_TOTAL_BARS, voice_count=2, seats=seats,
    )


def check_the_seat_identity_is_what_makes_two_bars_identical() -> None:
    """Same key, lead, treatment, delay and octaves -> the same rendered pitches."""
    first = _entry(bar=9, seats=frozenset())
    again = _entry(bar=9, seats=frozenset())
    assert seat_key(spec=first) == seat_key(spec=again), "the seat search is not deterministic"


def check_the_same_situation_at_another_bar_repeats_the_seat_without_the_ledger() -> None:
    """The DEFECT, pinned: with no memory the grid hands the same seat to a later entry.
    This is the must-reject fixture -- if it ever stops holding, the ledger is no longer
    what keeps the two bars apart and this test is measuring nothing."""
    first = _entry(bar=9, seats=frozenset())
    later = _entry(bar=28, seats=frozenset())
    assert seat_key(spec=first) == seat_key(spec=later)


def check_a_taken_seat_is_not_taken_again() -> None:
    """The fix. The later entry keeps its bar, key, treatment and lead -- only the free
    octave anchor moves, which is the grid's own freedom."""
    first = _entry(bar=9, seats=frozenset())
    later = _entry(bar=28, seats=seats_taken(entries=[first]))
    assert seat_key(spec=later) != seat_key(spec=first), "the ledger did not move the seat"
    assert (later.local_key, later.lead_voice, later.treatment) == (
        first.local_key, first.lead_voice, first.treatment), (
        "the ledger changed the entry's IDENTITY, not just its seat")


def check_the_ledger_carries_every_entry_the_piece_has_sounded() -> None:
    """The exposition included: bars 17-18 repeating bars 3-4 is the same paste."""
    first = _entry(bar=9, seats=frozenset())
    later = _entry(bar=28, seats=seats_taken(entries=[first]))
    taken = seats_taken(entries=[first, later])
    assert len(taken) == 2
    assert seat_key(spec=first) in taken and seat_key(spec=later) in taken
