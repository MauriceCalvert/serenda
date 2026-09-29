"""The staff a part's body seats it on (docs/Tier3_Design/nvoice_parts.md S9.1 S90; S10.6 item 90; the parts core's K9a).

Where a grand staff's register cannot say (a median exactly on the split, a voice that only rests), the FORMATION
seats the part: with `staff_of` empty, the body's first part upper and every other part lower. It replaced the
scoring's rank preference. The fixtures built past the loader reverse a body's order, so the test proves the rule
reads `BodySpec.order`, not the part index. Must-rejects: a scoring with no formation, a voice the formation has no
part for, and a body declaring `staff_of` (R18's four-voice allocation, read from KB4).
"""
from dataclasses import replace

import pytest

from common.formation_load import load_formation
from common.testing.dto_builders import a_scoring
from output.part_staff import part_staff
from tests.formed_scoring import formed, with_bodies_reversed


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


def check_a_body_declaring_staff_of_is_refused() -> None:
    keyboard = load_formation("keyboard_2")
    declared = replace(keyboard, bodies=tuple(replace(b, staff_of=(("upper", 1), ("lower", 2)))
                                              for b in keyboard.bodies))
    with pytest.raises(AssertionError, match="declares staff_of"):
        part_staff(scoring=replace(a_scoring(), formation=declared), voice=0)
