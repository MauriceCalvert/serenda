"""Checks for an entry's SOUNDING window (`common.entry_window`; nvoice_parts.md S10.6 item 165, the parts core's WS2).

An entry claims whole bars; it is entered late by `start_offset` (#0526) and sounds `overhang` past its claimed bars
(#0500), the end measured from the CLAIMED bar, never the slid start. The window is stated once and read by the
entry renderer, the checker's span grid and the mix: the second is checked here against `driver_spans._plan_spans`.
REJECT half (E007): a window with no time left to sound in is refused.
"""
from fractions import Fraction

import pytest

from common.domain import EntrySpec, FormalPlan
from common.entry_window import entry_window
from common.testing.dto_builders import a_plan
from driver_spans import _plan_spans

_HALF_BAR: Fraction = Fraction(1, 2)   # a 2/4 bar, so claimed bars and whole notes differ


def _plan(entries: list[EntrySpec]) -> FormalPlan:
    """A 2-part plan holding *entries* and no cadence (`dto_builders.a_plan`)."""
    return a_plan(cadences=[], total_bars=12, voice_count=2, entries=entries)


def _entry(bar: int, entry_bars: int, *, start_offset: Fraction = Fraction(0),
           overhang: Fraction = Fraction(0)) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="C", lead_voice=0, treatment="statement", register={}, delay=None,
                     entry_bars=entry_bars, octaves={}, start_offset=start_offset, overhang=overhang)


def check_a_plain_entry_sounds_over_its_claimed_bars() -> None:
    # Bar 3 of 1/2-whole bars, two bars claimed: [1, 2).
    assert entry_window(_entry(3, 2), _HALF_BAR) == (Fraction(1), Fraction(2))


def check_a_slid_entry_starts_late_and_ends_on_its_claimed_bars() -> None:
    # Entered 1/8 late (#0526); with no overhang the end is still the claimed bars' end, not start + 2 bars.
    assert entry_window(_entry(3, 2, start_offset=Fraction(1, 8)), _HALF_BAR) == (Fraction(9, 8), Fraction(2))


def check_an_overhanging_entry_ends_late() -> None:
    # A delayed entry's follower finishes 1/4 past the claimed bars (#0500).
    assert entry_window(_entry(3, 2, overhang=Fraction(1, 4)), _HALF_BAR) == (Fraction(1), Fraction(9, 4))


def check_a_slid_overhanging_entry_measures_its_end_from_the_claimed_bar() -> None:
    # Both at once: the slide moves the start only; the end is claimed + entry_bars * bl + overhang, so a
    # reader measuring the end from the slid start (9/8 + 1 + 3/8 = 5/2) fails here.
    window = entry_window(_entry(3, 2, start_offset=Fraction(1, 8), overhang=Fraction(3, 8)), _HALF_BAR)
    assert window == (Fraction(9, 8), Fraction(19, 8)), window


@pytest.mark.parametrize("start_offset", [Fraction(5, 4), Fraction(3, 2)])
def check_an_entry_with_no_time_left_to_sound_is_refused(start_offset: Fraction) -> None:
    # MUST-REJECT: one claimed bar of 1 whole plus 1/4 overhang is 5/4 of time; a slide of 5/4 (an empty
    # window) or more (an inverted one) leaves nothing to sound in.
    spec: EntrySpec = _entry(4, 1, start_offset=start_offset, overhang=Fraction(1, 4))
    with pytest.raises(AssertionError, match="the entry at bar 4 sounds over .* no time left to sound in"):
        entry_window(spec, Fraction(1))



def check_the_checker_entry_span_is_the_entry_window() -> None:
    # The span grid's entry span IS the sounding window: an overhanging entry at bar 3 reaches 1/2 past its
    # claimed bars, and the entry it overhangs (bar 5) is entered 1/2 late with its overhang grown by the slide.
    overhanging: EntrySpec = _entry(3, 2, overhang=Fraction(1, 2))
    slid: EntrySpec = _entry(5, 2, start_offset=Fraction(1, 2), overhang=Fraction(1, 2))
    plain: EntrySpec = _entry(1, 2)
    plan: FormalPlan = _plan([slid, plain, overhanging])
    by_name = {s.name: s for s in _plan_spans(plan)}
    assert set(by_name) == {"entry@1", "entry@3", "entry@5"}, sorted(by_name)
    for e in (plain, overhanging, slid):
        span = by_name[f"entry@{e.bar}"]
        assert (span.start, span.end) == entry_window(e, plan.bar_length), (e.bar, span)
        assert span.crossing_exempt
    assert (by_name["entry@3"].start, by_name["entry@3"].end) == (Fraction(2), Fraction(9, 2))
    assert (by_name["entry@5"].start, by_name["entry@5"].end) == (Fraction(9, 2), Fraction(13, 2))
