"""The far-point pile laid out in TIME: its WAVES (operator rulings 2026-09-28, `planner.pile_waves`).

A pile cell whose subject fills its claim hands the next cell its whole delay, so a contiguous pile
drifts by the running sum of its strettos' delays. Duetto D/37 --subject prize_C_42_09 piled six
(7/16, 1/4, 1/2, 3/8, 7/16, 1/2): contiguous, its last stretto sounded two bars late, ran half a
bar into the next arrival, and left the episode after the pile -1/2 of room. The operator ruled:
break into bursts; cap the pile at Bach's size and let the surplus travel; and let a slid entry
wait for the beat, its predecessor's leader carrying the difference. These pin the fold that cuts
the waves, the one bound and the one hand-off both it and the entry planner read, and the layout
that seats them -- each with the input it must refuse.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction

import pytest

from common.constants import MIN_EPISODE_BARS
from common.domain import Combination, ExhibitionLedger
from common.testing.dto_builders import a_brief, a_pair
from planner.development_cells import TradeCell, lead_cell, pile_size_for, trade_cells
from planner.development_draw import pile_opener, spaced_pile_opener
from planner.development_links import LinkDraw
from planner.development_tiler import SegmentLayout
from counterpoint.stretto_tail import lead_line_with_continuation
from planner.pile_waves import (
    entry_handoff,
    handed_overhang,
    pile_waves,
    sized_waves,
    within_claim,
)
from theory.metre import beat_ceiling
from tests.genre_fixture import form_field

_Q = Fraction(1, 4)
# prize_C_42_09's far-point combinations, in the order the ledger builds them: three mirror strettos
# best first, then every self stretto but the best (kept for the peroration). Capped at Bach's size
# the pile keeps the first three; the rest travel (`exhibition_ledger`).
_D37: tuple[Fraction, ...] = (
    Fraction(7, 16), Fraction(1, 4), Fraction(1, 2), Fraction(3, 8), Fraction(7, 16),
    Fraction(1, 2))


def _ledger(*offsets: Fraction) -> ExhibitionLedger:
    """A ledger owing *offsets* at the far-point pile, in build order."""
    return ExhibitionLedger(combinations=tuple(
        Combination(kind="stretto", offset=offset, interval=None, station="far_point_pile",
                    ordinal=i) for i, offset in enumerate(offsets)))


def _waves(*offsets: Fraction) -> tuple[int, ...]:
    """The waves of a pile over the default pair: four crotchets, a 4/4 bar filled exactly."""
    return pile_waves(ledger=_ledger(*offsets), pair=a_pair(), entry_bars=1)


def _draw(values: list[int]) -> LinkDraw:
    """A one-member link draw whose every link is drawn from *values* (whole bars)."""
    return LinkDraw(members=("fixture",), weights=(1.0,), populations=(tuple(values),))


# ---------------------------------------------------------------------------
# The bound and the fold
# ---------------------------------------------------------------------------


def check_the_claim_bound_is_strict() -> None:
    """MUST REJECT an overhang of exactly one claim: the span after it would open ON its second
    claim, not inside its first. D/37's contiguous running overhang at its fourth stretto, 19/16,
    is past it; the 15/16 its last wave hands on is inside."""
    assert within_claim(overhang=Fraction(15, 16), entry_bars=1, bar_length=Fraction(1))
    assert not within_claim(overhang=Fraction(1), entry_bars=1, bar_length=Fraction(1))
    assert not within_claim(overhang=Fraction(19, 16), entry_bars=1, bar_length=Fraction(1))
    assert within_claim(overhang=Fraction(19, 16), entry_bars=2, bar_length=Fraction(1))


def check_the_capped_d37_pile_breaks_into_two_waves() -> None:
    """The capped pile [arrival, 7/16, 1/4, 1/2]: the 7/16 hands on 1/2 (the beat after 7/16), the
    1/4 opens on beat 3 and hands on 3/4, and the 1/2 would owe 5/4, so it opens the second wave.
    MUST REJECT the contiguous four."""
    assert _waves(*_D37[:3]) == (3, 1)
    assert _waves(*_D37[:3]) != (4,)


def check_waiting_for_the_beat_closes_a_wave_the_exact_slide_would_not() -> None:
    """Uncapped, the six under exact slides fell [3, 2, 2]. Waiting for the beat, [1/2, 3/8] would
    hand on 7/8, whose beat is the barline -- a whole claim, into an entry or into a link alike --
    so the 3/8 opens a wave, and so does each stretto after it."""
    assert _waves(*_D37) == (3, 1, 1, 1, 1)


def check_a_hand_off_whose_beat_is_the_barline_closes_the_wave() -> None:
    """[arrival, 1/2, 3/8] would hand the span after it 7/8, rounded to the barline: the span would
    open a whole claim late, so the 3/8 opens a new wave instead. MUST REJECT the one wave."""
    assert _waves(Fraction(1, 2), Fraction(3, 8)) == (2, 1)
    assert _waves(Fraction(1, 2), Fraction(1, 4)) == (3,)


def check_a_pile_that_never_reaches_a_claim_is_one_wave() -> None:
    """Running overhangs 1/4, 1/2, 3/4: the pile runs back to back exactly as before the ruling."""
    assert _waves(_Q, _Q, _Q) == (4,)


def check_woven_strettos_cannot_share_a_wave_if_the_follower_overhangs() -> None:
    ledger = _ledger(_Q, _Q, _Q)
    assert pile_waves(ledger=ledger, pair=a_pair(), entry_bars=1, woven=True) == (2, 1, 1)
    assert pile_waves(ledger=ledger, pair=a_pair(), entry_bars=1) == (4,)


def check_a_running_overhang_of_exactly_a_claim_opens_a_new_wave() -> None:
    """1/2 then 1/2 would hand on a whole bar, so the second stretto opens the next wave, unslid."""
    assert _waves(Fraction(1, 2), Fraction(1, 2)) == (2, 1)


def check_a_ledger_owing_no_pile_is_the_arrival_alone() -> None:
    assert pile_waves(ledger=ExhibitionLedger(), pair=a_pair(), entry_bars=1) == (1,)


def check_a_subject_shorter_than_its_claim_keeps_its_slack() -> None:
    """A three-crotchet subject in 4/4 claims one bar and fills 3/4 of it, so each cell gives a
    crotchet back: the running overhangs 1/4, 1/2, 3/4 never reach the claim. The fold reads the
    builder's own formula (`entry_overhang`), not a sum of delays."""
    pair = a_pair(subject_degrees=[1, 2, 3], subject_pitch_levels=[0, 1, 2],
                  subject_durations=[_Q, _Q, _Q], answer_degrees=[5, 6, 7],
                  answer_durations=[_Q, _Q, _Q], cs1_degrees=[1, 7, 1],
                  cs1_pitch_levels=[0, -1, 0], cs1_durations=[_Q, _Q, _Q])
    half: Fraction = Fraction(1, 2)
    assert pile_waves(ledger=_ledger(half, half, half), pair=pair, entry_bars=1) == (4,)


