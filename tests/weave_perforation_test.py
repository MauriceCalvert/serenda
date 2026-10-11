"""The apex-perforation diagnostic (weave_register_check + weave_place.min_apex_excursion).

A line PERFORATES the register plan when its best apex-fitting seat still pokes above the apex in
EVERY voice it can sound in -- a composed head-body span too wide for the arch, so no seat avoids
it. The must-reject fixture is a COMPACT line, which fits under the apex and must NOT be flagged.
"""
from __future__ import annotations

from fractions import Fraction as F

from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_parts import WeaveParts
from weave.weave_apex_excursion import min_apex_excursion
from weave.weave_register_check import MIN_APEX_PERFORATION, apex_perforations


def _wide() -> WeaveLine:
    """The prize CS2 contour: a downward tenth after note 2 -- span ~20 semitones, too wide for a
    modest arch (it pierces the apex in every octave)."""
    return WeaveLine(
        (6, 5, 3, 2, 1, 2, 3, 4, 5, 6), (F(1, 10),) * 10,
        (0, -1, -10, -11, -12, -11, -10, -9, -8, -7), "CS2")


def _compact() -> WeaveLine:
    """A stepwise line spanning a third -- it fits comfortably under any reasonable apex."""
    return WeaveLine((1, 2, 3, 2, 1), (F(1, 5),) * 5, (0, 1, 2, 1, 0), "S")


def _complex(apex_lo: int) -> tuple[WeaveComplex, dict[int, int]]:
    """A 2-line complex (compact S over wide CS2) in a wide compass with a LOW apex, so the wide
    line cannot fit under the arch (span > apex - floor) while the compact one can."""
    compass = {0: (40, 90), 1: (40, 90)}
    cx = WeaveComplex(lines=(_compact(), _wide()), key="C", metre=(4, 4),
                      compass=compass, bands=compass, centres={0: 60, 1: 60},
                      parts=WeaveParts(order=(0, 1), first=0, foundation=1))
    return cx, {0: apex_lo, 1: apex_lo}


class CheckMinApexExcursion:
    def check_zero_when_the_line_fits_under_the_apex(self) -> None:
        # a high apex lets even the wide line fit under it at some octave
        assert min_apex_excursion(line=_wide(), key="C", level=0, compass=(40, 90), apex=88) == 0

    def check_positive_when_the_line_pierces_every_octave(self) -> None:
        # span (~20 st) exceeds apex-floor (55-40=15): no octave keeps the top under the apex
        exc = min_apex_excursion(line=_wide(), key="C", level=0, compass=(40, 90), apex=55)
        assert exc >= MIN_APEX_PERFORATION, exc

    def check_compact_line_fits_under_a_modest_apex(self) -> None:
        assert min_apex_excursion(line=_compact(), key="C", level=0, compass=(40, 90), apex=55) == 0


class CheckApexPerforations:
    def check_flags_the_wide_line_only(self) -> None:
        cx, apex = _complex(apex_lo=55)
        flagged = {p.line for p in apex_perforations(cx=cx, apex=apex)}
        assert "CS2" in flagged, flagged          # the wide line perforates in every voice
        assert "S" not in flagged, flagged        # the compact line fits -- MUST NOT be flagged

    def check_no_perforation_under_a_generous_apex(self) -> None:
        # lift the apex above the wide line's reach: nothing perforates
        cx, apex = _complex(apex_lo=88)
        assert apex_perforations(cx=cx, apex=apex) == []

    def check_reports_a_positive_excess(self) -> None:
        cx, apex = _complex(apex_lo=55)
        perfs = apex_perforations(cx=cx, apex=apex)
        assert perfs and all(p.excess >= MIN_APEX_PERFORATION for p in perfs), perfs
