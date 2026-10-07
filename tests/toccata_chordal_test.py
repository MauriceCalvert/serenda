"""The Adagio's chordal body as a sequence of ideas (docs/Tier3_Design/toccata.md S6h.3, S6i.3): its strikes
(planner.chordal_strikes), the cells and their development (planner.cell_rows, planner.idea_plan), a line realised by
its exact intervals (planner.chordal_figure), the suspension rule (planner.chordal_suspend) and the lines
(planner.chordal_lines). Each rule ships the input it must refuse."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.testing.dto_builders import a_slot
from planner.cell_rows import CellRow, Line
from planner.chordal_figure import generic, line_notes, resolvable, unresolved
from planner.chordal_heads import ChordalRequest, Step
from planner.chordal_lines import part_line
from planner.chordal_search import _priced
from planner.chordal_strikes import plan_strikes
from planner.chordal_suspend import head_sets, suspension_option
from planner.idea_plan import Role, plan_ideas, roles
from playability.playability_body_reach import body_reach
from playability.playability_hand_reach import ReachBody

_Q = Fraction(1, 4)
_E = Fraction(1, 8)
_H = Fraction(1, 2)
_BODY = ReachBody(name="keyboard", voices=(0, 1, 2, 3), reach=body_reach(instrument="harpsichord", hand_span=12))
_I = a_slot(start=Fraction(0), end=_H)                                                     # C E G
_V = a_slot(start=_H, end=Fraction(1), numeral="V", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
_IV = a_slot(start=_H, end=Fraction(1), numeral="IV", function="PD", root_pc=5, chord_pcs=frozenset({5, 9, 0}))
_HELD = CellRow(top=Line((Fraction(0),), (0,)), bass=Line((Fraction(0),), (0,)), inner=(), count=1, works=("W",))
_RUN = CellRow(top=Line((Fraction(0), _E, _Q, 3 * _E), (0, 4, -3, -2)), bass=Line((Fraction(0),), (0,)),
               inner=(_Q,), count=3, works=("W",))


def _strikes(*, slots=(_I, _V)):
    return plan_strikes(slots=list(slots), start=Fraction(0), end=Fraction(1), value=_H, floor=36, ceiling=55, near=None)


def _req(*, cells=(_HELD, _HELD), slots=(_I, _V), seams: frozenset[Fraction] = frozenset()) -> ChordalRequest:
    strikes = _strikes(slots=slots)
    return ChordalRequest(
        strikes=strikes, slots=slots, roles=tuple(Role(c, "cell") for c in cells),
        bass_notes=[(s.onset, s.duration, s.bass) for s in strikes], following=_I, parts=(0, 1, 2), homes=(67, 60),
        top_range=(53, 89), arch=((0.0, 72.0), (1.0, 72.0)), bass_part=3, before=None, context={},
        rates=(1.0, 1.0, 1.0), bar=Fraction(1), beat=_Q, metre=(4, 4), body=_BODY, witness="test", seams=seams)


def check_a_strike_never_outlasts_its_half_bar() -> None:
    whole = a_slot(start=Fraction(0), end=Fraction(1))
    strikes = plan_strikes(slots=[whole], start=Fraction(0), end=Fraction(1), value=_H, floor=36, ceiling=55, near=48)
    assert [(s.onset, s.duration, s.opens_slot) for s in strikes] == [(0, _H, True), (_H, _H, False)]


def check_a_line_keeps_its_exact_intervals() -> None:
    """913's broken chord (up a third, down a fourth, down a second) stays one: never a step-path turn (F2)."""
    assert [generic(s) for s in (0, 1, 2, 3, 4, 5, 7, 12, -14)] == [0, 1, 1, 2, 2, 3, 4, 7, -8]
    notes, price = line_notes(line=_RUN.top, onset=Fraction(0), head=72, slot=_I)
    assert [m for _o, _d, m in notes] == [72, 76, 72, 71] and [d for _o, d, _m in notes] == [_E, _E, _E, _E]
    assert price == 0


def check_a_skip_onto_a_non_chord_tone_costs() -> None:
    skip = Line((Fraction(0), _Q), (0, 5))                    # C5 up a fourth to F5 over C E G: a skip to no chord tone
    assert line_notes(line=skip, onset=Fraction(0), head=72, slot=_I)[1] == 1


def check_a_held_line_holds_its_head() -> None:
    assert line_notes(line=Line((), ()), onset=_H, head=60, slot=_V) == ([(_H, _H, 60)], 0)


