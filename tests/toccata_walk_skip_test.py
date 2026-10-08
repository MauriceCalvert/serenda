"""The struck support's walk may skip a third between two tones of its chord, as the last preference
(toccata_implement.md S4h; `realizer.support_walk_skips`, `planner.support_inner.walk`, `planner.support_inner_search`).

D/1006's dead strike in miniature: in D, over D (D-F#-A), then C#-E-G, then B minor, the walking part (two quarters a
half bar) is forced A3 -> C#4, and two steps from C#4 reach A3, C#4, E4 -- none in B minor. Bach's walking part skips a
third inside its chord (911/1 b5 F3-A-flat3, 910/1 b22 B3-G#3), so C#4 E4 | D4 plays it. Each rule ships the input it
must refuse.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

import planner.support_inner as support_inner
import realizer.support_walk_skips as walk_skips
from common.domain_support import Strike
from common.testing.dto_builders import a_slot
from planner.support_inner import InnerRequest, walk
from planner.support_inner_search import plan_inner
from playability.playability_body_reach import body_reach
from playability.playability_hand_reach import ReachBody
from realizer.line_steps import pos_sounding
from register.skeleton import key_pos_midi

_H = Fraction(1, 2)
_Q = Fraction(1, 4)
_BODY = ReachBody(name="keyboard", voices=(0, 1, 2, 3), reach=body_reach(instrument="harpsichord", hand_span=12))
_I = dict(local_key="D", numeral="I", root_pc=2, chord_pcs=frozenset({2, 6, 9}))
_VII = dict(local_key="D", numeral="vii", function="D", root_pc=1, chord_pcs=frozenset({1, 4, 7}))
_VI = dict(local_key="D", numeral="vi", root_pc=11, chord_pcs=frozenset({11, 2, 6}))


def _request(*slots: dict, bass: tuple[int, ...], durations: tuple[Fraction, ...]) -> InnerRequest:
    onsets = [sum(durations[:i], Fraction(0)) for i in range(len(durations))]
    strikes = tuple(Strike(onset=o, duration=d, bass=b, members=()) for o, d, b in zip(onsets, durations, bass))
    return InnerRequest(strikes=strikes, slots=tuple(a_slot(start=o, end=o + d, **s)
                                                     for o, d, s in zip(onsets, durations, slots)),
                        following=None, parts=(1, 2), homes=(68, 60), bass_part=3, value=_Q, runner_gap=3,
                        bar=Fraction(1), key="D", body=_BODY, metre=(4, 4), witness="W")


_DEAD = _request(_I, _VII, _VI, bass=(50, 49, 47), durations=(_H, _H, Fraction(1)))


def check_a_walk_reaches_by_steps_only_heads_of_its_parity() -> None:
    """MUST-REJECT without the skip: two quarters from C#4 cannot reach D4 by steps (one step away, two moves)."""
    assert walk(_DEAD, k=1, head=61, nxt=62, below=49, above=68, before=()) is None


def check_the_skip_is_a_third_between_two_tones_of_the_chord() -> None:
    """With the skip: C#4 -> E4 (a third inside C#-E-G) -> D4 by step, and the skip's unit is in the price."""
    got = walk(_DEAD, k=1, head=61, nxt=62, below=49, above=68, before=(), skip=True)
    assert got is not None and [p for _o, _d, p in got[0]] == [61, 64] and got[1] >= 1


def check_a_skip_onto_a_non_chord_tone_is_refused() -> None:
    """MUST-REJECT: C#4 to B3 in two quarters needs a skip to or from A3 or D4, neither in C#-E-G."""
    assert walk(_DEAD, k=1, head=61, nxt=59, below=49, above=68, before=(), skip=True) is None


def check_a_walk_skips_at_most_once() -> None:
    """One skip a slot: every path `skip_paths` offers has exactly one move that is not a step."""
    pm = key_pos_midi(key="D")
    slot = _DEAD.slots[1]
    start, target = pos_sounding(pm=pm, slot=slot, midi=61), pos_sounding(pm=pm, slot=_DEAD.slots[2], midi=62)
    paths = walk_skips.skip_paths(pm=pm, slot=slot, start=start, target=target, n=5)
    assert paths and all(sum(1 for a, b in zip(p, p[1:]) if abs(b - a) != 1) == 1 for p in paths)


def check_a_support_that_plans_by_steps_takes_no_skip() -> None:
    """D-F#-A to B minor: a step walk exists, and the walking part only ever steps -- the skip is the last preference."""
    lines = plan_inner(_request(_I, _VI, bass=(50, 47), durations=(Fraction(1), Fraction(1))))
    walker = [p for _o, _d, p in lines[-1].notes]
    pm = key_pos_midi(key="D")
    positions = [pos_sounding(pm=pm, slot=a_slot(**_I), midi=p) for p in walker]
    assert all(abs(b - a) <= 1 for a, b in zip(positions, positions[1:]))


def check_the_dead_strike_plans_only_with_the_skip(monkeypatch: pytest.MonkeyPatch) -> None:
    """The miniature plans, its walking part skipping a third; with the skip taken away it is refused, as D/1006 was."""
    walker = [p for _o, _d, p in plan_inner(_DEAD)[-1].notes]
    assert any(abs(b - a) in (3, 4) for a, b in zip(walker, walker[1:])), f"no third in the walk {walker}"
    monkeypatch.setattr(walk_skips, "skip_paths", lambda **_kw: [])
    monkeypatch.setattr(support_inner, "skip_paths", lambda **_kw: [])
    with pytest.raises(AssertionError, match="no inner parts"):
        plan_inner(_DEAD)
