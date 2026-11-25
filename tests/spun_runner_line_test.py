"""planner.spun_runner_line and planner.spun_runner_solve: LINE's step and the runner plan's one solver
(docs/Tier3_Design/figure_memory.md S3.1-S3.2; A.0 R13-R14; stage M1c design A2 S10).

The step is the ear-approved entry programme's (2026-09-29) generalised: it prices every statement seam at 1000 per
semitone, gaps included, adds the candidate's own member and shift ties, and refuses -- by name -- a window's member
or a bar's shift changed between its statements, a restatement inside a window and a hard literal loop. A FREE bar (a
phrase breath's) joins nothing across its barline: no loop window there (a0's rule, the fold's build M2). The solver
ties to the earlier candidate; an every-path refusal names each rule's count. Each rule has a must-reject. (Layer b0
and its fifth rules went with the praeludium's voice-led entry, 2026-11-25.)
"""
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain_note import Note
from planner.spun_runner_line import WINDOW_MEMORY, line_step
from planner.spun_runner_line_nodes import _holds_p, _live
from planner.spun_runner_solve import Choice, solve

_METRE = (4, 4)
_Q = Fraction(1, 4)
_THIRD = 2
_FIFTH = 4                                 # another member, for the carried-member rule
_NONE: frozenset[int] = frozenset()


def _choice(*, bar: int, w: int = 0, head: bool = True, member: int = _THIRD, shift: int = 0,
            anchors: tuple[int, ...] = (30,), pitches: tuple[int, ...] = (60, 64, 67, 72), own: int = 0,
            start: Fraction | None = None) -> Choice:
    """A candidate whose raw notes are *pitches* in quarters from its bar's start (or *start*)."""
    t0 = Fraction(bar - 1) if start is None else start
    raw = tuple((t0 + k * _Q, _Q, m, 1) for k, m in enumerate(pitches))
    return Choice(bar=bar, w=w, head=head, member=member, shift=shift, anchors=anchors, raw=raw, own=own,
                  notes=tuple(Note(pitch=m, onset=o, duration=d, voice=0, degree=g) for o, d, m, g in raw))


def _step(pp: Choice | None, p: Choice | None, c: Choice, free: frozenset[int] = _NONE) -> int | str:
    return line_step(pp, p, c, metre=_METRE, memory=WINDOW_MEMORY, free=free)


def check_the_seam_is_priced_at_the_approved_weight_plus_the_candidates_own_ties() -> None:
    p = _choice(bar=1, pitches=(60, 62, 64, 65))
    c = _choice(bar=2, pitches=(67, 69, 71, 72), own=11)
    assert _step(None, None, c) == 11, "the part's first statement pays its own ties alone"
    assert _step(None, p, c) == 1000 * 2 + 11


def check_a_gap_seam_is_priced() -> None:
    p, c = _choice(bar=1, pitches=(60, 62, 64, 65)), _choice(bar=4, pitches=(72, 71, 69, 67))
    assert _step(None, p, c) == 1000 * 7


def check_a_free_bar_joins_nothing_across_its_barline() -> None:
    """Must-reject the joined reading at a breath's free bar: no loop window across it; the same transition into a
    bar the breath does not free is refused as before."""
    pp, q = _choice(bar=1), _choice(bar=2)
    assert _step(pp, q, _choice(bar=3)) == "loop"
    assert isinstance(_step(pp, q, _choice(bar=3), free=frozenset({3})), int)
    assert isinstance(_step(pp, q, _choice(bar=3), free=frozenset({2})), int), "the window starts at the free bar"


def check_a_windows_member_and_a_bars_shift_are_carried_to_its_later_statements() -> None:
    """Must-reject: a later statement of a window under another first member, or another shift in the same bar."""
    head = _choice(bar=1, pitches=(60, 64))
    later = dict(bar=1, head=False, anchors=(32,), pitches=(67, 71), start=Fraction(1, 2))
    assert _step(None, head, _choice(**later, member=_FIFTH)) == "shift"
    assert _step(None, head, _choice(**later, shift=1)) == "shift"
    assert _step(None, head, _choice(bar=1, w=1, shift=1, pitches=(67, 71), start=Fraction(1, 2))) == "shift"
    assert isinstance(_step(None, head, _choice(**later)), int)


