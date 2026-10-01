"""common.domain_breath: the phrase breath's event invariants (the BR design's S6), each with the fixture it must
reject -- every one a valid hand-built site (tests/phrase_breath_fixtures.py) changed in ONE field, so the reject is
the invariant's and nothing else's -- and fill 1's resolution `BreathTouch` (BR.1): its mode, carrier, member and
rhythms, and the joint landing a window holding it must sound (critique 2 build MAJOR 1). E008: no past output.
"""
import re
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants_breath import (
    BREATH_CARRIER_PRINCIPAL,
    BREATH_CARRIER_RUNNER,
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_MODE_APPROACH,
    BREATH_MODE_HOLD,
    BREATH_MODE_LANDS_AT_P,
    BREATH_TIER_COMMA,
    BREATH_TIER_PLAIN,
    BREATH_TIER_THINNING,
)
from common.domain_breath import BreathSite, BreathTouch, PhraseBreath
from common.domain_breath_plan import BreathPlan, PhraseEndVerdict
from planner.phrase_breath_trace import _end_item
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


def check_a_refused_comma_reason_rides_only_a_plain_site_and_the_trace_prints_it() -> None:
    """BR.1b: the reason a V -> I breathes plain (its comma's seats apart) rides a plain site and prints in the
    `L2br Breath plan` item; must reject it on a comma site and on an unsuitable phrase end."""
    site = a_site()
    plain = PhraseEndVerdict(bar=site.bar, kinds=site.kinds, chord="I in C", site=site, why=None, verdict="breathes",
                             comma_why="seats apart")
    assert _end_item(plain) == "b2 6.0 s kinds phrase chord I in C: plain (no comma: seats apart) -- breathes"
    with pytest.raises(AssertionError, match="only a plain site carries the reason"):
        PhraseEndVerdict(bar=site.bar, kinds=site.kinds, chord="I in C", site=a_site(tier=BREATH_TIER_COMMA), why=None,
                         verdict="breathes", comma_why="seats apart")
    with pytest.raises(AssertionError, match="only a plain site carries the reason"):
        PhraseEndVerdict(bar=site.bar, kinds=site.kinds, chord="vii in C", site=None, why="unstable",
                         verdict="unsuitable", comma_why="seats apart")


# ---- BreathTouch: fill 1's resolution (BR.1, the design's S4.3, S6) -------------------------------------------

_QUAVERS: tuple[Fraction, ...] = (Fraction(1, 8),) * 4


def _touch(tier: str = BREATH_TIER_PLAIN, **changes: object) -> BreathTouch:
    """A valid touch of *tier*: the runner walking the approach onto the third (the tonic at a full comma)."""
    site = a_site(landing=Fraction(16), tier=tier)
    fields_ = {"breath": _breath(site, motion=site.seconds), "runner_mode": BREATH_MODE_APPROACH,
               "carrier": BREATH_CARRIER_RUNNER,
               "runner_member": BREATH_MEMBER_ROOT if tier == BREATH_TIER_COMMA else BREATH_MEMBER_THIRD,
               "approach_rhythm": _QUAVERS, "continuation_rhythm": _QUAVERS if tier == BREATH_TIER_THINNING else None,
               "slowed": False}
    merged = fields_ | changes
    opening = BREATH_MEMBER_ROOT if merged["runner_mode"] == BREATH_MODE_HOLD else (
        merged["runner_member"] if merged["runner_mode"] == BREATH_MODE_LANDS_AT_P else BREATH_MEMBER_THIRD)
    return BreathTouch(**({"opening": opening} | merged))


@pytest.mark.parametrize("tier", [BREATH_TIER_PLAIN, BREATH_TIER_COMMA, BREATH_TIER_THINNING])
def check_a_touch_of_every_tier_is_valid_and_a_comma_may_hold(tier: str) -> None:
    assert _touch(tier).carrier == BREATH_CARRIER_RUNNER
    if tier != BREATH_TIER_PLAIN:
        held = _touch(tier, runner_mode=BREATH_MODE_HOLD, carrier=BREATH_CARRIER_PRINCIPAL,
                      runner_member=BREATH_MEMBER_ROOT)
        assert held.carrier == BREATH_CARRIER_PRINCIPAL


def check_the_residual_lands_at_p_on_a_plain_breath_its_principal_carrying() -> None:
    assert _touch(runner_mode=BREATH_MODE_LANDS_AT_P, carrier=BREATH_CARRIER_PRINCIPAL).runner_mode == \
        BREATH_MODE_LANDS_AT_P


