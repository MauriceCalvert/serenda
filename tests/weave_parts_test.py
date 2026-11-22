"""`weave.weave_parts`: the weave's parts, resolved from the formation (docs/Tier3_Design/nvoice_parts.md S10.6
items 141-142, 147; the parts core's W).

Must-pass: the resolver on the shipped consorts the weave scores (wind_trio on trio_3, flute_harpsichord on
obbligato_1) gives the dense parts, each expected value written by hand from the formation files; on harpsichord3
(keyboard_3_rh) with its foundation moved onto the MIDDLE part (`tests.formed_scoring.with_foundation`; the loader
refuses it) the resolver names part 1 the foundation, where a "last part" read would give part 2, while the vertical
order stays part order. The pure rules (`above`, `between`, `others`, `tessitura`) are proven to read the ORDER on a
`WeaveParts` whose order runs bottom part first, where every old index rule gives the opposite answer; the Example
complexes carry their parts as data.

Must-reject (E007): a scoring with no formation; a formation whose body order contradicts its part order
(`with_bodies_reversed` on obbligato_1, whose keyboard body seats two parts: refused naming T1); a `WeaveParts` with
fewer than two parts, a repeated part, an order that is not a tuple, a first part or foundation outside the order, a
first part that is the foundation; a relation naming one part twice or a part outside the order; `tessitura()` on a
weave that is not three parts; a complex whose parts are not its voices.
"""
from dataclasses import replace

import pytest

from common.testing.scoring_builders import a_consort_scoring, a_lines_scoring
from tests.formed_scoring import with_bodies_reversed, with_foundation
from weave.weave_complex import example_a, example_b, example_c
from weave.weave_parts import TESSITURA_ROLES, TESSITURA_ROLES_4, WeaveParts, tessitura_roles, weave_parts

_DENSE_TRIO: WeaveParts = WeaveParts(order=(0, 1, 2), first=0, foundation=2)
# The bottom part first: part 2 on top, part 0 at the bottom (a past-the-resolver fixture).
_BOTTOM_FIRST: WeaveParts = WeaveParts(order=(2, 1, 0), first=0, foundation=2)


@pytest.mark.parametrize(("consort", "formation"), [("wind_trio", "trio_3"), ("flute_harpsichord", "obbligato_1")])
def check_the_resolver_gives_the_dense_parts_on_the_woven_consorts(consort: str, formation: str) -> None:
    """Three parts in part order, the first part 0 and the foundation the last part (both files list it last)."""
    scoring = a_consort_scoring(consort=consort)
    assert scoring.formation is not None and scoring.formation.name == formation, scoring.formation
    assert weave_parts(scoring) == _DENSE_TRIO, weave_parts(scoring)


def check_the_resolver_names_the_foundation_not_the_last_part() -> None:
    """keyboard_3_rh with the middle part made the foundation: foundation 1 (a last-part read gives 2), the order
    still part order (its one body declares [upper, middle, lower])."""
    scoring = a_consort_scoring(consort="harpsichord", voice_count=3, layout="three_fixed")
    assert scoring.formation is not None and scoring.formation.name == "keyboard_3_rh", scoring.formation
    moved = replace(scoring, formation=with_foundation(scoring.formation, part=1))
    parts = weave_parts(moved)
    assert parts.foundation == 1, parts
    assert parts.order == (0, 1, 2) and parts.first == 0, parts


def check_the_examples_state_their_parts_as_data() -> None:
    assert example_a().parts == _DENSE_TRIO
    assert example_b().parts == WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)
    assert example_c().parts == _DENSE_TRIO


def check_the_rules_read_the_order_not_the_index() -> None:
    """On the bottom-first order every rule gives the opposite of the old index rule (a lower index above)."""
    assert _BOTTOM_FIRST.above(2, 0) and not _BOTTOM_FIRST.above(0, 2)
    assert _BOTTOM_FIRST.above(1, 0) and _BOTTOM_FIRST.above(2, 1)
    assert _BOTTOM_FIRST.between(0, 2) == (1,) and _BOTTOM_FIRST.between(2, 0) == (1,)
    assert _BOTTOM_FIRST.between(1, 0) == ()
    assert _BOTTOM_FIRST.others(1) == (2, 0) and _BOTTOM_FIRST.others(2) == (1, 0)
    assert _BOTTOM_FIRST.tessitura() == (2, 1, 0)