def check_a_delay_that_overhangs_a_claim_alone_is_refused() -> None:
    """MUST REJECT: a whole-bar delay under a one-bar subject hands on a claim even at the head of
    a wave, so no cut can save it -- the certification is what is wrong."""
    with pytest.raises(AssertionError, match="cannot open a wave"):
        _waves(Fraction(1))


def check_the_surplus_joins_the_last_wave() -> None:
    """The corpus surplus owes no combination, so it adds plain statements to the LAST wave; no
    pile is no wave. MUST REJECT a pile smaller than its waves owe."""
    assert sized_waves(waves=(3, 2, 2), pile_size=9) == (3, 2, 4)
    assert sized_waves(waves=(3, 1), pile_size=4) == (3, 1)
    assert sized_waves(waves=(4,), pile_size=4) == (4,)
    assert sized_waves(waves=(1,), pile_size=0) == ()
    with pytest.raises(AssertionError, match="under the 7 entries"):
        sized_waves(waves=(3, 2, 2), pile_size=6)


# ---------------------------------------------------------------------------
# The layout that seats them
# ---------------------------------------------------------------------------


def check_the_opener_pays_an_episode_per_wave() -> None:
    """One wave is the opener as it always was; each further wave adds its episode. MUST REJECT an
    empty or a zero-entry wave."""
    assert pile_opener(waves=(1,), entry_bars=1) == 1 + MIN_EPISODE_BARS
    assert pile_opener(waves=(7,), entry_bars=1) == 7 + MIN_EPISODE_BARS
    assert pile_opener(waves=(3, 2, 2), entry_bars=1) == 7 + 3 * MIN_EPISODE_BARS
    for bad in ((), (3, 0)):
        with pytest.raises(AssertionError, match="every wave holds at least one entry"):
            pile_opener(waves=bad, entry_bars=1)


def check_the_opener_reserves_room_for_a_w1_gap_break() -> None:
    """Three floor gaps would exceed the inventions bound if the last wave stands alone."""
    waves: tuple[int, ...] = (2, 1, 1)
    assert spaced_pile_opener(waves=waves, entry_bars=1, slice_name="inventions") == (
        pile_opener(waves=waves, entry_bars=1) + 1)
    waves = (2, 1, 2)
    assert spaced_pile_opener(waves=waves, entry_bars=1, slice_name="inventions") == (
        pile_opener(waves=waves, entry_bars=1))


def check_a_waved_pile_closes_each_wave_on_a_floor_episode() -> None:
    """A three-wave pile at bar 17: 17, 18, 19 | link | 22, 23 | link | 26, 27 | link. In an
    area's last ground and in a lead ground alike."""
    built = trade_cells(start_bar=17, bars=13, entry_bars=1, links=_draw([2]),
                        rng=random.Random(0), pile=(3, 2, 2), floor=MIN_EPISODE_BARS)
    floor: int = MIN_EPISODE_BARS
    assert built == (TradeCell(17, 0), TradeCell(18, 0), TradeCell(19, floor), TradeCell(22, 0),
                     TradeCell(23, floor), TradeCell(26, 0), TradeCell(27, floor)), built
    lead = lead_cell(start_bar=17, room_max=4, waves=(3, 2, 2), entry_bars=1, links=_draw([9]),
                     rng=random.Random(0), floor=floor)
    assert [cell.entry_bar for cell in lead] == [17, 18, 19, 22, 23, 26, 27]
    assert [cell.link_bars for cell in lead] == [0, 0, floor, 0, floor, 0, 4]


