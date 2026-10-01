"""planner.echo_stamp: `echo` marked on a hand-off by CELL IDENTITY (docs/Tier3_Design/figure_memory.md S5; A.0 R27).

A turn that hands over is marked iff its first FULL statement is the outgoing turn's last full statement's drawn
cell and rhythm, whatever the runner: two parts stating one cell hand it on as an echo. Unmarked: a hand-off between
different rhythms (the same intervals, other durations), a hand-off into a span with no planned statement (a pedal),
a turn that hands nothing over, and any turn of a preset whose palette names no echo. Must-reject: a spun span the
runner plan never stamped (no line-plan door) is refused, never read as "no statement".
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_texture import HANDOFF_MARK_ECHO, OWNER_CAUSE_PHASE, SEAT_CLASS_RUNNER, SEAT_ROLE_RUNNER
from common.domain import FigurationSpec, GestureCell
from common.domain_line_plan import PlannedWindow, RunnerPlan
from common.domain_owner_schedule import OwnerSchedule, of_bars
from common.testing.dto_builders import a_figuration_spec, a_scoring, a_textured, a_variant
from planner.echo_stamp import stamp_echo

_BAR = Fraction(1)
_RUN = GestureCell(intervals=(1, 1, 1), durations=(Fraction(1, 4),) * 4)
_DOTTED = GestureCell(intervals=(1, 1, 1), durations=(Fraction(3, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 4)))
_OWNERS: OwnerSchedule = of_bars(first_bar=1, owners=[0, 0, 1, 1], causes=[OWNER_CAUSE_PHASE] * 4)


def _span(*, start: int, part: int, cell: GestureCell | None, family: str = "spun_gesture") -> FigurationSpec:
    spec = replace(a_figuration_spec(start_bar=start, bars=2, lead_part=part, gait_variant=a_variant()),
                   spun_cell=cell, figure_family=family)
    return a_textured(spec=spec, scoring=a_scoring())


def _window(bar: int) -> PlannedWindow:
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=(bar - 1) * _BAR, win_end=bar * _BAR,
                         notes=(((bar - 1) * _BAR, Fraction(1, 4), 60, 1),), line=None,
                         runner=RunnerPlan(seat_midi=60, shift=0, opening=2, statements=(35,)))


def _doored(spans: list[FigurationSpec]) -> list[FigurationSpec]:
    """The spans with a runner door: one statement per spun bar of each span's runner."""
    door = {}
    for fg in (fg for fg in spans if fg.spun_cell is not None):
        door.setdefault(fg.texture.runner, {}).update({(b, 0): _window(b) for b in range(fg.start_bar,
                                                                                    fg.start_bar + fg.bars)})
    return [replace(fg, gait_variant=replace(fg.gait_variant, line_plan=door)) for fg in spans]


def _marks(spans: list[FigurationSpec], palette: tuple[str, ...] = (HANDOFF_MARK_ECHO,)) -> list[frozenset[str]]:
    return [t.mark for t in stamp_echo(owners=_OWNERS, figurations=spans, palette=palette, bar_length=_BAR).turns]


def check_a_hand_off_restating_the_drawn_cell_is_marked_echo() -> None:
    marks = _marks(_doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_RUN)]))
    assert marks == [frozenset(), frozenset({HANDOFF_MARK_ECHO})], "the first turn hands nothing over"


def check_another_rhythm_or_no_planned_statement_is_unmarked() -> None:
    other = _doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_DOTTED)])
    pedal = _doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=None, family="pedal")])
    assert _marks(other) == _marks(pedal) == [frozenset(), frozenset()]


def check_a_palette_without_echo_marks_nothing() -> None:
    spans = _doored([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_RUN)])
    assert stamp_echo(owners=_OWNERS, figurations=spans, palette=(), bar_length=_BAR) is _OWNERS


def check_a_spun_span_without_the_runner_door_is_refused() -> None:
    """Must-reject: fill 1 runs first; a door-less spun span is a planner-order defect, never 'no statement'."""
    with pytest.raises(AssertionError, match=r"reached the echo stamp with no line-plan door"):
        _marks([_span(start=1, part=0, cell=_RUN), _span(start=3, part=1, cell=_RUN)])
