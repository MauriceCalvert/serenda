"""The entry's FUSION band beside the grid's historic smear band (planner.entry_planner_crossing).

#0414: a third between the two lines of an entry is clean counterpoint vertical by vertical and one
band to the ear. The grid's collision band stays (-octave, minor third) -- it ranks the grid's seats
exactly as before -- while the fusion count adds the thirds, and a seat that sounds any is decided
again for the pair. Falsifiers: a third MUST count as fusion and must NOT count as a smear; a
fourth must count as neither.
"""
from fractions import Fraction

from common.domain import Note
from planner.entry_planner_crossing import (
    FUSION_MIN_SEPARATION,
    MUDDY_MIN_SEPARATION,
    muddy_crossing_count,
)


def _vertical(upper: int, lower: int) -> list[Note]:
    return [Note(pitch=upper, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1),
            Note(pitch=lower, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1)]


def _fusion(upper: int, lower: int) -> int:
    return muddy_crossing_count(notes=_vertical(upper, lower), lead_voice=1, cs_voice=0,
                                min_separation=FUSION_MIN_SEPARATION)


def _smear(upper: int, lower: int) -> int:
    return muddy_crossing_count(notes=_vertical(upper, lower), lead_voice=1, cs_voice=0)


def check_the_bands() -> None:
    assert MUDDY_MIN_SEPARATION == 3 and FUSION_MIN_SEPARATION == 5


def check_a_third_is_fusion_and_not_a_smear() -> None:
    """Bob's bar 7: the countersubject a (major) third over the bass subject's peak."""
    for third in (3, 4):
        assert _fusion(62 + third, 62) == 1, third
        assert _smear(62 + third, 62) == 0, third


def check_a_fourth_is_neither() -> None:
    """MUST REJECT a fourth or wider as fusion."""
    for interval in (5, 7, 12, 16):
        assert _fusion(62 + interval, 62) == 0, interval


def check_a_sub_octave_crossing_is_both() -> None:
    """The lower voice a fifth ABOVE the upper: inside both bands."""
    assert _fusion(60, 67) == 1 and _smear(60, 67) == 1
    assert _fusion(60, 72) == 0, "a clean octave crossing stays out of both"
