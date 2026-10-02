"""The `rotation` lead law and the every-part guarantee (T1b.2, nvoice_parts.md S4.2; T1 design S13, S15).

Falsifiers: the longest-waiting part leads (a part that never led first); a tie goes to the per-piece permutation and
is stable for a seed; an ineligible part is skipped; the lead stays while a turn is shorter than its drawn tenure and
runs on when nobody else can take an event; an exposition entry closer than two bars is an answer, a two-bar one a
turn; the guarantee names a starved part and passes a fed one; a lead that cannot continue at an event hands over
before its tenure (rung 2, KB3.2) and the law refuses where nobody can take it or the turn would be under two bars.
KB3.2b: a co-run panel counts for no part (the panel's own turn keeps the lead; a straddling turn counts its longest
single-owner run); a STARVED part takes an event before the tenure, by the longest-waiting rule, never from an unfed
owner, never under two bars, and never for a part no event can seat; a part the next event would force off is not
chosen.
"""
import random

import pytest

from planner.lead_guarantee import assert_every_part_turn, starved_parts
from planner.rotation_law import exposition_turns, rotation_order

_ALL = lambda part, event: True   # noqa: E731 -- every part seatable at every event


def check_the_exposition_answers_inside_a_one_bar_frame_and_turns_on_a_two_bar_one() -> None:
    """1-bar entries at bars 1, 2, 3 are one turn with answers; 2-bar entries at 1, 3, 5 are three turns."""
    assert exposition_turns(entries=[(1, 0), (2, 1), (3, 2)]) == [(1, 0)]
    assert exposition_turns(entries=[(1, 0), (3, 1), (5, 2)]) == [(1, 0), (3, 1), (5, 2)]


def check_the_longest_waiting_part_leads_and_a_never_led_part_waits_longest() -> None:
    """Exposition 1, 3, 5 (parts 0, 1, 2) then events far apart: each event goes to the part idle longest."""
    order, turns = rotation_order(exposition=[(1, 0), (3, 1), (5, 2)], events=[12, 20, 28], eligible=[0, 1, 2],
                                  seatable=_ALL, tenure=(2, 2), rng=random.Random(7), fixed={}, co_run=None)
    assert order == (0, 1, 2), order
    order, _turns = rotation_order(exposition=[(1, 0), (2, 1)], events=[10, 20], eligible=[0, 1, 2],
                                   seatable=_ALL, tenure=(2, 2), rng=random.Random(7), fixed={}, co_run=None)
    assert order[0] == 1 or order[0] == 2, order
    assert 2 in order, f"part 2 never led in the exposition, so it waited longest and must lead: {order}"


def check_a_tie_takes_the_per_piece_permutation_and_is_stable_for_a_seed() -> None:
    """Two never-led parts tie; the seed decides, and the same seed decides the same way."""
    picks = {rotation_order(exposition=[(1, 0)], events=[10], eligible=[0, 1, 2], seatable=_ALL,
                            tenure=(2, 2), rng=random.Random(s), fixed={}, co_run=None)[0][0] for s in range(40)}
    assert picks == {1, 2}, picks
    one = rotation_order(exposition=[(1, 0)], events=[10], eligible=[0, 1, 2], seatable=_ALL, tenure=(2, 2), rng=random.Random(3), fixed={}, co_run=None)
    assert one == rotation_order(exposition=[(1, 0)], events=[10], eligible=[0, 1, 2], seatable=_ALL,
                                 tenure=(2, 2), rng=random.Random(3), fixed={}, co_run=None)


def check_an_ineligible_part_is_skipped_and_the_turn_runs_on_when_nobody_can_take_it() -> None:
    """Part 2 cannot seat the first event; at the second nobody but the owner can, so the lead stays."""
    seatable = lambda part, event: not (part == 2 and event == 0) and not (event == 1 and part != 1)  # noqa: E731
    order, _turns = rotation_order(exposition=[(1, 0)], events=[10, 20], eligible=[0, 1, 2], seatable=seatable,
                                   tenure=(2, 2), rng=random.Random(1), fixed={}, co_run=None)
    assert order == (1, 1), order


def check_the_lead_stays_while_the_turn_is_shorter_than_its_tenure() -> None:
    """A 6-bar tenure: events 2 and 4 bars into the turn keep the lead; the one 8 bars in changes it."""
    order, turns = rotation_order(exposition=[(1, 0)], events=[3, 5, 9], eligible=[0, 1], seatable=_ALL,
                                  tenure=(6, 6), rng=random.Random(2), fixed={}, co_run=None)
    assert order == (0, 0, 1) and turns == [(1, 0), (9, 1)], (order, turns)


