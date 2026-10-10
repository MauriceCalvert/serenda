"""The capriccio's support with inner parts under his 2026-10-07 rulings (docs/Tier3_Design/toccata.md S6e, S6f):
the parts' roles (common.section_parts), the support's cost
(realizer.support_cost) and the inner parts' costs and walk (planner.support_inner). Each rule ships the input it
must refuse or price."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest


from common.domain_scoring import Scoring
from common.domain_support import InnerLine, Strike
from common.formation_load import load_formation
from common.section_parts import section_parts
from common.testing.dto_builders import a_instrument, a_slot
from planner.support_inner import InnerRequest, head_cost, walk
from planner.support_reserve import reserve
from playability.playability_body_reach import body_reach
from playability.playability_hand_reach import ReachBody
from realizer.support_cost import support_cost

_W = Fraction(1)
_H = Fraction(1, 2)
_BODY = ReachBody(name="keyboard", voices=(0, 1, 2, 3), reach=body_reach(instrument="harpsichord", hand_span=12))
_I = dict(local_key="D", numeral="I", root_pc=2, chord_pcs=frozenset({2, 6, 9}))
_V = dict(local_key="Dm", numeral="V", function="D", root_pc=9, chord_pcs=frozenset({9, 1, 4}),
          raised_natural_pcs=frozenset({0}))


def check_the_roles_come_from_the_formation() -> None:
    four = Scoring(assignments={i: a_instrument() for i in range(4)}, formation=load_formation("keyboard_4_hands"))
    roles = section_parts(scoring=four)
    assert (roles.lead, roles.inner, roles.foundation) == (0, (1, 2), 3) and roles.outer == (0, 3)
    two = Scoring(assignments={i: a_instrument() for i in range(2)}, formation=load_formation("keyboard_2"))
    assert section_parts(scoring=two).inner == ()


def check_a_scoring_without_a_formation_is_refused() -> None:
    with pytest.raises(AssertionError, match="formation"):
        section_parts(scoring=Scoring(assignments={0: a_instrument(), 1: a_instrument()}))


def _lines(*parts: list[tuple[Fraction, Fraction, int]]) -> dict[int, list[tuple[Fraction, Fraction, int]]]:
    return dict(enumerate(parts))


def check_parallels_are_a_cost_never_a_refusal() -> None:
    """Parallel fifths between two parts (D4/G3 -> E4/A3) cost; they are never refused."""
    fifths = _lines([(Fraction(0), _H, 62), (_H, _H, 64)], [(Fraction(0), _H, 55), (_H, _H, 57)])
    contrary = _lines([(Fraction(0), _H, 62), (_H, _H, 64)], [(Fraction(0), _H, 55), (_H, _H, 52)])
    assert support_cost(fifths, body=_BODY, metre=(4, 4)) >= 1
    assert support_cost(contrary, body=_BODY, metre=(4, 4)) == 0


_Q = Fraction(1, 4)


def check_a_struck_second_neither_part_resolves_fails_hard_once_decided() -> None:
    """toccata.md S6s.9 (capriccio Gm/1005 b16): tenor E-flat3 and bass D3 struck together, the bass re-struck, the tenor
    leaping a tritone -- an ERROR kind, refused; the same clash with the tenor stepping to D3 or F3 is priced; and at
    the lines' frontier (no next note yet) it is undecided, never refused."""
    bass = [(Fraction(0), _Q, 50), (_Q, _Q, 50)]
    leaps = _lines([(Fraction(0), _Q, 51), (_Q, _Q, 57)], bass)
    steps = _lines([(Fraction(0), _Q, 51), (_Q, _Q, 53)], bass)
    frontier = _lines([(Fraction(0), _Q, 51)], [(Fraction(0), _Q, 50)])
    assert support_cost(leaps, body=_BODY, metre=(4, 4)) is None
    assert support_cost(leaps, body=_BODY, metre=(4, 4), since=_Q) is None      # decided at the strike that adds it
    assert support_cost(steps, body=_BODY, metre=(4, 4)) is not None
    assert support_cost(frontier, body=_BODY, metre=(4, 4)) is not None


def check_a_moment_the_hands_cannot_hold_fails_hard() -> None:
    """Five notes spread over four octaves cannot be held by two hands of span 12: refused, not priced."""
    wide = _lines([(Fraction(0), _W, 36)], [(Fraction(0), _W, 52)], [(Fraction(0), _W, 64)], [(Fraction(0), _W, 76)])
    assert support_cost(wide, body=_BODY, metre=(4, 4)) is None
    near = _lines([(Fraction(0), _W, 50)], [(Fraction(0), _W, 57)], [(Fraction(0), _W, 66)])
    assert support_cost(near, body=_BODY, metre=(4, 4)) == 0
    assert support_cost(near, body=_BODY, metre=(4, 4), held_with=[(Fraction(0), _W, 88)]) is None, (
        "the runner's floor note is part of the reach (S6f.1)")


def _request(*slots, bass: tuple[int, ...] = (50, 50)) -> InnerRequest:
    strikes = tuple(Strike(onset=i * _W, duration=_W, bass=b) for i, b in enumerate(bass))
    return InnerRequest(strikes=strikes, slots=tuple(a_slot(start=i * _W, end=(i + 1) * _W, **s)
                                                     for i, s in enumerate(slots)),
                        following=None, parts=(1, 2), homes=(66, 57), bass_part=3, value=Fraction(1, 8),
                        runner_gap=3, bar=_W, key="D", body=_BODY, metre=(4, 4), witness="W")


