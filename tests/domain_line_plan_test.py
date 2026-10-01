"""The line plan's types (docs/Tier3_Design/figure_memory.md S3.5): a valid runner window, a valid principal window,
and the MUST-REJECT fixtures FM S6 names -- a class/provenance mismatch, a secondary, a T role, unsorted notes, an
onset outside the window, an empty window, an opening without a statement and a statement without an opening, a
`blocked_by` outside the kernel's names -- plus the shape rules each type states (a seat or shift that is no integer
note, a statement's anchor that is no diatonic position, a departure that is no departure or names no planned note, a
greedy line with provenance, a member that is no voice pair) -- and a window a phrase breath touches (stage BR):
where it holds the landing, its last note sounds there, unbroken to the release and no further, attacked at the
landing, at the thinning comma's arrival or on a held voice's own strike; must reject a part silent at the landing,
a landing note broken before the release, a note sounding in the release, a moving part's landing struck early.
Each fixture breaks ONE rule of a valid object and is matched on its refusal (E007).
"""
import re
from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction

from dataclasses import fields

import pytest

from common.constants_breath import (
    BREATH_CARRIER_RUNNER,
    BREATH_MODE_APPROACH,
    BREATH_TIER_COMMA,
    BREATH_TIER_PLAIN,
    BREATH_TIER_THINNING,
)
from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PARALLEL
from common.constants_texture import LINE_BLOCKS, LINE_PROTECTIONS
from common.domain_breath import BreathSite, BreathTouch, PhraseBreath
from common.domain_line_plan import Departure, LinePlan, MemberRef, PlannedWindow, RawNote, Residual, RunnerPlan
from tests.phrase_breath_fixtures import a_site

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
    assert LINE_BLOCKS == ("fixed", "breath", "compass", "spelling", *LINE_PROTECTIONS, "domain", "trade")
    assert [Residual(member=_MEMBER, blocked_by=name).blocked_by for name in LINE_BLOCKS] == list(LINE_BLOCKS)


# ---- the joint landing (stage BR, the BR design's S6 as critique 2 build MAJOR 1 revised it) -------------------

def _touch(tier: str = BREATH_TIER_PLAIN) -> BreathTouch:
    """A breath landing at 3/2 and releasing at 15/8 (the bar [1, 2)), its approach from 1 (tests/phrase_breath_
    fixtures.py), the runner walking it."""
    site = replace(a_site(tier=tier), seconds=Fraction(30))
    breath = PhraseBreath(**{f.name: getattr(site, f.name) for f in fields(BreathSite)}, motion=Fraction(30),
                          preferred_over=None)
    return BreathTouch(breath=breath, runner_mode=BREATH_MODE_APPROACH, carrier=BREATH_CARRIER_RUNNER,
                       runner_member=0 if tier == BREATH_TIER_COMMA else 2, approach_rhythm=(_EIGHTH,),
                       continuation_rhythm=(_EIGHTH,) if tier == BREATH_TIER_THINNING else None, slowed=False,
                       opening=2)


_W = (Fraction(1), Fraction(2))
_APPROACH: tuple[RawNote, ...] = ((Fraction(1), Fraction(1, 4), 67, 5), (Fraction(5, 4), Fraction(1, 4), 65, 4))
_LANDS: RawNote = (Fraction(3, 2), Fraction(3, 8), 64, 3)


def _breathing(*, notes: tuple[RawNote, ...] = (*_APPROACH, _LANDS), role: str = "R",
               tier: str = BREATH_TIER_PLAIN) -> PlannedWindow:
    return _window(win_start=_W[0], win_end=_W[1], notes=notes, role=role, breath=_touch(tier))


def check_a_window_holding_the_landing_lands_there_jointly() -> None:
    """The landing note attacked at 3/2 and held to the release at 15/8; a window the breath touches but whose span
    the landing lies outside carries the breath unchecked (its approach); a thinning comma's lower part attacks its
    landing note at the arrival; a held voice lands on its own earlier strike."""
    assert _breathing().breath.breath.landing == Fraction(3, 2)
    assert _window(win_start=Fraction(1, 2), win_end=_W[0], notes=((Fraction(1, 2), _EIGHTH, 64, 3),),
                   breath=_touch()).breath is not None
    assert _breathing(notes=(_APPROACH[0], (Fraction(5, 4), Fraction(5, 8), 60, 1)), tier=BREATH_TIER_THINNING)
    assert _breathing(notes=((Fraction(1), Fraction(7, 8), 60, 1),), role="H")


_LANDING = "does not sound there unbroken to the release"
_LANDING_REJECTS: list[tuple[str, tuple[RawNote, ...], str]] = [
    ("a part silent at the landing", _APPROACH, "R"),
    ("a landing note broken before the release", (*_APPROACH, (Fraction(3, 2), Fraction(1, 4), 64, 3)), "R"),
    ("a note sounding in the release", (*_APPROACH, (Fraction(3, 2), Fraction(1, 2), 64, 3)), "R"),
    ("a note struck in the release", (*_APPROACH, (Fraction(3, 2), Fraction(3, 8), 64, 3),
                                      (Fraction(15, 8), _EIGHTH, 62, 2)), "R"),
    ("a moving part's landing struck before the landing", (_APPROACH[0], (Fraction(5, 4), Fraction(5, 8), 64, 3)),
     "C"),
]


@pytest.mark.parametrize("notes, role", [(n, r) for _, n, r in _LANDING_REJECTS],
                         ids=[i for i, _, _ in _LANDING_REJECTS])
def check_the_joint_landing_rejects(notes: tuple[RawNote, ...], role: str) -> None:
    with pytest.raises(AssertionError, match=_LANDING):
        _breathing(notes=notes, role=role)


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
