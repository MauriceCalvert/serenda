"""The line plan's types (docs/Tier3_Design/figure_memory.md S3.5): a valid runner window, a valid principal window,
and the MUST-REJECT fixtures FM S6 names -- a class/provenance mismatch, a secondary, a T role, unsorted notes, an
onset outside the window, an empty window, an opening without a statement and a statement without an opening, a
`blocked_by` outside the kernel's names -- plus the shape rules each type states (a seat or shift that is no integer
note, a statement's anchor that is no diatonic position, a departure that is no departure or names no planned note, a
greedy line with provenance, a member that is no voice pair). Each fixture breaks ONE rule of a valid object and is
matched on its refusal (E007).
"""
import re
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PARALLEL
from common.constants_texture import LINE_BLOCKS, LINE_PROTECTIONS
from common.domain_line_plan import Departure, LinePlan, MemberRef, PlannedWindow, RawNote, Residual, RunnerPlan

_START, _END = Fraction(1), Fraction(2)
_EIGHTH = Fraction(1, 8)
_NOTES: tuple[RawNote, ...] = ((Fraction(1), _EIGHTH, 64, 3), (Fraction(9, 8), _EIGHTH, 65, 4),
                               (Fraction(5, 4), _EIGHTH, 67, 5))
_MEMBER = MemberRef(onset=Fraction(1), voices=(0, 1), pitches=(67, 48, 69, 50))


def _runner(**changes: object) -> RunnerPlan:
    plan = RunnerPlan(seat_midi=60, shift=0, opening=2, statements=(16,))
    return replace(plan, **changes)


def _line(**changes: object) -> LinePlan:
    plan = LinePlan(family=FIGURE_FAMILY_DIALOGUE, solver="planned",
                    departures=(Departure(onset=Fraction(9, 8), reference_midi=62, planned_midi=65, cures=(_MEMBER,)),),
                    residuals=(Residual(member=_MEMBER, blocked_by="lane"),))
    return replace(plan, **changes)


def _window(**changes: object) -> PlannedWindow:
    window = PlannedWindow(klass="runner", role="R", win_start=_START, win_end=_END, notes=_NOTES, runner=_runner(),
                           line=None)
    return replace(window, **changes)


def _principal(**changes: object) -> PlannedWindow:
    return replace(_window(klass="principal", role="C", runner=None, line=_line()), **changes)


def check_a_runner_window_and_a_principal_window_hold() -> None:
    assert _window().runner.opening == 2 and _principal().line.departures[0].planned_midi == 65


def check_a_tail_window_has_no_statement_and_no_opening() -> None:
    assert _window(runner=_runner(opening=None, statements=())).runner.statements == ()


def check_a_window_records_each_starting_statements_anchor() -> None:
    plan = _runner(statements=(14, 16, 18), shift=-1, seat_midi=48)
    assert (plan.statements[1], plan.shift) == (16, -1)


def check_a_greedy_line_is_gs_own() -> None:
    assert _line(family=FIGURE_FAMILY_PARALLEL, solver="greedy", departures=(), residuals=()).solver == "greedy"


def check_every_protection_name_is_a_residuals() -> None:
    assert [Residual(member=_MEMBER, blocked_by=name).blocked_by for name in LINE_PROTECTIONS] == list(LINE_PROTECTIONS)


def check_a_residual_names_the_kernels_own_blockers_around_s4_3s_order() -> None:
    """The cure is excluded first by an unmovable note, the hard filters or the spelling (A.0 R33: a move off or onto a
    pitch class the slot raises is no departure), last by the domain or the objective."""
    assert LINE_BLOCKS == ("fixed", "compass", "spelling", *LINE_PROTECTIONS, "domain", "trade")
    assert [Residual(member=_MEMBER, blocked_by=name).blocked_by for name in LINE_BLOCKS] == list(LINE_BLOCKS)


