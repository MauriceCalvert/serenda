"""planner.phrase_breath_plan: the WALK of the BR design's S3.2 (his 30-second rule, R-5/R-8; "Prefer the comma",
R-6), the placement re-checked from the plan, and the `L2br` line (S8).

Hand-built sites at crotchet = 60 (tests/phrase_breath_fixtures.py: a whole note lasts 4 s, so 30 s of motion is a
landing 15/2 whole notes after the piece's start or the last breath's barline). Exact: a landing at 29.999.. s must
not breathe and one at exactly 30 s must; the comma preference holds at exactly 10 s and not beyond. E008: no past
output.
"""
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_DIALOGUE
from common.constants_breath import (
    BREATH_KIND_PHRASE,
    BREATH_KIND_TURN,
    BREATH_TIER_COMMA,
    BREATH_TIER_PLAIN,
    BREATH_TIER_THINNING,
)
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_breath_plan import BreathPlan, PhraseEndVerdict
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot, a_textured
from planner.phrase_breath_plan import assert_placed, plan_breaths, verdict_of, walk
from planner.phrase_breath_trace import breath_line
from tests.phrase_breath_fixtures import TEMPO, a_site
from tracer import NullTracer

_THIRTY = Fraction(15, 2)                 # 30 s at crotchet = 60, in whole notes
_TINY = Fraction(1, 4000)                 # 1 ms at crotchet = 60


def _bars(breaths: tuple[PhraseBreath, ...]) -> list[int]:
    return [b.bar for b in breaths]


def check_a_landing_at_exactly_30_seconds_breathes() -> None:
    breaths = walk(sites=[a_site(bar=8, landing=_THIRTY)], tempo_bpm=TEMPO)
    assert _bars(breaths) == [8] and breaths[0].motion == 30


def check_a_landing_at_29_999_seconds_does_not_breathe() -> None:
    assert walk(sites=[a_site(bar=8, landing=_THIRTY - _TINY)], tempo_bpm=TEMPO) == ()


def check_the_comma_preference_holds_at_exactly_10_seconds() -> None:
    plain, comma = a_site(bar=8, landing=_THIRTY), a_site(bar=11, landing=_THIRTY + Fraction(5, 2), tier=BREATH_TIER_COMMA)
    breaths = walk(sites=[plain, comma], tempo_bpm=TEMPO)
    assert _bars(breaths) == [11] and breaths[0].preferred_over == (8, Fraction(30))


def check_the_comma_preference_beyond_10_seconds_is_refused() -> None:
    plain = a_site(bar=8, landing=_THIRTY)
    comma = a_site(bar=11, landing=_THIRTY + Fraction(5, 2) + _TINY, tier=BREATH_TIER_COMMA)
    assert _bars(walk(sites=[plain, comma], tempo_bpm=TEMPO)) == [8]


def check_a_comma_that_is_itself_eligible_breathes() -> None:
    assert _bars(walk(sites=[a_site(bar=8, landing=_THIRTY, tier=BREATH_TIER_COMMA)], tempo_bpm=TEMPO)) == [8]


def check_a_phrase_end_passed_by_the_preference_is_never_reconsidered() -> None:
    """A (30 s) is eligible, the comma C (38 s) is preferred over it, B (34 s) lies between: neither A nor B ever
    breathes; the clock restarts at C's barline, and D, 30 s after it, breathes."""
    a, b = a_site(bar=8, landing=_THIRTY), a_site(bar=9, landing=_THIRTY + 1)
    c = a_site(bar=10, landing=_THIRTY + 2, tier=BREATH_TIER_COMMA)
    d = a_site(bar=20, landing=c.barline + _THIRTY)
    breaths = walk(sites=[a, b, c, d], tempo_bpm=TEMPO)
    assert _bars(breaths) == [10, 20]
    assert verdict_of(site=a, breaths=breaths, tempo_bpm=TEMPO) == "eligible, the comma at b10 preferred"
    assert verdict_of(site=b, breaths=breaths, tempo_bpm=TEMPO) == "passed for the comma at b10"


def check_the_clock_restarts_at_the_taken_breaths_barline() -> None:
    a = a_site(bar=8, landing=_THIRTY)
    assert _bars(walk(sites=[a, a_site(bar=16, landing=a.barline + _THIRTY - _TINY)], tempo_bpm=TEMPO)) == [8]
    breaths = walk(sites=[a, a_site(bar=16, landing=a.barline + _THIRTY)], tempo_bpm=TEMPO)
    assert _bars(breaths) == [8, 16] and breaths[1].motion == 30


