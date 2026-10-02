"""L's part units and the two relational kinds stage M1w adds (`planner.line_kernel_part_units`,
`planner.line_kernel_predicates.is_unlicensed` / `leaps_from_apex`; design B S4.2, C S5).

Must-rejects: a fill NCT left by a leap, a fill NCT at a line's edge, a stepped NCT forming a bare fourth with the
figure, a leap of a fourth away from G's apex; and no `licence` / `apex_leap` unit on a note the solve did not mark.
"""
from fractions import Fraction

import pytest

from common.domain import Note
from planner.line_kernel_part_units import LineMarks, part_units
from planner.line_kernel_predicates import is_unlicensed, leaps_from_apex

_C = frozenset({0, 4, 7})


@pytest.mark.parametrize("p0, p1, p2, fig, bad", [
    (60, 62, 64, 72, False),     # passing D between C and E, a seventh under the figure
    (64, 62, 60, 72, False),     # descending passing
    (60, 62, 60, 72, False),     # lower-neighbour's mirror: an upper neighbour
    (60, 67, 64, 72, False),     # a chord tone leapt into: always licensed
    (55, 62, 64, 72, True),      # an NCT entered by a leap
    (60, 62, 67, 72, True),      # an NCT left by a leap
    (None, 62, 64, 72, True),    # an NCT at the line's edge
    (60, 62, 64, 67, True),      # stepped, but a bare fourth under the figure (G over D)
])
def check_the_licence_is_r3_and_w6(p0: int | None, p1: int, p2: int | None, fig: int, bad: bool) -> None:
    assert is_unlicensed(p0=p0, p1=p1, p2=p2, chord=_C, fig=fig) is bad


@pytest.mark.parametrize("p0, p1, bad", [(79, 77, False), (79, 76, False), (79, 74, True), (79, 84, True)])
def check_a_leap_of_a_fourth_from_the_apex_is_the_fault(p0: int, p1: int, bad: bool) -> None:
    assert leaps_from_apex(p0=p0, p1=p1) is bad


def _notes(pitches: list[int]) -> list[Note]:
    return [Note(pitch=m, onset=Fraction(i, 8), duration=Fraction(1, 8), voice=1, degree=0) for i, m in enumerate(pitches)]


def check_only_marked_notes_carry_the_solved_units() -> None:
    notes = _notes([60, 62, 64, 67])
    bare = part_units(notes, marks=LineMarks(sevenths={}, fills={}, apexes=frozenset()))
    assert {u.kind for u in bare} <= {"xyxy", "circle"}
    marks = LineMarks(sevenths={}, fills={(1, Fraction(1, 8)): (_C, 72)}, apexes=frozenset({(1, Fraction(3, 8))}))
    units = part_units(notes, marks=marks)
    licence = [u for u in units if u.kind == "licence"]
    assert len(licence) == 1 and [n.pitch for n in licence[0].notes] == [60, 62, 64]
    assert not licence[0].test((60, 62, 64)) and licence[0].test((55, 62, 64))
    assert not [u for u in units if u.kind == "apex_leap"], "the last note's apex has no next note"


def check_a_fill_at_the_line_start_reads_no_previous_note() -> None:
    notes = _notes([62, 64])
    marks = LineMarks(sevenths={}, fills={(1, Fraction(0)): (_C, 72)}, apexes=frozenset({(1, Fraction(0))}))
    units = part_units(notes, marks=marks)
    licence = next(u for u in units if u.kind == "licence")
    assert licence.test((62, 64)), "an NCT with no note before it is not stepped into"
    apex = next(u for u in units if u.kind == "apex_leap")
    assert apex.test((62, 67)) and not apex.test((62, 64))
