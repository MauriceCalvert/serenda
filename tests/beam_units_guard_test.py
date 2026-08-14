"""A003 beam-unit guards: a metre absent from the beam tables must raise a
named, actionable error at the raising site, never a bare KeyError (L021).

Both accessors (primary_span, level_step) own a metre-keyed table; #0286 found
level_step indexing its table hard while primary_span already guarded, so an
unlisted metre died with a bare `KeyError` where a named error was authored.
These fixtures reject that shape from BOTH accessors and confirm the happy path
is unmoved.
"""

from fractions import Fraction

import pytest

from output.beam_units import _PRIMARY_STARTS, _SECONDARY_STEP, level_step, primary_span

# A metre deliberately absent from both beam tables. If it is ever added, pick
# another genuinely-unsupported signature -- the point is the guard, not 5/4.
_ABSENT_METRE: tuple[int, int] = (5, 4)


class CheckBeamUnitGuards:
    def check_absent_metre_is_absent(self) -> None:
        assert _ABSENT_METRE not in _PRIMARY_STARTS
        assert _ABSENT_METRE not in _SECONDARY_STEP

    def check_level_step_names_the_missing_metre(self) -> None:
        with pytest.raises(AssertionError, match="no beam-unit row"):
            level_step(_ABSENT_METRE, 2)

    def check_primary_span_names_the_missing_metre(self) -> None:
        with pytest.raises(AssertionError, match="no beam-unit row"):
            primary_span(_ABSENT_METRE, Fraction(0))

    def check_level_step_returns_secondary_for_a_known_metre(self) -> None:
        assert level_step((4, 4), 2) == Fraction(1, 4)
        assert level_step((4, 4), 3) == Fraction(1, 8)

    def check_level_step_still_rejects_a_bad_level(self) -> None:
        with pytest.raises(AssertionError, match="has no break step"):
            level_step((4, 4), 1)
