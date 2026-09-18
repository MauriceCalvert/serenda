"""The carrier timeline -- who leads in a genre whose lead is a FIGURE, not a subject entry
(render_mix.md section 4.1, finding #0483).

The falsifier that matters is the one the operator heard: a carrier swap must hand the balance
over. A timeline that stays on voice 0 through a bass-led span is the defect, so every fixture
here is stated in terms of who leads WHERE, never in terms of stored output (E008).
"""
from fractions import Fraction

import pytest

from common.domain_plan_figuration import FigurationSpec
from mix.mix_resolve_carrier import carrier_timeline

_BAR: Fraction = Fraction(1)


def _span(start_bar: int, bars: int, role: str) -> FigurationSpec:
    return FigurationSpec(start_bar=start_bar, bars=bars, from_key="G", lead_voice=0,
                          progression=(1,) * bars, lead_role=role)


def _leader_at(timeline: list[tuple[Fraction, Fraction, int]], bar: int) -> int:
    """Who leads in 1-based BAR, read off the timeline."""
    at: Fraction = (bar - 1) * _BAR + Fraction(1, 2)
    hits: list[int] = [voice for lo, hi, voice in timeline if lo <= at < hi]
    assert len(hits) == 1, f"bar {bar} is covered {len(hits)} times by {timeline}"
    return hits[0]


def check_a_carrier_swap_hands_the_lead_over() -> None:
    # The shape of the toccata the operator auditioned: soprano-led, then a bass-led turn, then
    # back. Before #0483 the resolver read no entries and led with voice 0 for all of it.
    timeline = carrier_timeline(
        [_span(1, 10, "soprano"), _span(11, 4, "bass"), _span(15, 7, "soprano")],
        bar_length=_BAR, total=Fraction(21), voice_count=2)
    assert [_leader_at(timeline, bar) for bar in (1, 10, 11, 14, 15, 21)] == [0, 0, 1, 1, 0, 0]


def check_the_bass_role_names_the_register_bass_not_voice_one() -> None:
    # A three-voice keyboard: 'bass' is the lowest SEAT, which is voice 2 here -- never a fixed 1.
    timeline = carrier_timeline([_span(1, 2, "bass")], bar_length=_BAR, total=Fraction(2),
                                voice_count=3)
    assert _leader_at(timeline, 1) == 2


def check_the_timeline_is_total_and_gapless() -> None:
    # The appended final cadence is not covered by any figuration span; the role at every moment
    # is total (section 4.2), so the uncovered tail holds the carrier before it.
    timeline = carrier_timeline([_span(1, 2, "soprano"), _span(3, 2, "bass")],
                                bar_length=_BAR, total=Fraction(6), voice_count=2)
    assert timeline[0][0] == Fraction(0) and timeline[-1][1] == Fraction(6)
    assert all(hi == timeline[i + 1][0] for i, (_lo, hi, _v) in enumerate(timeline[:-1]))
    assert _leader_at(timeline, 5) == 1, "the tail holds the bass carrier that preceded it"


def check_a_gap_before_the_first_span_takes_its_carrier() -> None:
    timeline = carrier_timeline([_span(3, 2, "bass")], bar_length=_BAR, total=Fraction(4),
                                voice_count=2)
    assert _leader_at(timeline, 1) == 1


def check_refuses_a_piece_with_no_figuration_span() -> None:
    with pytest.raises(AssertionError, match="at least one figuration span"):
        carrier_timeline([], bar_length=_BAR, total=Fraction(4), voice_count=2)


def check_refuses_spans_that_all_fall_outside_the_piece() -> None:
    with pytest.raises(AssertionError, match="outside"):
        carrier_timeline([_span(9, 2, "bass")], bar_length=_BAR, total=Fraction(0), voice_count=2)