def check_the_guarantee_names_a_starved_part_and_passes_a_fed_one() -> None:
    """Turns (1, 0), (5, 1), (9, 0) to bar 13: part 2 starved (REJECT); with (11, 2) it holds a 2-bar turn."""
    assert starved_parts(turns=[(1, 0), (5, 1), (9, 0)], eligible=[0, 1, 2], body_end=13) == (2,)
    with pytest.raises(AssertionError, match=r"parts \[2\]"):
        assert_every_part_turn(turns=[(1, 0), (5, 1), (9, 0)], eligible=[0, 1, 2], body_end=13)
    assert_every_part_turn(turns=[(1, 0), (5, 1), (9, 0), (11, 2)], eligible=[0, 1, 2], body_end=13)
    assert starved_parts(turns=[(1, 0), (5, 1), (12, 2)], eligible=[0, 1, 2], body_end=13) == (2,), (
        "a one-bar last turn is not a turn of its own")

def check_a_starved_part_takes_an_event_before_the_tenure() -> None:
    """Rung 2 for a STARVED part: tenure 6, events 6/11/16 -- waiting out the tenure at 16 would leave a part never
    led, so the never-led part takes bar 16 after a 5-bar turn; every part then holds a 2-bar turn."""
    order, turns = rotation_order(exposition=[(1, 0)], events=[6, 11, 16], eligible=[0, 1, 2], seatable=_ALL,
                                  tenure=(6, 6), rng=random.Random(5), fixed={}, co_run=None)
    assert order[0] == 0 and set(order[1:]) == {1, 2}, (order, turns)
    assert_every_part_turn(turns=turns, eligible=[0, 1, 2], body_end=20)


def check_a_co_run_panel_counts_for_no_part() -> None:
    """KB3.2 MINOR 3: the part whose turn opens at a 5-bar co-run panel (bars 11-15) has held no single-owner bar by bar
    16, so it KEEPS the lead there (its tenure counts single-owner bars, as the guarantee does) -- without the panel the
    same draw hands bar 16 on."""
    events = [6, 11, 16, 18]
    with_panel, turns = rotation_order(exposition=[(1, 0)], events=events, eligible=[0, 1, 2], seatable=_ALL,
                                       tenure=(2, 2), rng=random.Random(4), fixed={}, co_run=(11, 5))
    without, _turns = rotation_order(exposition=[(1, 0)], events=events, eligible=[0, 1, 2], seatable=_ALL,
                                     tenure=(2, 2), rng=random.Random(4), fixed={}, co_run=None)
    assert with_panel[2] == with_panel[1] and without[2] != without[1], (with_panel, without, turns)


def check_a_part_the_next_event_would_force_off_is_not_chosen() -> None:
    """Events at bars 15 and 16, part 2 unable to lead the second (a foundation before a pedal): handing it bar 15 would
    force a one-bar turn, so the law hands bar 15 to another part -- where the old law could pick part 2 and refuse."""
    seatable = lambda part, event: not (part == 2 and event == 1)  # noqa: E731
    order, turns = rotation_order(exposition=[(1, 0)], events=[15, 16], eligible=[0, 1, 2], seatable=seatable,
                                  tenure=(2, 2), rng=random.Random(0), fixed={}, co_run=None)
    assert order[0] == 1 and 2 not in order, (order, turns)


def check_rung_two_picks_the_longest_waiting_owed_part() -> None:
    """MUST REJECT a tie-order pick (Chaz counterexample A): part 1's one-bar turn (two adjacent fixed events) left it
    owed beside never-led part 2; the law hands bar 14 to part 2, the part waiting longest -- the old law's outcome."""
    for seed in (1, 2, 3, 5):
        order, _turns = rotation_order(exposition=[(1, 0)], events=[10, 11, 14, 20], eligible=[0, 1, 2],
                                       seatable=_ALL, tenure=(2, 2), rng=random.Random(seed), fixed={0: 1, 1: 0},
                                       co_run=None)
        assert order == (1, 0, 2, 1), (seed, order)


def check_a_part_no_event_can_seat_is_never_owed() -> None:
    """MUST REJECT counting an unreachable part (Chaz counterexample B, the organ's first run: the foundation seatable
    nowhere): rung 2 does not fire for it, so the law keeps the old single hand-over."""
    order, _turns = rotation_order(exposition=[(1, 0), (2, 1), (3, 2)], events=[5, 6, 20], eligible=[0, 1, 2],
                                   seatable=lambda part, event: part != 2, tenure=(6, 6), rng=random.Random(3),
                                   fixed={}, co_run=None)
    assert order == (0, 0, 1), order


def check_a_turn_opened_at_the_panel_is_never_handed_away_by_rung_two() -> None:
    """MUST REJECT starving the panel's own part: part 1's turn opens at the panel (bars 11-15), so at bar 16 it has no
    single-owner bar -- rung 2 may not hand its turn to the other owed part, and the tenure (single-owner) keeps it."""
    order, _turns = rotation_order(exposition=[(1, 0)], events=[11, 16], eligible=[0, 1, 2], seatable=_ALL,
                                   tenure=(2, 2), rng=random.Random(1), fixed={}, co_run=(11, 5))
    assert order[1] == order[0], order