def _breath(site: BreathSite, motion: Fraction) -> PhraseBreath:
    return PhraseBreath(**{f.name: getattr(site, f.name) for f in fields(BreathSite)}, motion=motion,
                        preferred_over=None)


def _verdict(site: BreathSite) -> PhraseEndVerdict:
    return PhraseEndVerdict(bar=site.bar, kinds=site.kinds, chord="I in C", site=site, why=None, verdict="breathes")


def check_a_plan_breathing_29_999_seconds_after_the_last_breaths_barline_is_refused() -> None:
    """The second breath records 30 s of motion but lands 29.999 s after the first's barline: refused."""
    first = a_site(bar=8, landing=_THIRTY)
    second = a_site(bar=16, landing=first.barline + _THIRTY - _TINY)
    plan = BreathPlan(tempo_bpm=TEMPO, metre=(4, 4), felt=first.felt, motion_end=Fraction(20),
                      ends=(_verdict(first), _verdict(second)),
                      breaths=(_breath(first, Fraction(30)), _breath(second, Fraction(30))))
    with pytest.raises(AssertionError, match="his rule breathes only after 30 s"):
        assert_placed(plan)
    exact = replace(plan, breaths=(plan.breaths[0], _breath(a_site(bar=16, landing=first.barline + _THIRTY),
                                                            Fraction(30))),
                    ends=(_verdict(first), _verdict(a_site(bar=16, landing=first.barline + _THIRTY))))
    assert_placed(exact)


class _Recorder(NullTracer):
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


def check_the_l2br_line_names_every_phrase_end_with_its_verdict() -> None:
    """Twelve 4/4 bars of I in C at crotchet = 60 (vii in bar 10) under one accompanied span: bar 3 lands at 10 s,
    bar 8 at exactly 30 s (it breathes), bar 10 is unstable."""
    spec = replace(a_figuration_spec(start_bar=1, bars=12, lead_part=0), figure_family=FIGURE_FAMILY_DIALOGUE)
    slots = tuple(a_slot(start=Fraction(b - 1), end=Fraction(b)) if b != 10 else
                  a_slot(start=Fraction(9), end=Fraction(10), numeral="vii", root_pc=11,
                         chord_pcs=frozenset({11, 2, 5}), function="D") for b in range(1, 13))
    tracer = _Recorder()
    plan = plan_breaths(ends={3: frozenset({BREATH_KIND_PHRASE}), 8: frozenset({BREATH_KIND_PHRASE}),
                              10: frozenset({BREATH_KIND_TURN})},
                        figurations=[a_textured(spec=spec, scoring=a_scoring())], harmonic_grid=a_grid(slots=slots),
                        metre=(4, 4), tempo_bpm=TEMPO, scoring=a_scoring(), voice_led=False, tracer=tracer)
    assert _bars(plan.breaths) == [8] and len(tracer.lines) == 2
    items = tracer.lines[0].split(" | ")
    assert items[0].startswith("L2br Breath plan: q=60 felt beat 1/4 (1.00 s)")
    assert items[1:] == [
        "b3 10.0 s kinds phrase chord I in C: plain -- before 30 s (10.0 s of motion)",
        "b8 30.0 s kinds phrase chord I in C: plain -- breathes",
        "b10 kinds turn chord vii in C: unsuitable -- unstable chord (diminished): no perfect fifth",
        "stretches past 30 s: none"]
    assert tracer.lines[1].startswith("L2br Breath b8: plain at beat 3 (felt beat 3) of 4/4, 30.00 s, after 30.0 s")


@pytest.mark.parametrize(("tier", "approach"), [(BREATH_TIER_THINNING, "approach from b7 beat 4, "),
                                                (BREATH_TIER_PLAIN, "approach from b8 beat 1, ")])
def check_an_approach_is_named_in_the_bar_it_starts_in(tier: str, approach: str) -> None:
    """Bar 8 of 4/4 ends at 8 whole notes: a thinning comma landing on its beat 3 arrives on its beat 2 and is
    approached a span (two crotchets) before that, from bar 7's beat 4 -- never a beat 0 or a negative beat of bar 8;
    a plain breath landing there is approached from bar 8's own downbeat."""
    site = a_site(bar=8, landing=_THIRTY, tier=tier)
    plan = BreathPlan(tempo_bpm=TEMPO, metre=(4, 4), felt=site.felt, motion_end=Fraction(20), ends=(_verdict(site),),
                      breaths=(_breath(site, Fraction(30)),))
    assert approach in breath_line(plan.breaths[0], plan)