def check_the_answer_swaps_the_lines_and_inverts() -> None:
    answer = _RUN.answered(inverted=True)
    assert answer.top == Line((Fraction(0),), (0,)) and answer.bass == Line(_RUN.top.onsets, (0, -4, 3, 2))
    assert _RUN.fragment().top == Line(_RUN.top.onsets[:2], _RUN.top.steps[:2])


def check_ideas_are_new_and_remember() -> None:
    other = CellRow(top=Line((Fraction(0), _Q), (0, 2)), bass=Line((Fraction(0), _E, _Q), (0, 2, 2)), inner=(),
                    count=1, works=("W",))
    ideas = plan_ideas(cells=(_RUN, other), start=9, bars=20, area_starts=(9, 18), seed=1)
    assert [i.bars for i in ideas] == [9, 11] and ideas[0].cell.rhythm != ideas[1].cell.rhythm
    played = roles(ideas)
    assert len(played) == 40 and [r.kind for r in played[16:18]] == ["fragment", "fragment"]
    quoted = [r for r in played[18:] if r.kind == "quote"]
    assert quoted and all(r.cell == ideas[0].cell for r in quoted)


def check_a_body_needs_two_bars() -> None:
    with pytest.raises(AssertionError, match="two or more"):
        plan_ideas(cells=(_RUN,), start=1, bars=1, area_starts=(), seed=1)


def check_a_suspension_holds_a_dissonance_and_resolves_down_by_step() -> None:
    """C5 over the V: no tone of G B D, B4 a step below is -- the 4-3, prepared on the beat before."""
    assert suspension_option(_req(), k=1, prev=72, prev_len=_H) == 71


def check_a_suspension_is_refused_where_it_cannot_be_one() -> None:
    r = _req()
    assert suspension_option(r, k=0, prev=72, prev_len=_H) is None, "no note precedes the first strike"
    assert suspension_option(r, k=1, prev=74, prev_len=_H) is None, "D5 is a tone of V: held, it is no dissonance"
    assert suspension_option(_req(slots=(_I, _IV)), k=1, prev=76, prev_len=_H) is None, "E5 over IV: no step below"
    assert suspension_option(_req(seams=frozenset({_H})), k=1, prev=72, prev_len=_H) is None, "R016: no seam crossing"


def check_only_a_part_that_moves_not_may_suspend() -> None:
    """Over a running top line the top never suspends; the held tenor may."""
    r = _req(cells=(_HELD, _RUN))
    sets = head_sets(r, k=1, held_from=((72, _H), (67, _H), (60, _H)))
    assert not any(0 in s.held for s in sets) and any(2 in s.held for s in sets)


def check_a_suspension_is_prepared_tied_and_resolved() -> None:
    r = _req()
    steps = [Step(heads=(72, 67, 64)), Step(heads=(72, 67, 62), held=frozenset({0}), resolves=((0, 71),))]
    assert part_line(r, steps, i=0) == [(0, _Q, 72), (_Q, _H, 72), (3 * _Q, _Q, 71)]


def check_a_wrong_note_is_refused_and_a_dissonance_must_resolve() -> None:
    """F5 over C E G entered and left by a fourth is a wrong note (Bob's BLOCKER, S6i.5); a passing F is not. A line
    ending on F resolves only where the next chord has a tone a step from it."""
    assert unresolved(notes=[(Fraction(0), _Q, 77), (_Q, _Q, 72)], head=72, slot=_I)
    assert not unresolved(notes=[(Fraction(0), _Q, 74), (_Q, _Q, 77), (_H, _Q, 76)], head=72, slot=_I)
    assert resolvable(last=77, slot=_I, after=_V) and not resolvable(last=77, slot=_I, after=None)
    assert resolvable(last=76, slot=_I, after=None), "a consonance needs no resolution"


def check_past_its_budget_the_search_keeps_the_cheapest_by_whole_cost() -> None:
    """Greedy (S6i.6) keeps ONE choice, and none of the choices priced within the budget is cheaper by its whole cost
    (its own and its lines' warnings): never merely the first that passes."""
    r = _req()
    within = _priced(r, k=0, steps=[], greedy=False, tried=[0])
    past = _priced(r, k=0, steps=[], greedy=True, tried=[0])
    assert within and len(past) == 1 and past[0][0] <= min(c for c, _r, _s in within)
