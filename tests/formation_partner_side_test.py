"""`Formation.partner_side`: the side a partner sits on relative to a runner (docs/Tier3_Design/nvoice_parts.md S4.5,
S5.2; the parts core's K5, S10.6 item 53).

The rule: within one body, the body's DECLARED order (L004: the part it lists first sits above); across bodies, the
formation's part order -- the interim until K7's home windows decide a distinct pair by geometry (and `free`, T1,
which nothing returns yet). Pinned as a must-pass table over shipped formation files, each side written by hand from
the file's body orders; the two halves of the rule are told apart on formations whose one body's order is REVERSED
(a mutation of a shipped file): the within-body sides follow the body, the across-body sides keep the part order.

Must-reject (E007): a runner that is its own partner, and a runner or partner outside the formation's parts.
"""
import re
from dataclasses import replace

import pytest

from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.domain_formation import Formation
from common.formation_load import load_formation

_A, _B = SIDE_ABOVE, SIDE_BELOW

# (formation, runner, partner) -> the partner's side, written by hand from the file's bodies.
_SIDES: list[tuple[str, int, int, str]] = [
    ("keyboard_2", 0, 1, _B),       # one body [upper, lower]: the lower hand is below the upper
    ("keyboard_2", 1, 0, _A),
    ("duo_2", 0, 1, _B),            # two bodies: the part order (line_1 before line_2)
    ("duo_2", 1, 0, _A),
    ("keyboard_3_rh", 0, 2, _B),    # one body [upper, middle, lower]
    ("keyboard_3_rh", 2, 0, _A),
    ("keyboard_3_rh", 1, 2, _B),
    ("keyboard_3_rh", 1, 0, _A),
    ("obbligato_1", 1, 2, _B),      # the keyboard body [rh, lh]
    ("obbligato_1", 0, 1, _B),      # across bodies: the solo (part 0) before the right hand
    ("obbligato_1", 2, 0, _A),
]


@pytest.mark.parametrize("name, runner, partner, side", _SIDES)
def check_a_shipped_formation_gives_each_pair_its_side(name: str, runner: int, partner: int, side: str) -> None:
    assert load_formation(name).partner_side(runner, partner) == side


@pytest.mark.parametrize("name", ["keyboard_2", "duo_2", "keyboard_3_rh", "keyboard_4_rh", "trio_3", "obbligato_1",
                                  "one_player_2"])
def check_the_side_is_antisymmetric(name: str) -> None:
    """Every ordered pair of distinct parts: the partner is above the runner exactly when the runner is below it."""
    formation = load_formation(name)
    parts = range(len(formation.parts))
    for runner in parts:
        for partner in (p for p in parts if p != runner):
            assert {formation.partner_side(runner, partner), formation.partner_side(partner, runner)} == {_A, _B}, (
                name, runner, partner)


def _reversed_body(formation: Formation, body: str) -> Formation:
    """*formation* with body *body*'s declared order reversed, every other fact kept."""
    return replace(formation, bodies=tuple(replace(b, order=tuple(reversed(b.order))) if b.name == body else b
                                           for b in formation.bodies))


def check_within_a_body_the_bodys_order_decides_not_the_part_order() -> None:
    """keyboard_2 with its body order reversed ([lower, upper]): part 1 now sits ABOVE part 0 -- a side read off the
    part index would still call it below."""
    formation = _reversed_body(load_formation("keyboard_2"), "keyboard")
    assert (formation.partner_side(0, 1), formation.partner_side(1, 0)) == (_A, _B)


def check_across_bodies_the_part_order_decides_whatever_a_body_declares() -> None:
    """obbligato_1 with its keyboard's order reversed ([lh, rh]): the within-body pair turns (rh is now below lh), and
    the across-body pairs keep the part order -- the solo (part 0) stays above both hands."""
    formation = _reversed_body(load_formation("obbligato_1"), "keyboard")
    assert formation.partner_side(1, 2) == _A
    assert [formation.partner_side(0, p) for p in (1, 2)] == [_B, _B]
    assert [formation.partner_side(p, 0) for p in (1, 2)] == [_A, _A]


@pytest.mark.parametrize("part", [0, 1])
def check_a_runner_is_no_partner_of_itself(part: int) -> None:
    with pytest.raises(AssertionError, match=re.escape(
            f"formation 'keyboard_2': no side between runner {part} and partner {part}")):
        load_formation("keyboard_2").partner_side(part, part)


@pytest.mark.parametrize("runner, partner", [(0, 2), (2, 0), (-1, 0), (0, -1)])
def check_a_part_outside_the_formation_is_refused(runner: int, partner: int) -> None:
    with pytest.raises(AssertionError, match=re.escape(
            f"formation 'keyboard_2': no side between runner {runner} and partner {partner}")):
        load_formation("keyboard_2").partner_side(runner, partner)
