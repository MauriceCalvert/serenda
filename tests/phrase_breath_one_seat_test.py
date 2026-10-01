"""planner.phrase_breath_one_seat: the comma's ONE SEAT (stage BR.1b), on tests/breath_runner_fixture.py's full comma
(bar 2: G major [1, 3/2), C major [3/2, 2)) in C on the two-part keyboard.

At the fixture's register target C5 (72) the soprano runner seats V on G4 and W on C5: V's third B4 IS the leading
tone under C5, so the two seats agree and the V -> I may breathe as a comma. MUST REJECT: V's seat an octave up or
down (`seats_agree` false); a target of E5 (76), which seats V on G5 and W on C5 -- V's third B5 an octave above the
leading tone B4, refused at plan time; any upper runner on a voice-led texture (its octaves are planned after the
breath plan). A lower runner holds the dominant root and is never refused.
"""
from dataclasses import replace
from fractions import Fraction

from common.testing.dto_builders import a_variant
from planner.phrase_breath_one_seat import comma_seat_refusal_at, seats_agree
from register.chord_window import bar_windows
from tests import breath_runner_fixture as fx

_BAR = 2
_WINDOWS = bar_windows(bar=_BAR, bar_length=Fraction(1), grid=fx.GRIDS[fx.COMMA])
_V, _W = 0, 1


def _refusal(*, lead: int, target: int | None = None, voice_led: bool = False) -> str | None:
    spec = fx.span(lead=lead)
    if target is not None:
        spec = replace(spec, gait_variant=a_variant(register_targets=(target, target)))
    return comma_seat_refusal_at((spec, _BAR, _WINDOWS, _V), (spec, _BAR, _WINDOWS, _W), scoring=fx.SCORING,
                                 metre=fx.METRE, voice_led=voice_led)


def check_the_seats_agree_where_vs_third_is_ws_leading_tone_and_never_an_octave_off() -> None:
    rws = fx.windows(kind=fx.COMMA, lead=fx.SOPRANO)[fx.SOPRANO]
    approach, landing = (next(rw for rw in rws if (rw.bar, rw.w) == (_BAR, w)) for w in (_V, _W))
    assert seats_agree(approach=approach, landing=landing, approach_shift=0, landing_shift=0)
    for octave in (-1, 1):
        assert not seats_agree(approach=approach, landing=landing, approach_shift=octave, landing_shift=0), octave
        assert not seats_agree(approach=approach, landing=landing, approach_shift=0, landing_shift=octave), octave


def check_an_upper_runners_comma_is_admitted_on_one_seat_and_refused_on_two() -> None:
    assert _refusal(lead=fx.SOPRANO) is None
    apart = _refusal(lead=fx.SOPRANO, target=76)
    assert apart is not None and "an octave or more from W's leading tone" in apart


def check_a_voice_led_upper_runner_is_refused_and_a_lower_runner_never() -> None:
    led = _refusal(lead=fx.SOPRANO, voice_led=True)
    assert led is not None and "voice-led entry" in led
    assert _refusal(lead=fx.BASS, voice_led=True) is None
    assert _refusal(lead=fx.BASS, target=60) is None