_PROVENANCE = "is not its class's"
_SLOT = "a window is a runner's or a principal's, R, C or H"
_OPENING = "an opening member exactly when a statement starts in the window"
_REJECTS: list[tuple[str, Callable[[], object], str]] = [
    ("runner window carrying a line", lambda: _window(line=_line()), _PROVENANCE),
    ("runner window without its runner plan", lambda: _window(runner=None), _PROVENANCE),
    ("principal window carrying a runner plan", lambda: _principal(runner=_runner()), _PROVENANCE),
    ("principal window without its line", lambda: _principal(line=None), _PROVENANCE),
    ("a secondary", lambda: _window(klass="secondary", runner=None), _SLOT),
    ("a T role", lambda: _window(role="T"), _SLOT),
    ("unsorted notes", lambda: _window(notes=(_NOTES[1], _NOTES[0], _NOTES[2])), "holding onset-ordered notes"),
    ("an onset outside the window", lambda: _window(notes=(*_NOTES, (_END, _EIGHTH, 69, 6))), "a note outside"),
    ("an onset before the window", lambda: _window(notes=((Fraction(7, 8), _EIGHTH, 62, 2), *_NOTES)),
     "a note outside"),
    ("an empty window", lambda: _window(notes=()), "holding onset-ordered notes"),
    ("a reversed window", lambda: _window(win_start=_END, win_end=_START), "a positive window"),
    ("a note of no duration", lambda: _window(notes=((_START, Fraction(0), 64, 3),)), "a note outside"),
    ("a degree past the seventh", lambda: _window(notes=((_START, _EIGHTH, 64, 8),)), "a note outside"),
    ("an opening without a statement", lambda: _runner(statements=()), _OPENING),
    ("a statement without an opening", lambda: _runner(opening=None), _OPENING),
    ("an opening past the octave", lambda: _runner(opening=7), "the opening is a diatonic offset over the root"),
    ("a negative opening", lambda: _runner(opening=-1), "the opening is a diatonic offset over the root"),
    ("a seat outside MIDI", lambda: _runner(seat_midi=128), "a seat or shift that is no integer note"),
    ("a shift that is no integer", lambda: _runner(shift=Fraction(1, 2)), "a seat or shift that is no integer note"),
    ("a non-int anchor", lambda: _runner(statements=(16.0,)), "each statement's anchor is a diatonic position"),
    ("an anchor wrapped as the carry's statement", lambda: _runner(statements=((16,),)),
     "each statement's anchor is a diatonic position"),
    ("a blocked_by outside the kernel's names", lambda: Residual(member=_MEMBER, blocked_by="rub"),
     "blocked_by 'rub' is not one of"),
    ("a departure that is G's note", lambda: Departure(onset=_START, reference_midi=64, planned_midi=64, cures=()),
     "are two distinct MIDI notes"),
    ("a departure naming no planned note",
     lambda: _principal(line=_line(departures=(Departure(onset=_START, reference_midi=60, planned_midi=62,
                                                          cures=()),))),
     "a departure names no planned note of its window"),
    ("a greedy line with departures", lambda: _line(solver="greedy"), "it has no departure and no residual"),
    ("an unknown solver", lambda: _line(solver="lookahead"), "solver 'lookahead'"),
    ("a family no spun span runs", lambda: _line(family="pedal"), "family 'pedal'"),
    ("a member of one voice", lambda: MemberRef(onset=_START, voices=(1, 1), pitches=(67, 48, 69, 50)),
     "two distinct voices and four MIDI pitches"),
    ("a member of three pitches", lambda: MemberRef(onset=_START, voices=(0, 1), pitches=(67, 48, 69)),
     "two distinct voices and four MIDI pitches"),
]


@pytest.mark.parametrize("build, message", [(b, m) for _, b, m in _REJECTS], ids=[i for i, _, _ in _REJECTS])
def check_the_line_plan_types_reject(build: Callable[[], object], message: str) -> None:
    with pytest.raises(AssertionError, match=re.escape(message)):
        build()
