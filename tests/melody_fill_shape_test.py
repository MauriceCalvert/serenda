"""surface.melody_fill: D006's palindrome guard reads a LINE, and a run always finds its next chord tone
(scarlatti_phrase_design.md P1, the phrase plan's short spans)."""
from fractions import Fraction

import pytest

from surface.melody_fill import RawNote, _chord_tones_near, _run_step, assert_asymmetric, is_palindrome
from register.skeleton import key_pos_midi


_C = key_pos_midi(key="C")


def _line(*midis: int) -> list[RawNote]:
    return [RawNote(onset=Fraction(k, 8), duration=Fraction(1, 8), midi=m, degree=1) for k, m in enumerate(midis)]


@pytest.mark.parametrize("midis", [(60, 62, 60), (67, 62, 62, 67), (60, 59, 60)])
def check_a_neighbour_or_a_turn_is_a_figure_not_a_palindrome(midis: tuple[int, ...]) -> None:
    """The phrase plan's three-bar span of held bars sang C B C: a neighbour, the commonest figure there is."""
    assert not is_palindrome(raw=_line(*midis))


@pytest.mark.parametrize("midis", [(60, 62, 64, 62, 60), (60, 64, 67, 67, 64, 60)])
def check_a_mirrored_line_is_still_refused(midis: tuple[int, ...]) -> None:
    """MUST REJECT: five notes and more that read the same backwards are a line without travel (D006)."""
    with pytest.raises(AssertionError, match="palindrome"):
        assert_asymmetric(raw=_line(*midis))


def check_a_run_far_from_its_root_finds_the_next_chord_tone() -> None:
    """MUST REJECT the root-fixed window (F/12, P1: `min()` of nothing): three octaves above the bar's root the run
    still steps to the next chord tone above, and below it to the next below."""
    base = 21                                  # C3 in C's positions
    prev = base + 7 * 3 + 1                    # D6, three octaves and a step up
    up = _run_step(prev=prev, direction=1, accent=True, base_pos=base, pos_midi=_C)
    down = _run_step(prev=prev, direction=-1, accent=True, base_pos=base, pos_midi=_C)
    assert (_C(up), _C(down)) == (88, 84)      # E6 above, C6 below
    near = _chord_tones_near(base_pos=base, near=prev)
    assert any(p < prev for p in near) and any(p > prev for p in near)


def check_the_landing_bar_ends_a_step_from_the_close() -> None:
    """MUST REJECT the held fifth into the arrival (the P1 screen, Am/13 bar 23: B4 held over the planted B2, then E5
    over E3 -- octaves into the close): the span's last bar ends on the chord tone a STEP from the cadence's first lead
    pitch -- 7 or 2 into 1 over the dominant -- and a one-note bar is that tone."""
    from types import SimpleNamespace
    from surface.melody_landing import _clausula, _landing
    frame = SimpleNamespace(mel_low=55, mel_high=88, metre=(3, 8))
    base = 25                                       # G3, the dominant's root in C's positions
    tone = _clausula(base_pos=base, departure=72, near=71, pos_midi=_C, frame=frame)   # departure C5
    assert _C(tone) in (71, 74)                     # B4 or D5: a step from C5, a tone of G
    assert _landing(onsets=[Fraction(0)], anchor=base + 7 + 2, toward=72, base=base, pos_midi=_C, frame=frame,
                    clausula=tone) == [tone]
    run = _landing(onsets=[Fraction(k, 16) for k in range(6)], anchor=base + 7 + 4, toward=72, base=base,
                   pos_midi=_C, frame=frame, clausula=tone)
    assert run[-1] == tone and len(run) == 6
    assert _clausula(base_pos=base, departure=None, near=71, pos_midi=_C, frame=frame) is None
