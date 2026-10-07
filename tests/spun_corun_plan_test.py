"""planner.spun_corun_plan: the co-run states its MEMBER'S shape, solved over the turn (A3b.3, design revision 5
S1 item 2).

The caller's `build` is hand-made here (two bars of crotchets in 4/4 under a stepping runner); the plan hands it the
material's shape, vetoes the solved surface and keeps its notes exactly.

MUST REJECT: a build handed anything but the member's shape; (SYNTHETIC) a shape whose surface runs three fifths
under the runner REFUSED (a parallel is a cost since 2026-10-07: kept, its `d013` traced on its windows); a close
that makes the successor's breath landing re-strike kept; a pace that does not fit the turn; an octave chosen in fill 2
(the plan's notes are the build's, exactly); a shape outside {line, outline} in the material.
"""
from fractions import Fraction

import pytest

from common.domain import Note
from common.domain_corun import CoRunMaterial
from common.pair_relations_load import load_pair_relations
from planner.spun_corun_plan import CoRunBuild, plan_corun_turn
from planner.spun_corun_tiers import TurnSurface

_Q = Fraction(1, 4)
_RUNNER = (72, 74, 76, 77, 79, 77, 76, 74)
_TENTHS = (57, 59, 60, 62, 64, 62, 60, 59)
_FIFTHS = (65, 67, 69, 62, 64, 62, 60, 59)    # three parallel fifths under the runner (the synthetic Bb_1 b20)


def _surface(corun: tuple[int, ...]) -> TurnSurface:
    def notes(ps, voice):
        return tuple(Note(pitch=p, onset=i * _Q, duration=_Q, voice=voice, degree=1) for i, p in enumerate(ps))
    return TurnSurface(corun=notes(corun, 1), runner=notes(_RUNNER, 0), metre=(4, 4),
                       bar_lines=(Fraction(0), Fraction(1), Fraction(2)))


def _build(corun: tuple[int, ...], *, restrikes: bool = False, seen: list[str] | None = None):
    def build(shape: str) -> CoRunBuild:
        if seen is not None:
            seen.append(shape)
        windows = tuple(((20 + b, 0), tuple((i * _Q, _Q, p, 1) for i, p in enumerate(corun) if i // 4 == b))
                        for b in range(2))
        return CoRunBuild(lines={}, windows=windows, cost=10, surface=_surface(corun), strikes_again=restrikes)
    return build


def _material(shape: str = "line", pace: tuple[str, ...] = ("C", "F")) -> CoRunMaterial:
    return CoRunMaterial(member="BWV 868", pace=pace, direction=1, shape=shape)


def _plan(build, material: CoRunMaterial | None = None):
    return plan_corun_turn(material=material or _material(), build=build, relations=load_pair_relations(),
                           fusion_max_bars=2, turn=(20, 2), part=1)


def check_the_build_is_handed_the_members_shape() -> None:
    for shape in ("line", "outline"):
        seen: list[str] = []
        planned = _plan(_build(_TENTHS, seen=seen), material=_material(shape=shape))
        assert seen == [shape] and planned.turn.derivation == shape


def check_the_plan_states_the_builds_notes_exactly() -> None:
    planned = _plan(_build(_TENTHS))
    assert planned.turn.windows == _build(_TENTHS)("line").windows, "fill 2 re-seats nothing: the build's windows"


def check_a_parallel_shape_is_kept_and_its_cost_traced() -> None:
    from planner.spun_corun_plan import turn_marks
    planned = _plan(_build(_FIFTHS))
    assert planned.costs == ("d013",)
    assert all(mark.endswith("solved costs d013") for _plan_mark, mark in turn_marks(planned=planned,
                                                                                       pace=("C", "F")).values())


def check_a_close_that_makes_the_successors_landing_restrike_is_refused() -> None:
    """Cure 1 (C_17 b16): a close that makes the following shadow's breath landing re-strike is vetoed `landing`."""
    with pytest.raises(AssertionError, match=r"breaks a hard rule \(landing\)"):
        _plan(_build(_TENTHS, restrikes=True))


def check_a_pace_that_does_not_fit_the_turn_is_refused() -> None:
    with pytest.raises(AssertionError, match="does not fit the turn"):
        _plan(_build(_TENTHS), material=_material(pace=("C", "F", "C")))


def check_a_shape_outside_the_derivations_is_refused() -> None:
    with pytest.raises(AssertionError, match="is not one of"):
        _material(shape="inv")
