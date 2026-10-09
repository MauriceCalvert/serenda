"""The carrier timeline -- who leads in a genre whose lead is a FIGURE, not a subject entry
(render_mix.md section 4.1, finding #0483).

The falsifier that matters is the one the operator heard: a carrier swap must hand the balance
over. A timeline that stays on voice 0 through a bass-led span is the defect, so every fixture
here is stated in terms of who leads WHERE, never in terms of stored output (E008). A span names
its lead PART (K3; a part index IS its voice), or none on a Form that plans no owner schedule,
whose figure rides the formation's first part (handed in by the caller).
"""
from fractions import Fraction

import pytest

from common.domain_plan_figuration import FigurationSpec
from common.formation_load import load_formation
from mix.mix_resolve_carrier import carrier_timeline

_BAR: Fraction = Fraction(1)
# The two-voice keyboard's parts: the soprano is part 0 (upper), the bass part 1 (lower, the foundation).
_SOPRANO: int = 0
_BASS: int = 1
# keyboard_2's and keyboard_3_rh's first part (`Formation.first_in_order()`), read from the formation: the carrier
# of a span that names no lead part.
_FIRST: int = load_formation("keyboard_2").first_in_order()


def _span(start_bar: int, bars: int, part: int | None) -> FigurationSpec:
    return FigurationSpec(start_bar=start_bar, bars=bars, from_key="G",
                          progression=(1,) * bars, lead_part=part)


def _leader_at(timeline: list[tuple[Fraction, Fraction, int]], bar: int) -> int:
    """Who leads in 1-based BAR, read off the timeline."""
    at: Fraction = (bar - 1) * _BAR + Fraction(1, 2)
    hits: list[int] = [voice for lo, hi, voice in timeline if lo <= at < hi]
    assert len(hits) == 1, f"bar {bar} is covered {len(hits)} times by {timeline}"
    return hits[0]


def check_a_carrier_swap_hands_the_lead_over() -> None:
    # The shape of the capriccio the operator auditioned: soprano-led, then a bass-led turn, then
    # back. Before #0483 the resolver read no entries and led with voice 0 for all of it.
    timeline = carrier_timeline(
        [_span(1, 10, _SOPRANO), _span(11, 4, _BASS), _span(15, 7, _SOPRANO)],
        bar_length=_BAR, total=Fraction(21), voice_count=2, first_part=_FIRST)
    assert [_leader_at(timeline, bar) for bar in (1, 10, 11, 14, 15, 21)] == [0, 0, 1, 1, 0, 0]


def check_a_span_leads_from_its_part_and_a_span_naming_none_from_the_first_part() -> None:
    # A three-voice keyboard: the foundation is part 2, the lowest SEAT -- never a fixed 1; a span naming
    # no lead part (a Form that plans no owner schedule) runs its figure on the formation's first part.
    timeline = carrier_timeline([_span(1, 2, 2), _span(3, 2, None)], bar_length=_BAR, total=Fraction(4),
                                voice_count=3, first_part=_FIRST)
    assert [_leader_at(timeline, bar) for bar in (1, 2, 3, 4)] == [2, 2, _FIRST, _FIRST]


def check_a_span_naming_no_lead_part_rides_the_first_part_it_is_handed() -> None:
    # The carrier of a span naming no lead part is the first part the caller hands in, whatever it is (item 155):
    # handed part 1 (a fixture: every shipped formation's first part is 0), the span leads from part 1.
    # Falsifiable against a timeline that reads index 0 (the top seat by rank) for such a span.
    first_part: int = _BASS
    assert first_part != _FIRST, "fixture: the handed first part must differ from the shipped one, or 0 would pass"
    timeline = carrier_timeline([_span(1, 2, None)], bar_length=_BAR, total=Fraction(2), voice_count=2,
                                first_part=first_part)
    assert [_leader_at(timeline, bar) for bar in (1, 2)] == [first_part, first_part]


def check_a_span_led_by_an_inner_part_leads_from_that_part() -> None:
    # The parts core's K5 retired the rank roles (nvoice_parts.md S10.6 item 57): the timeline reads the span's lead
    # PART itself, so the middle part of three leads its own span -- where the rank roles refused it for sitting on
    # neither outer seat. Falsifiable against a timeline that still read a rank: it moves the lead to an outer seat.
    timeline = carrier_timeline([_span(1, 2, 1)], bar_length=_BAR, total=Fraction(2), voice_count=3,
                                first_part=_FIRST)
    assert [_leader_at(timeline, bar) for bar in (1, 2)] == [1, 1]


def check_the_timeline_is_total_and_gapless() -> None:
    # The appended final cadence is not covered by any figuration span; the role at every moment
    # is total (section 4.2), so the uncovered tail holds the carrier before it.
    timeline = carrier_timeline([_span(1, 2, _SOPRANO), _span(3, 2, _BASS)],
                                bar_length=_BAR, total=Fraction(6), voice_count=2, first_part=_FIRST)
    assert timeline[0][0] == Fraction(0) and timeline[-1][1] == Fraction(6)
    assert all(hi == timeline[i + 1][0] for i, (_lo, hi, _v) in enumerate(timeline[:-1]))
    assert _leader_at(timeline, 5) == 1, "the tail holds the bass carrier that preceded it"


def check_a_gap_before_the_first_span_takes_its_carrier() -> None:
    timeline = carrier_timeline([_span(3, 2, _BASS)], bar_length=_BAR, total=Fraction(4),
                                voice_count=2, first_part=_FIRST)
    assert _leader_at(timeline, 1) == 1


def check_refuses_a_piece_with_no_figuration_span() -> None:
    with pytest.raises(AssertionError, match="at least one figuration span"):
        carrier_timeline([], bar_length=_BAR, total=Fraction(4), voice_count=2, first_part=_FIRST)


def check_refuses_spans_that_all_fall_outside_the_piece() -> None:
    with pytest.raises(AssertionError, match="outside"):
        carrier_timeline([_span(9, 2, _BASS)], bar_length=_BAR, total=Fraction(0), voice_count=2,
                         first_part=_FIRST)


def check_refuses_a_lead_part_the_mix_does_not_seat() -> None:
    """A span naming a part outside the piece (the retired rank read refused it as seating no outer seat) has no
    voice to lead from: refused, never a leader the mix cannot ride."""
    with pytest.raises(AssertionError, match="does not seat"):
        carrier_timeline([_span(1, 2, 5)], bar_length=_BAR, total=Fraction(4), voice_count=2,
                         first_part=_FIRST)


def check_refuses_a_first_part_outside_the_mix() -> None:
    """The formation's first part carries every span that names no lead part; one the mix does not seat (part 5 of
    a two-voice mix) has no voice to ride: refused naming the mix's parts, never a leader the mix cannot ride."""
    with pytest.raises(AssertionError, match="is not one of"):
        carrier_timeline([_span(1, 2, None)], bar_length=_BAR, total=Fraction(4), voice_count=2, first_part=5)
