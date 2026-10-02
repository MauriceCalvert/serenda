"""planner.spun_runner_pins: the bars where LINE admits shift 0 only (M1c design A2 S3 R35, S10 builds M4/M5).

Must-reject each: a comma's approach-to-landing bars, a develop span's bars, a shadow span's bars and the bar before
it are pinned; a plain breath, a state span, and a bar outside them are not.
"""
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

from common.constants_breath import BREATH_TIER_COMMA, BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.constants_figuration import FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PARALLEL
from common.testing.dto_builders import a_figuration_spec
from planner.spun_runner_pins import zero_shift_bars

_BAR = Fraction(1)


def _breath(tier: str, *, approach: Fraction, bar: int) -> SimpleNamespace:
    return SimpleNamespace(tier=tier, approach=approach, bar=bar)


def _span(start: int, bars: int, *, family: str = FIGURE_FAMILY_GESTURE, develop: str | None = None):
    return replace(a_figuration_spec(start_bar=start, bars=bars), figure_family=family, spun_develop=develop)


def check_a_commas_bars_are_pinned_and_a_plain_breaths_are_not() -> None:
    spans = [_span(1, 12)]
    comma = _breath(BREATH_TIER_COMMA, approach=Fraction(5, 2), bar=4)       # P in bar 3, the breath ends bar 4
    thinning = _breath(BREATH_TIER_THINNING, approach=Fraction(8), bar=9)    # P on bar 9's downbeat
    plain = _breath(BREATH_TIER_PLAIN, approach=Fraction(10), bar=11)
    got = zero_shift_bars(figurations=spans, breaths=[comma, thinning, plain], bar_length=_BAR)
    assert got == frozenset({3, 4, 9})


def check_develop_and_shadow_bars_and_the_shadow_seed_bar_are_pinned() -> None:
    spans = [_span(1, 3), _span(4, 2, develop="descend"), _span(6, 2), _span(8, 2, family=FIGURE_FAMILY_PARALLEL)]
    got = zero_shift_bars(figurations=spans, breaths=[], bar_length=_BAR)
    assert got == frozenset({4, 5, 7, 8, 9}), "develop 4-5, shadow 8-9 and its seed bar 7; state bars 1-3, 6 free"