def check_a_turn_straddling_the_panel_counts_its_longest_run() -> None:
    """The guarantee breaks a run at a co-run bar: a turn of one bar, the 3-bar panel, then one bar has single-owner runs
    of 1 and 1 -- not 2 -- so its tenure is NOT met at bar 15 and the owner keeps the lead."""
    order, turns = rotation_order(exposition=[(1, 0)], events=[9, 15], eligible=[0, 1], seatable=_ALL,
                                  tenure=(2, 2), rng=random.Random(0), fixed={}, co_run=(10, 4))
    assert order == (1, 1), (order, turns)


def check_rung_two_never_plans_a_turn_under_two_bars() -> None:
    """MUST REJECT: events 10 and 11 -- the second would cut the first never-led part's turn to one bar, so the law keeps
    it and the guarantee names the part still starved (S4.2: rung 2 never below 2 bars; rung 3 refuses)."""
    order, turns = rotation_order(exposition=[(1, 0)], events=[10, 11], eligible=[0, 1, 2], seatable=_ALL,
                                  tenure=(6, 6), rng=random.Random(5), fixed={}, co_run=None)
    assert order[0] == order[1] != 0, order
    with pytest.raises(AssertionError, match="hold no single-owner turn"):
        assert_every_part_turn(turns=turns, eligible=[0, 1, 2], body_end=20)


def check_a_fixed_event_takes_its_lead_and_the_law_rotates_around_it() -> None:
    """T1d.2a: event 1 fixed to part 2 (the woven stretto's foundation) -- it leads there even though the turn opened
    at event 0 is still short of its tenure; event 2 then rotates on. A fixed event already owned opens no turn."""
    order, turns = rotation_order(exposition=[(1, 0)], events=[10, 12, 20], eligible=[0, 1, 2], seatable=_ALL,
                                  tenure=(6, 6), rng=random.Random(4), fixed={1: 0}, co_run=None)
    assert order == (2, 0, 1) and turns == [(1, 0), (10, 2), (12, 0), (20, 1)], (order, turns)
    owned, owned_turns = rotation_order(exposition=[(1, 2)], events=[4], eligible=[0, 1, 2], seatable=_ALL,
                                        tenure=(2, 2), rng=random.Random(4), fixed={0: 2}, co_run=None)
    assert owned == (2,) and owned_turns == [(1, 2)], (owned, owned_turns)


def check_a_fixed_lead_outside_the_parts_or_events_is_refused() -> None:
    """REJECT: a fixed lead must name an event and an eligible part."""
    with pytest.raises(AssertionError, match='a fixed lead'):
        rotation_order(exposition=[(1, 0)], events=[10], eligible=[0, 1], seatable=_ALL, tenure=(2, 2),
                       rng=random.Random(1), fixed={0: 2}, co_run=None)
    with pytest.raises(AssertionError, match='a fixed lead'):
        rotation_order(exposition=[(1, 0)], events=[10], eligible=[0, 1], seatable=_ALL, tenure=(2, 2),
                       rng=random.Random(1), fixed={3: 1}, co_run=None)


def check_a_lead_that_cannot_continue_hands_over_before_its_tenure() -> None:
    """Rung 2 (KB3.2): part 0 cannot lead the event at bar 3 (a spun pedal the foundation may not lead); its
    6-bar tenure is cut short there and the longest-waiting seatable part takes it."""
    seatable = lambda part, event: not (part == 0 and event == 0)  # noqa: E731
    order, turns = rotation_order(exposition=[(1, 0)], events=[3, 20], eligible=[0, 1, 2], seatable=seatable,
                                  tenure=(6, 6), rng=random.Random(4), fixed={}, co_run=None)
    assert turns[1][0] == 3 and order[0] in (1, 2), (order, turns)


def check_a_lead_that_cannot_continue_and_nobody_to_take_it_is_refused() -> None:
    nobody = lambda part, event: event != 0  # noqa: E731
    with pytest.raises(AssertionError, match="none seatable"):
        rotation_order(exposition=[(1, 0)], events=[5], eligible=[0, 1, 2], seatable=nobody, tenure=(2, 6),
                       rng=random.Random(1), fixed={}, co_run=None)


def check_a_forced_handover_under_two_bars_is_refused() -> None:
    """The owner's turn began at bar 1; it cannot lead the event at bar 2, and a one-bar turn is never planned."""
    seatable = lambda part, event: not (part == 0 and event == 0)  # noqa: E731
    with pytest.raises(AssertionError, match="under 2 bars"):
        rotation_order(exposition=[(1, 0)], events=[2], eligible=[0, 1, 2], seatable=seatable, tenure=(2, 6),
                       rng=random.Random(1), fixed={}, co_run=None)