_TOUCH_REJECTS: list[tuple[str, dict[str, object], str, str]] = [
    ("a walking runner that does not carry", {"carrier": BREATH_CARRIER_PRINCIPAL}, BREATH_TIER_PLAIN,
     "carries the approach rhythm exactly when it walks"),
    ("a holding runner that carries", {"runner_mode": BREATH_MODE_HOLD}, BREATH_TIER_COMMA,
     "carries the approach rhythm exactly when it walks"),
    ("a mode outside the set", {"runner_mode": "rests", "carrier": BREATH_CARRIER_PRINCIPAL}, BREATH_TIER_PLAIN,
     "carries the approach rhythm exactly when it walks"),
    ("a plain breath held", {"runner_mode": BREATH_MODE_HOLD, "carrier": BREATH_CARRIER_PRINCIPAL},
     BREATH_TIER_PLAIN, "only a comma holds its dominant"),
    ("a comma's runner landing at P", {"runner_mode": BREATH_MODE_LANDS_AT_P, "carrier": BREATH_CARRIER_PRINCIPAL},
     BREATH_TIER_COMMA, "only a plain breath's residual lands at P"),
    ("a landing on the fifth", {"runner_member": 4}, BREATH_TIER_PLAIN, "the root or the third"),
    ("a full comma landing off the tonic", {"runner_member": BREATH_MEMBER_THIRD}, BREATH_TIER_COMMA,
     "the tonic (the root) at a full comma"),
    ("no approach rhythm", {"approach_rhythm": ()}, BREATH_TIER_PLAIN, "a positive approach rhythm"),
    ("a continuation at a plain breath", {"continuation_rhythm": _QUAVERS}, BREATH_TIER_PLAIN,
     "a continuation exactly at a thinning comma"),
    ("no continuation at a thinning comma", {"continuation_rhythm": None}, BREATH_TIER_THINNING,
     "a continuation exactly at a thinning comma"),
    ("an opening past the octave", {"opening": 7}, BREATH_TIER_PLAIN, "opens on member 7"),
    ("a hold opening off the root", {"runner_mode": BREATH_MODE_HOLD, "carrier": BREATH_CARRIER_PRINCIPAL,
                                     "runner_member": BREATH_MEMBER_ROOT, "opening": BREATH_MEMBER_THIRD},
     BREATH_TIER_COMMA, "the dominant root where it holds"),
    ("a landing at P opening off its member", {"runner_mode": BREATH_MODE_LANDS_AT_P,
                                               "carrier": BREATH_CARRIER_PRINCIPAL, "opening": BREATH_MEMBER_ROOT},
     BREATH_TIER_PLAIN, "its landing member where it lands at P"),
]


@pytest.mark.parametrize("changes, tier, message", [(c, t, m) for _, c, t, m in _TOUCH_REJECTS],
                         ids=[i for i, _, _, _ in _TOUCH_REJECTS])
def check_a_touch_rejects(changes: dict[str, object], tier: str, message: str) -> None:
    with pytest.raises(AssertionError, match=re.escape(message)):
        _touch(tier, **changes)


def check_the_joint_landing_sounds_at_the_landing_unbroken_to_the_release_and_no_further() -> None:
    """The last note of a part's window holding the landing: attacked at the landing and ending at the release
    lands; MUST REJECT one ending before the landing (silent there), before the release (broken) or after it (sounding
    in the release), and one attacked before the landing by a part that is no held voice."""
    touch = _touch()
    b = touch.breath
    assert touch.landed(onset=b.landing, end=b.release, held=False)
    assert not touch.landed(onset=b.approach, end=b.landing, held=False)
    assert not touch.landed(onset=b.landing, end=b.release - Fraction(1, 16), held=False)
    assert not touch.landed(onset=b.landing, end=b.barline, held=False)
    assert not touch.landed(onset=b.landing - Fraction(1, 8), end=b.release, held=False)
    assert touch.landed(onset=b.landing - Fraction(1, 8), end=b.release, held=True), "a held voice's own strike"


def check_the_thinning_bass_attacks_at_the_arrival_and_the_residual_runner_at_p() -> None:
    thinning = _touch(BREATH_TIER_THINNING)
    assert thinning.landed(onset=thinning.breath.arrival, end=thinning.breath.release, held=False)
    residual = _touch(runner_mode=BREATH_MODE_LANDS_AT_P, carrier=BREATH_CARRIER_PRINCIPAL)
    assert residual.landed(onset=residual.breath.approach, end=residual.breath.release, held=False)
    assert not _touch().landed(onset=residual.breath.approach, end=residual.breath.release, held=False), (
        "only the residual's runner attacks its landing at P")