def check_the_runner_is_reserved_as_one_note_at_its_room() -> None:
    """toccata_implement.md S4n (G/1006's refusal): the runner sounds one note at a time, so the hands reserve ONE note,
    the higher of its floor and its room above the alto. Over F#2, tenor A3 and alto C4, the right hand holds A3 and C4
    and runs up to G4 (span 10, three keys): playable. REJECT: the floor and the room held as two keys (four in the right
    hand), and a room past the hand's span."""
    r = replace(_request(_I, _I), runner_room=7)
    assert reserve(r, [(60, 57), (62, 57)]) == [(Fraction(0), _W, 67), (_W, _W, 69)]
    assert reserve(replace(r, runner_room=0), [(60, 57)]) == [(Fraction(0), _W, 63)], "no room: the floor alone"
    support = _lines([(Fraction(0), _W, 42)], [(Fraction(0), _W, 57)], [(Fraction(0), _W, 60)])
    assert support_cost(support, body=_BODY, metre=(4, 4), held_with=reserve(r, [(60, 57)])) is not None
    assert support_cost(support, body=_BODY, metre=(4, 4), held_with=[(Fraction(0), _W, 62), (Fraction(0), _W, 67)]) \
        is None, "the floor and the room as two keys: four in the right hand"
    assert support_cost(support, body=_BODY, metre=(4, 4), held_with=reserve(replace(r, runner_room=12), [(60, 57)])) \
        is None, "a room past the hand's span"


def check_the_runner_reserve_reaches_the_tones_its_heads_need() -> None:
    """toccata_implement.md S4n.1 (Gm/1005's approach): a runner head differs from the two before it, so a strike of
    h heads needs min(h, 3) triad tones above the floor. Over D F# A with the alto on D4 (floor F4): one head needs
    F#4, so the room (A4) stands; four need D5. REJECT: tenor B-flat3 in the right hand under four heads -- B-flat3 to
    D5 is past the span -- where one head lets it pass."""
    r = replace(_request(_I, _I), runner_room=7, runner_heads=(1, 4))
    assert reserve(r, [(62, 58), (62, 58)]) == [(Fraction(0), _W, 69), (_W, _W, 74)]
    support = _lines([(Fraction(0), _W, 43)], [(Fraction(0), _W, 62)], [(Fraction(0), _W, 58)])
    one, four = (reserve(replace(r, runner_heads=(h,)), [(62, 58)]) for h in (1, 4))
    assert support_cost(support, body=_BODY, metre=(4, 4), held_with=one) is not None
    assert support_cost(support, body=_BODY, metre=(4, 4), held_with=four) is None, "two tones cannot carry four heads"


def check_a_complete_triad_in_order_costs_nothing() -> None:
    assert head_cost(_request(_I, _I), k=0, h=(66, 57), prev=None) == 0       # F#4 over A3 over D3


def check_crossing_a_missing_third_and_a_holding_leap_each_cost_one() -> None:
    r = _request(_I, _I)
    assert head_cost(r, k=0, h=(57, 62), prev=None) == 2, "alto under tenor (a crossing), no F# (the third missing)"
    assert head_cost(r, k=1, h=(78, 57), prev=(66, 57)) == 1, "the alto leaps an octave (F#4-F#5): beyond a fourth"
    assert head_cost(r, k=1, h=(69, 54), prev=(66, 57)) == 0, "a third is no leap; the tenor walks (never priced here)"


def check_a_head_under_the_bass_costs_a_unit_a_beat() -> None:
    """A tenor under the bass for a whole-bar strike is heard as the bass for four beats: four units (S6f.6)."""
    r = _request(_I, _I)
    assert head_cost(r, k=0, h=(66, 45), prev=None) == 4 + 0, "A2 under the D3 bass for a 4/4 bar"


def check_the_raised_third_over_v_costs_in_an_inner_part() -> None:
    """V in D minor: C# is the runner's -- an inner part may take it, at a cost."""
    r = _request(_V, _V, bass=(45, 45))
    assert head_cost(r, k=0, h=(61, 52), prev=None) == 1
    assert head_cost(r, k=0, h=(64, 57), prev=None) == 0, "no third required where it is raised"


def check_a_walk_never_restates_its_previous_slot() -> None:
    """The walking part over two slots: refused only where every path restates the slot before (a literal repeat)."""
    r = _request(_I, _I)
    first = walk(r, k=0, head=57, nxt=57, below=43, above=66, before=())
    assert first is not None and len(first[0]) == 8
    again = walk(r, k=0, head=57, nxt=57, below=43, above=66, before=tuple(p for _o, _d, p in first[0]))
    assert again is not None and again[0] != first[0]


def check_a_walk_passes_no_note_within_a_step_of_the_bass() -> None:
    """S6qq, Bob on C/1000 b4-7, Am/1206 b5, Cm/1210 b8: the tenor's scale ran under the bass (6/4 chords on the
    downbeats). Over a D3 bass every passing note lies above E3; a walk that must pass E3 to reach its next head has
    no path."""
    r = _request(_I, _I)
    clear = walk(r, k=0, head=57, nxt=54, below=50, above=66, before=())
    assert clear is not None and all(p > 52 for _o, _d, p in clear[0][1:]), "A3 into F#3: every passing note over E3"
    assert walk(r, k=0, head=54, nxt=50, below=50, above=66, before=()) is None, "F#3 into D3 must pass E3: refused"


def check_an_inner_line_refuses_overlapping_notes() -> None:
    with pytest.raises(AssertionError, match="overlap"):
        InnerLine(part=1, notes=((Fraction(0), _W, 60), (_H, _H, 62)))
