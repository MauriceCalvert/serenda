# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The DCP->solver bridge resolves the Roman-numeral skeleton to HarmonicSlots with the
warranted leading tone, and threads the keyboard register in."""

from fractions import Fraction

from subject_generator.subject_dcp_bridge import _resolve_slots, _solver_ranges
from subject_generator.subject_dcp_brief import build_search_brief


def check_dominant_slot_raises_the_minor_leading_tone() -> None:
    # Am: natural 7th is G (pc 7); the dominant E major raises it to G# -> raised {7}.
    slots = _resolve_slots(home_key="Am", skeleton=["i", "V"], n_bars=2, metre=(4, 4))
    assert len(slots) == 2
    tonic, dominant = slots
    assert tonic.local_key == "Am" and dominant.local_key == "Am"
    assert tonic.raised_natural_pcs == frozenset(), "the tonic slot warrants no raise"
    assert dominant.raised_natural_pcs == frozenset({7}), "V must warrant the leading tone"
    # contiguous cover of [0, 2 bars) = [0, 2)
    assert tonic.start == Fraction(0) and tonic.end == Fraction(1)
    assert dominant.start == Fraction(1) and dominant.end == Fraction(2)


def check_major_dominant_needs_no_raise() -> None:
    slots = _resolve_slots(home_key="C", skeleton=["I", "V"], n_bars=1, metre=(4, 4))
    assert all(s.raised_natural_pcs == frozenset() for s in slots), (
        "in major the dominant's third is already the diatonic leading tone"
    )
    assert slots[-1].end == Fraction(1)


def check_register_comes_from_the_keyboard_actuators() -> None:
    brief = build_search_brief(mode="major", seed=1, length_bars=2, metre=(4, 4),
                               harmonic_rhythm="half_bar")
    ranges, max_leap = _solver_ranges(brief=brief)
    assert set(ranges) == {0, 1} and set(max_leap) == {0, 1}
    # voice 0 = right hand (upper) sits above voice 1 = left hand (lower).
    assert ranges[0][1] > ranges[1][1], "the subject hand should reach higher than the CS hand"
    assert all(lo < hi for lo, hi in ranges.values())
    assert all(v > 0 for v in max_leap.values())