def check_the_rules_on_the_dense_parts() -> None:
    assert _DENSE_TRIO.above(0, 2) and not _DENSE_TRIO.above(2, 0)
    assert _DENSE_TRIO.between(2, 0) == (1,) and _DENSE_TRIO.between(0, 1) == ()
    assert _DENSE_TRIO.others(1) == (0, 2)
    assert _DENSE_TRIO.tessitura() == (0, 1, 2)
    four = WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)
    assert four.between(3, 0) == (1, 2) and four.others(0) == (1, 2, 3)


def check_the_tessitura_roles_run_top_to_bottom() -> None:
    assert TESSITURA_ROLES == ("treble", "inner", "bass")


# --- must-reject ------------------------------------------------------------------------------------------------

def check_a_scoring_without_a_formation_is_refused() -> None:
    scoring = a_lines_scoring(stems=("flute_concert", "recorder_bass", "bassoon"))
    assert scoring.formation is None
    with pytest.raises(AssertionError, match="carries none; score the piece from its formation binding"):
        weave_parts(scoring)


def check_a_body_order_contradicting_part_order_is_refused_naming_t1() -> None:
    """obbligato_1's keyboard [rh, lh] read [lh, rh]: the right hand (part 1) precedes the left (part 2) in part
    order, but its body now seats it below (trio_3's one-part bodies would be left unchanged)."""
    scoring = a_consort_scoring(consort="flute_harpsichord")
    assert scoring.formation is not None and scoring.formation.name == "obbligato_1", scoring.formation
    reversed_bodies = replace(scoring, formation=with_bodies_reversed(scoring.formation))
    with pytest.raises(AssertionError, match="part order is T1's"):
        weave_parts(reversed_bodies)


@pytest.mark.parametrize(("order", "first", "foundation", "match"), [
    ((0,), 0, 0, "two or more part indices"),
    ([0, 1, 2], 0, 2, "a tuple of two or more"),
    ((0, 1, 1), 0, 1, "repeats a part"),
    ((0, 1, 2), 3, 2, "must be parts of the vertical order"),
    ((0, 1, 2), 0, 5, "must be parts of the vertical order"),
    ((0, 1, 2), 1, 1, "are both part 1"),
])
def check_malformed_parts_are_refused(order: tuple[int, ...], first: int, foundation: int, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        WeaveParts(order=order, first=first, foundation=foundation)


def check_a_relation_naming_one_part_twice_is_refused() -> None:
    with pytest.raises(AssertionError, match="part 1 named twice"):
        _DENSE_TRIO.above(1, 1)
    with pytest.raises(AssertionError, match="part 2 named twice"):
        _DENSE_TRIO.between(2, 2)


def check_a_part_outside_the_order_is_refused() -> None:
    with pytest.raises(AssertionError, match="part 3 is not one of the weave's parts"):
        _DENSE_TRIO.above(0, 3)
    with pytest.raises(AssertionError, match="part 5 is not one of the weave's parts"):
        _DENSE_TRIO.between(5, 0)
    with pytest.raises(AssertionError, match="part 4 is not one of the weave's parts"):
        _DENSE_TRIO.others(4)


@pytest.mark.parametrize("order", [(0, 1), (0, 1, 2, 3, 4)])
def check_tessitura_is_refused_off_the_mined_part_counts(order: tuple[int, ...]) -> None:
    parts = WeaveParts(order=order, first=0, foundation=order[-1])
    with pytest.raises(AssertionError, match="no mined role for every part"):
        parts.tessitura()


def check_a_four_part_weave_reads_the_four_mined_roles() -> None:
    parts = WeaveParts(order=(3, 0, 1, 2), first=3, foundation=2)
    assert parts.tessitura() == (3, 0, 1, 2)
    assert tessitura_roles(4) == TESSITURA_ROLES_4 == ("soprano", "alto", "tenor", "bass")
    assert tessitura_roles(3) == TESSITURA_ROLES


def check_a_complex_whose_parts_are_not_its_voices_is_refused() -> None:
    with pytest.raises(AssertionError, match="must be its voices"):
        replace(example_a(), parts=WeaveParts(order=(0, 1, 3), first=0, foundation=3))
