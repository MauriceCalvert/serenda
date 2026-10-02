"""L's relational protections items 8, 9 and 11 (docs/Tier3_Design/figure_memory.md S4.3), exercised through the
solve (`plan_line`) and the final assert (`assert_line`) on SYNTHETIC adapters (tests/line_kernel_test.Synth:
positions are MIDI pitches, each onset lists its candidates in the family's order; one onset per window, so no apex).

The runner is part 0, fixed, one quarter per note; the line is part 1, below it; 4/4. In each case G carries one
metric-class member (parallel fifths on consecutive beats) and exactly one candidate cures it -- by planting an
instance of the item under test that G does not carry, so L must REFUSE the cure and keep G's line (the member
stands, CLASS 1); with a clean second cure offered, L takes that one instead. The final assert refuses the
planted instance on its own, naming its kind and onset.

- Item 8, a NEAR succession: octaves two beats apart in similar motion (C5/C4 -> E5/E4), across a held beat.
- Item 9, a DIRECT octave: a sixth into an octave on a beat, both voices falling, the upper by a third.
- Item 11, a CIRCLE: E F G E, three pitches within a major third, returning to the first.
"""
from collections.abc import Sequence

import pytest

from common.domain import Note
from planner.line_kernel import Layer, greedy_line
from planner.line_kernel_assert import assert_line
from planner.line_kernel_solve import plan_line
from planner.line_kernel_part_units import line_marks
from planner.line_kernel_view import instances, surface
from tests.line_kernel_test import Q, Synth, heard, window

_METRE: tuple[int, int] = (4, 4)


def _runner(pitches: Sequence[int]) -> dict[int, list[Note]]:
    return {0: [Note(pitch=p, onset=i * Q, duration=Q, voice=0, degree=0) for i, p in enumerate(pitches)]}


def _g(cands: tuple[tuple[int, ...], ...], *, per: int = 1) -> tuple[Layer, ...]:
    """G over bar 1, windows of *per* onsets (fewer than three: no apex)."""
    return greedy_line(adapter=Synth(), windows=[
        window(bar=1, part=1, start=i * Q, w=i // per, cands=cands[i:i + per]) for i in range(0, len(cands), per)])


def _plan(layers: Sequence[Layer], runner: Sequence[int]) -> tuple[tuple[int, ...], tuple[int, ...], int]:
    solve = plan_line(layers=heard(layers), fixed=_runner(runner), metre=_METRE, priced=True, domain=None)
    return solve.midis, solve.departures, solve.members


# Item 8: G = F4 G4 E4 under C5 D5 E5 -- fifths C5/F4 -> D5/G4, the member. The one cure, C4 at beat 0, sounds an
# octave under C5 that moves in similar motion to the octave E5/E4 two beats later: a near succession G lacks.
_NEAR_RUNNER: tuple[int, ...] = (72, 74, 76)


def check_item_8_refuses_a_cure_that_plants_a_near_succession() -> None:
    assert _plan(_g(((65, 60), (67,), (64,))), _NEAR_RUNNER) == ((65, 67, 64), (), 1)


def check_item_8_takes_a_clean_cure_where_one_is_offered() -> None:
    assert _plan(_g(((65, 60, 64), (67,), (64,))), _NEAR_RUNNER) == ((64, 67, 64), (0,), 0)


# Item 9: G = G4 F4 G4 under E5 C5 D5 -- fifths C5/F4 -> D5/G4, the member. The one cure at beat 1, C4, arrives on
# the octave C5/C4 from the sixth E5/G4 with both voices falling and the upper by a major third: a direct octave.
_DIRECT_RUNNER: tuple[int, ...] = (76, 72, 74)


def check_item_9_refuses_a_cure_that_plants_a_direct_octave() -> None:
    assert _plan(_g(((67,), (65, 60), (67,))), _DIRECT_RUNNER) == ((67, 65, 67), (), 1)


def check_item_9_takes_a_clean_cure_where_one_is_offered() -> None:
    assert _plan(_g(((67,), (65, 60), (67, 62))), _DIRECT_RUNNER) == ((67, 65, 62), (2,), 0)


# Item 11: G = E4 F4 G4 A4 under C5 D5 D5 E5 -- fifths D5/G4 -> E5/A4, the member. The one cure at beat 3, E4,
# makes the line E F G E: a circle G lacks. D4 there cures cleanly.
_CIRCLE_RUNNER: tuple[int, ...] = (72, 74, 74, 76)


def check_item_11_refuses_a_cure_that_plants_a_circle() -> None:
    assert _plan(_g(((64,), (65,), (67,), (69, 64)), per=2), _CIRCLE_RUNNER) == ((64, 65, 67, 69), (), 1)


def check_item_11_takes_a_clean_cure_where_one_is_offered() -> None:
    assert _plan(_g(((64,), (65,), (67,), (69, 64, 62)), per=2), _CIRCLE_RUNNER) == ((64, 65, 67, 62), (3,), 0)


@pytest.mark.parametrize("cands, runner, planted, per, match", [
    (((65, 60), (67,), (64,)), _NEAR_RUNNER, (60, 67, 64), 1, "'near' instance at onset 1/2"),
    (((67,), (65, 60), (67,)), _DIRECT_RUNNER, (67, 60, 67), 1, "'direct' instance at onset 1/4"),
    (((64,), (65,), (67,), (69, 64)), _CIRCLE_RUNNER, (64, 65, 67, 64), 2, "'circle' instance at onset 3/4"),
], ids=["near", "direct", "circle"])
def check_the_final_assert_refuses_the_planted_instance(cands: tuple, runner: tuple[int, ...],
                                                        planted: tuple[int, ...], per: int, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        assert_line(layers=heard(_g(cands, per=per)), fixed=_runner(runner), metre=_METRE, sounds=planted, members=0)


@pytest.mark.parametrize("cands, runner, planted, per, kind", [
    (((65, 60), (67,), (64,)), _NEAR_RUNNER, (60, 67, 64), 1, "near"),
    (((67,), (65, 60), (67,)), _DIRECT_RUNNER, (67, 60, 67), 1, "direct"),
    (((64,), (65,), (67,), (69, 64)), _CIRCLE_RUNNER, (64, 65, 67, 64), 2, "circle"),
], ids=["near", "direct", "circle"])
def check_each_planted_cure_adds_exactly_its_own_instance(cands: tuple, runner: tuple[int, ...],
                                                         planted: tuple[int, ...], per: int, kind: str) -> None:
    # The refusals above are the item's alone: the planted cure adds one instance G lacks, of that kind, and no
    # class member of its own.
    layers = _g(cands, per=per)
    fixed = _runner(runner)
    lines = frozenset({1})

    def found(midis: Sequence[int]) -> frozenset:
        return instances(notes=surface(layers=layers, fixed=fixed, midis=midis), lines=lines,
                         marks=line_marks(layers), metre=_METRE)
    assert [inst[0] for inst in found(planted) - found([lay.midi for lay in layers])] == [kind]
    assert _plan(_g(tuple((p,) for p in planted), per=per), runner)[2] == 0
