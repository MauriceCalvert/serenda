"""planner.swell_corun_pace: the co-run's pace (design S3.2, critique 2's N1) and the turn's walk bars.

The registered paces (S3.2's table): 860 x4 C F C F; 863 x3 F B F; 821 x5 B B F F C; 868 x3 C F C; 863 x2 B F; 821
x3 B F C; and 868 at four bars keeps its closing C C (C F C C).

MUST REJECT (design S5): C C in the middle of a turn (Bb_1's old C C C F); a member's class dropped by stretching (821
over two bars would drop its F); three B; a C bar the runner cannot state planned anyway.
"""
import pytest

from planner.swell_corun_pace import _assert_pace, pace_fits, pace_of, walk_bars

_860, _863, _821, _868 = tuple("CCCF"), tuple("FBBF"), tuple("BBFC"), tuple("CFCC")


@pytest.mark.parametrize("sequence, bars, pace", [
    (_860, 4, "CFCF"), (_863, 3, "FBF"), (_821, 5, "BBFFC"), (_868, 3, "CFC"), (_863, 2, "BF"), (_821, 3, "BFC"),
    (_868, 4, "CFCC")])
def check_the_registered_paces(sequence: tuple[str, ...], bars: int, pace: str) -> None:
    assert "".join(pace_of(sequence=sequence, bars=bars)) == pace


def check_c_c_in_the_middle_of_a_turn_is_never_planned() -> None:
    assert "CC" not in "".join(pace_of(sequence=_860, bars=4)), "Bb_1's centre sample C C C F must re-pace"
    with pytest.raises(AssertionError, match="a C after a C before the turn's end"):
        _assert_pace(pace=tuple("CCCF"), sequence=_860, ends_cc=False)


def check_a_class_dropped_by_stretching_is_refused() -> None:
    with pytest.raises(AssertionError, match="dropped a class the member has"):
        pace_of(sequence=_821, bars=2)
    assert not pace_fits(sequence=_821, bars=2) and pace_fits(sequence=_821, bars=3), "the placement's fit test"


def check_three_b_are_refused() -> None:
    with pytest.raises(AssertionError, match="more than 2 B bars running"):
        _assert_pace(pace=tuple("BBBF"), sequence=tuple("BBBF"), ends_cc=False)


def check_the_walk_bars_and_an_unstatable_c_bar() -> None:
    figure, corun = walk_bars(pace=tuple("CFCF"), first_bar=20, statable=lambda bar: True)
    assert figure == frozenset({20, 22}) and corun == frozenset({21, 23})
    with pytest.raises(AssertionError, match="C bars \\[22\\] cannot be relieved"):
        walk_bars(pace=tuple("CFCF"), first_bar=20, statable=lambda bar: bar != 22)
