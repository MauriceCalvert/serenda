"""The reachable set's figure verdicts memoised on what the law reads (`weave_walk_fits`, design_fortspinnung.md
S8.13.20 C2) -- and the memo key's two must-differ contexts: two upper contexts sounding the same pitches at all five
onsets of a half bar, differing only in a LANDING tone's next note (a step down against a leap), or in whether the
landing tone was struck in the landing bar or held in from the bar before, MUST key differently and MUST get
different verdicts (``_untreated`` reads both).

The fixture episode (`tests.weave_walk_fixture`): bars 3-4 of A minor 4/4, the landing bar is bar 4 ([3, 4)); its
first half bar is iv (D F A), its second V (E G# B). The bass figure D3 E3 F3 G3 into E3 sounds against an upper E5 --
a non-chord tone of iv, dissonant with the bass's D3 and F3 on the beats.
"""
from fractions import Fraction

from tests.weave_walk_fixture import note, walk_frame
from weave.weave_walk_fits import upper_context
from weave.weave_walk_reach import _figure_fits, _fits

F = Fraction
_K: int = 2                     # bar 4's first half bar, t = 3
_SEAT: int = 17                 # D3
_OFFS: tuple[int, ...] = (1, 2, 3)      # D3 E3 F3 G3
_NEXT: int = 18                 # E3 (its position), V's seat at 7/2


def _uppers(e5_at: Fraction, then: int) -> list:
    """Voice 0's E5 sounding [*e5_at*, 15/4) -- through all five onsets of the half bar -- then *then* at 15/4."""
    return [note(0, 76, e5_at, F(15, 4) - e5_at), note(0, then, F(15, 4), F(1, 4))]


def _verdict(uppers: list) -> tuple[tuple, bool]:
    fr = walk_frame()
    return upper_context(fr, _K, uppers), _figure_fits(fr, _K, _SEAT, _OFFS, _NEXT, False, uppers)


def check_a_landing_tone_left_by_step_is_treated_and_by_leap_is_not() -> None:
    step_ctx, step_ok = _verdict(_uppers(F(3), 74))     # E5 -> D5: a non-chord tone left by step, exempt
    leap_ctx, leap_ok = _verdict(_uppers(F(3), 69))     # E5 -> A4: untreated, judged as a chord tone
    assert step_ok and not leap_ok
    assert step_ctx != leap_ctx, "the same five sounding pitches; the key must still tell them apart"


def check_a_landing_tone_struck_in_the_landing_bar_and_one_held_in_differ() -> None:
    struck_ctx, struck_ok = _verdict(_uppers(F(3), 69))         # struck at bar 4, left by leap: untreated
    held_ctx, held_ok = _verdict(_uppers(F(11, 4), 69))         # held in from bar 3: never untreated
    assert held_ok and not struck_ok
    assert struck_ctx != held_ctx


def check_the_memo_returns_the_fresh_verdict_under_each_context() -> None:
    fr = walk_frame()
    for uppers in (_uppers(F(3), 74), _uppers(F(3), 69), _uppers(F(11, 4), 69)):
        ctx = upper_context(fr, _K, uppers)
        assert _fits(fr, _K, _SEAT, _OFFS, _NEXT, False, uppers, ctx) == _figure_fits(
            fr, _K, _SEAT, _OFFS, _NEXT, False, uppers)
    assert len(fr.memo.fits) == 3, "three contexts, three entries: none shared a key"