def check_a_restatement_inside_a_window_is_refused() -> None:
    """Must-reject: among three consecutive statements of one window no two share an anchor."""
    s0 = _choice(bar=1, anchors=(30,), pitches=(60, 64))
    s1 = _choice(bar=1, head=False, anchors=(32,), pitches=(64, 67), start=Fraction(1, 2))
    again = dict(bar=1, head=False, pitches=(67, 71), start=Fraction(3, 4))
    assert _step(None, s0, _choice(**again, anchors=(30,))) == "restatement", "the statement before"
    assert _step(s0, s1, _choice(**again, anchors=(30,))) == "restatement", "two statements back"
    assert isinstance(_step(s0, s1, _choice(**again, anchors=(34,))), int)


def check_a_hard_literal_loop_over_three_joined_statements_is_refused() -> None:
    """Must-reject: three joined bars stating one four-note figure literally (the checker's own scanner); a different
    third bar is no loop."""
    pp, p = _choice(bar=1), _choice(bar=2)
    assert _step(pp, p, _choice(bar=3)) == "loop"
    assert isinstance(_step(pp, p, _choice(bar=3, pitches=(60, 64, 67, 71))), int)


def check_the_solver_keeps_the_earlier_candidate_on_an_exact_tie() -> None:
    first, second = _choice(bar=1, anchors=(30,)), _choice(bar=1, anchors=(32,))
    chosen = solve(nodes=[(first, second)], part=0, step=lambda pp, p, c: (0,))
    assert chosen == [first]


def check_a_layer_every_path_breaks_is_refused_with_each_rules_count() -> None:
    """Must-reject (L030): a second shift in one bar is the only way on -- refused by name and count."""
    nodes = [(_choice(bar=1),), (_choice(bar=1, w=1, shift=1, pitches=(67, 71), start=Fraction(1, 2)),)]
    with pytest.raises(AssertionError, match=r"runner v3 bar 1 w1: every path breaks \{'shift': 1\}"):
        solve(nodes=nodes, part=3, step=lambda pp, p, c: _tuple(_step(pp, p, c)))


def _tuple(got: int | str) -> tuple[int] | str:
    return got if isinstance(got, str) else (got,)


def _window(*, bar: int = 3, w: int = 0, starts: tuple, bounds: tuple) -> SimpleNamespace:
    return SimpleNamespace(bar=bar, w=w, starts=starts, bar_end=Fraction(bar), windows=(SimpleNamespace(
        win_start=bounds[0], win_end=bounds[1]),), bounds=bounds)


def check_under_a_breath_only_the_statements_before_p_are_planned() -> None:
    """Design A2 S4.2 and the fold's build M3. Must-reject: a statement at or after P planned; an approach window with
    no statement before P left without its one node; a window wholly after P given one."""
    rw = _window(starts=(Fraction(2), Fraction(9, 4), Fraction(5, 2), Fraction(11, 4)),
                 bounds=(Fraction(2), Fraction(3)))
    cut = {(3, 0): Fraction(5, 2)}
    assert _live(rw, cut) == (Fraction(2), Fraction(9, 4)) and not _holds_p(rw, cut)
    assert _live(rw, {}) == rw.starts, "an untouched window plans every statement"
    on_downbeat = {(3, 0): Fraction(2)}
    assert _live(rw, on_downbeat) == () and _holds_p(rw, on_downbeat), "P on the downbeat: one node, priced"
    after = _window(w=0, starts=(Fraction(5, 2),), bounds=(Fraction(5, 2), Fraction(3)))
    assert _live(after, {(3, 0): Fraction(2)}) == () and not _holds_p(after, {(3, 0): Fraction(2)})
