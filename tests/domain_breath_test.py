"""common.domain_breath: the phrase breath's event invariants (the BR design's S6), each with the fixture it must
reject -- every one a valid hand-built site (tests/phrase_breath_fixtures.py) changed in ONE field, so the reject is
the invariant's and nothing else's. E008: no past output.
"""
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants_breath import BREATH_TIER_COMMA, BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_breath_plan import BreathPlan, PhraseEndVerdict
from tests.phrase_breath_fixtures import a_site


def _breath(site: BreathSite, *, motion: Fraction, preferred_over: tuple[int, Fraction] | None = None) -> PhraseBreath:
    return PhraseBreath(**{f.name: getattr(site, f.name) for f in fields(BreathSite)}, motion=motion,
                        preferred_over=preferred_over)


@pytest.mark.parametrize("tier", [BREATH_TIER_PLAIN, BREATH_TIER_COMMA, BREATH_TIER_THINNING])
def check_the_fixture_of_every_tier_is_valid(tier: str) -> None:
    site = a_site(landing=Fraction(16), tier=tier)
    assert _breath(site, motion=site.seconds).tier == tier


def check_the_approach_after_the_landing_is_refused() -> None:
    site = a_site()
    with pytest.raises(AssertionError, match="out of order"):
        replace(site, approach=site.landing + Fraction(1, 8))


def check_the_release_at_or_after_the_barline_is_refused() -> None:
    site = a_site()
    with pytest.raises(AssertionError, match="out of order"):
        replace(site, release=site.barline)


def check_a_release_that_is_no_legal_value_is_refused() -> None:
    """3/32 (a dotted semiquaver) is not a value the output may write."""
    site = a_site()
    with pytest.raises(AssertionError, match="no legal value"):
        replace(site, release=site.barline - Fraction(3, 32))


def check_a_kind_outside_the_closed_set_is_refused() -> None:
    with pytest.raises(AssertionError, match="kinds are a non-empty subset"):
        replace(a_site(), kinds=frozenset({"cadence"}))


def check_a_full_comma_with_an_arrival_is_refused() -> None:
    site = a_site(tier=BREATH_TIER_COMMA)
    with pytest.raises(AssertionError, match="only a thinning comma has an arrival"):
        replace(site, arrival=site.window_start)


def check_a_thinning_comma_whose_arrival_is_not_the_landing_windows_start_is_refused() -> None:
    site = a_site(tier=BREATH_TIER_THINNING)
    with pytest.raises(AssertionError, match="the landing window's start"):
        replace(site, window_start=site.window_start - Fraction(1, 8))


def check_a_full_comma_wider_than_two_felt_beats_is_refused() -> None:
    site = a_site(tier=BREATH_TIER_COMMA)
    with pytest.raises(AssertionError, match="a longer tonic window is a thinning comma"):
        replace(site, window_start=site.landing - Fraction(1, 4), landing=site.landing - Fraction(1, 4),
                approach=site.approach - Fraction(1, 4), span=site.span + Fraction(1, 4))


def check_a_landing_crossing_the_windows_chord_change_is_refused() -> None:
    site = a_site()
    with pytest.raises(AssertionError, match="crosses W's chord change"):
        replace(site, window_start=site.landing + Fraction(1, 8))


def check_a_breath_after_29_999_seconds_is_refused_and_after_exactly_30_kept() -> None:
    site = a_site(landing=Fraction(16))
    assert _breath(site, motion=Fraction(30)).motion == 30
    with pytest.raises(AssertionError, match="only after 30 s of motion"):
        _breath(site, motion=Fraction(30) - Fraction(1, 1000))


def check_preferred_over_on_a_plain_tier_is_refused() -> None:
    site = a_site(landing=Fraction(16))
    with pytest.raises(AssertionError, match="only a comma is preferred"):
        _breath(site, motion=Fraction(40), preferred_over=(1, site.seconds - 5))


def check_preferred_over_more_than_10_seconds_before_is_refused_and_exactly_10_kept() -> None:
    site = a_site(bar=9, landing=Fraction(16), tier=BREATH_TIER_COMMA)
    assert _breath(site, motion=Fraction(40), preferred_over=(8, site.seconds - 10)).preferred_over is not None
    with pytest.raises(AssertionError, match="only a comma is preferred"):
        _breath(site, motion=Fraction(40), preferred_over=(8, site.seconds - 10 - Fraction(1, 1000)))


def check_a_plan_whose_breath_is_no_suitable_phrase_end_is_refused() -> None:
    site = a_site(landing=Fraction(16))
    unsuitable = PhraseEndVerdict(bar=site.bar, kinds=site.kinds, chord="vii in C", site=None,
                                  why="unstable chord (diminished): no perfect fifth", verdict="unsuitable")
    with pytest.raises(AssertionError, match="not all suitable phrase ends"):
        BreathPlan(tempo_bpm=60, metre=(4, 4), felt=site.felt, motion_end=Fraction(20), ends=(unsuitable,),
                   breaths=(_breath(site, motion=site.seconds),))


def check_a_verdict_with_both_a_site_and_a_reason_is_refused() -> None:
    site = a_site()
    with pytest.raises(AssertionError, match="exactly one of a site"):
        PhraseEndVerdict(bar=site.bar, kinds=site.kinds, chord="I in C", site=site, why="both", verdict="x")