def check_a_block_that_holds_the_pile_contiguous_but_not_in_waves_is_refused() -> None:
    """MUST REJECT: nine bars seat seven abutting entries and an episode, but not three waves'
    episodes -- never a pile folded back into one wave."""
    with pytest.raises(AssertionError, match="after each wave"):
        trade_cells(start_bar=17, bars=9, entry_bars=1, links=_draw([2]), rng=random.Random(0),
                    pile=(3, 2, 2), floor=MIN_EPISODE_BARS)


def _pile_size(*, bars: int, waves: tuple[int, ...]) -> int:
    brief = dataclasses.replace(
        a_brief(), seed=1004, device_grammar=form_field(form="imitative", field="device_grammar"))
    return pile_size_for(
        brief=brief, layouts=(SegmentLayout(range(17, 17 + bars), (("D.trade", 0),)),),
        far_point=17, ledger=_ledger(*_D37[:3]), waves=waves, entry_bars=1,
        minimum=1 + MIN_EPISODE_BARS)


def check_the_capacity_leaves_an_episode_per_wave() -> None:
    """Eight bars seat D/37's capped four in two waves exactly. MUST REJECT seven -- the tiler
    seats the waves, so a short area here is its defect -- and waves that do not sum to the
    ledger's floor."""
    assert _pile_size(bars=8, waves=(3, 1)) == 4
    with pytest.raises(AssertionError, match="tiler defect"):
        _pile_size(bars=7, waves=(3, 1))
    with pytest.raises(AssertionError, match="of the same ledger"):
        _pile_size(bars=8, waves=(3,))


# ---------------------------------------------------------------------------
# Waiting for the beat (ruling 2026-09-28)
# ---------------------------------------------------------------------------


def check_the_beat_ceiling_is_the_next_notated_beat() -> None:
    """A crotchet in 4/4, a dotted crotchet in 6/8; a beat is its own ceiling."""
    assert beat_ceiling(offset=Fraction(7, 16), metre=(4, 4)) == Fraction(1, 2)
    assert beat_ceiling(offset=Fraction(1, 2), metre=(4, 4)) == Fraction(1, 2)
    assert beat_ceiling(offset=Fraction(0), metre=(4, 4)) == Fraction(0)
    assert beat_ceiling(offset=Fraction(1, 4), metre=(6, 8)) == Fraction(3, 8)


def check_only_a_delayed_entry_rounds_what_it_hands_on() -> None:
    """A stretto's leader has a countersubject tail to hold; a statement has none, so it hands its
    exact overhang on."""
    assert handed_overhang(exact=Fraction(7, 16), delay=Fraction(7, 16), metre=(4, 4)) == _Q * 2
    assert handed_overhang(exact=Fraction(7, 16), delay=None, metre=(4, 4)) == Fraction(7, 16)


def check_the_hand_off_rounds_to_the_beat_whatever_follows() -> None:
    """7/16 is handed on as 1/2, the leader carrying the sixteenth, so the span after it -- entry or
    episode -- opens on beat 3; an undelayed entry slid a beat hands that beat on, with nothing to
    carry; with no overhang granted there is none. MUST REJECT an off-beat hand-off from a stretto."""
    pair = a_pair()
    assert entry_handoff(pair=pair, delay=Fraction(7, 16), entry_bars=1, start_offset=Fraction(0),
                         may_overhang=True) == (Fraction(1, 2), Fraction(1, 16))
    assert entry_handoff(pair=pair, delay=None, entry_bars=1, start_offset=_Q,
                         may_overhang=True) == (_Q, Fraction(0))
    assert entry_handoff(pair=pair, delay=Fraction(7, 16), entry_bars=1, start_offset=Fraction(0),
                         may_overhang=False) == (Fraction(0), Fraction(0))
    assert entry_handoff(pair=pair, delay=Fraction(7, 16), entry_bars=1, start_offset=Fraction(0),
                         may_overhang=True)[0] != Fraction(7, 16)


def check_the_leader_holds_its_last_note_over_the_carry() -> None:
    """The carry adds no note: cs1's last note is held longer. MUST REJECT a carry of a whole beat
    or more -- the leader holds only up to the next beat."""
    plain = lead_line_with_continuation(pair=a_pair(), delay=Fraction(7, 16))
    held = lead_line_with_continuation(pair=a_pair(), delay=Fraction(7, 16), carry=Fraction(1, 16))
    assert held[0] == plain[0]
    assert held[1][:-1] == plain[1][:-1]
    assert held[1][-1] == plain[1][-1] + Fraction(1, 16)
    with pytest.raises(AssertionError, match="only up to the next beat"):
        lead_line_with_continuation(pair=a_pair(), delay=Fraction(7, 16), carry=_Q)
