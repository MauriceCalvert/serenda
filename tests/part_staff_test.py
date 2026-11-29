"""The staff a part's body seats it on (docs/Tier3_Design/nvoice_parts.md S9.1 S90; S10.6 item 90; the parts core's K9a).

A body that DECLARES `staff_of` seats each part on its declared staff (2026-10-07, R18's {S, A} / {T, B} at
keyboard_4_hands). Otherwise, where a grand staff's register cannot say (a median exactly on the split, a voice that
only rests), the body's first part goes upper and every other part lower. It replaced the scoring's rank preference.
The fixtures built past the loader reverse a body's order, so the test proves the rule reads `BodySpec.order`, not
the part index. Must-rejects: a scoring with no formation, a voice the formation has no part for, and a partial
`staff_of` built past the loader.
"""
from dataclasses import replace

import pytest

from common.formation_load import load_formation
from common.testing.dto_builders import a_scoring
from output.part_staff import declared_staff, part_staff
from tests.formed_scoring import formed, with_bodies_reversed, with_staff_of_undeclared


def check_a_bodys_first_part_is_upper_and_every_other_part_lower() -> None:
    scoring = formed(a_scoring(), formation="keyboard_2")
    assert [part_staff(scoring=scoring, voice=v) for v in (0, 1)] == [1, 2]


def check_three_parts_on_one_body_put_two_on_the_lower_staff() -> None:
    three = replace(a_scoring(), formation=load_formation("keyboard_3_rh"))
    assert [part_staff(scoring=three, voice=v) for v in (0, 1, 2)] == [1, 2, 2]


def check_the_staff_follows_the_bodys_order_not_the_part_index() -> None:
    scoring = replace(a_scoring(), formation=with_bodies_reversed(load_formation("keyboard_2")))
    assert [part_staff(scoring=scoring, voice=v) for v in (0, 1)] == [2, 1]


def check_each_body_seats_its_own_first_part() -> None:
    """obbligato_1: the solo is its own body's first part, and so is the keyboard's right hand."""
    scoring = replace(a_scoring(), formation=load_formation("obbligato_1"))
    assert [part_staff(scoring=scoring, voice=v) for v in (0, 1, 2)] == [1, 1, 2]


def check_a_scoring_with_no_formation_is_refused() -> None:
    with pytest.raises(AssertionError, match="carries none"):
        part_staff(scoring=a_scoring(), voice=0)


def check_a_voice_with_no_part_is_refused() -> None:
    with pytest.raises(AssertionError, match="there is no voice 2"):
        part_staff(scoring=formed(a_scoring(), formation="keyboard_2"), voice=2)


def check_a_body_declaring_staff_of_seats_each_part_on_its_declared_staff() -> None:
    """keyboard_4_hands declares R18's {S, A} / {T, B}: the alto is upper although it is not the body's first part
    (by order alone it would be lower)."""
    hands = replace(a_scoring(), formation=load_formation("keyboard_4_hands"))
    assert [declared_staff(scoring=hands, voice=v) for v in range(4)] == [1, 1, 2, 2]
    assert [part_staff(scoring=hands, voice=v) for v in range(4)] == [1, 1, 2, 2]


def check_a_body_declaring_no_staff_of_declares_no_home() -> None:
    scoring = replace(a_scoring(), formation=with_staff_of_undeclared(load_formation("keyboard_4_rh")))
    assert [declared_staff(scoring=scoring, voice=v) for v in range(4)] == [None] * 4


def check_a_partial_staff_of_built_past_the_loader_is_refused() -> None:
    """The loader refuses a partial `staff_of`; a formation built past it is refused where it is read."""
    hands = load_formation("keyboard_4_hands")
    partial = replace(hands, bodies=tuple(replace(b, staff_of=b.staff_of[:2]) for b in hands.bodies))
    with pytest.raises(AssertionError, match="declares no staff for part 'tenor'"):
        declared_staff(scoring=replace(a_scoring(), formation=partial), voice=2)
