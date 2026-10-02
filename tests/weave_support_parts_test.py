"""The support side and the rest pass's grading read the PARTS' vertical order, never an index
(docs/Tier3_Design/nvoice_parts.md S10.6 items 142 and 147; the parts core's W).

`weave_dwell.support_side` (A19) places the supporting part against the weaving pair by
`WeaveParts.above`; `weave_rest_pass._graded` (S9.5) gives each part the cell-length target of the
tessitura role it takes in the vertical order (`WeaveParts.tessitura`), the bottom part first. On the
dense parts every shipped weave carries (part 0 on top, the foundation last) both equal the old index
reads; on an order that is not ascending they must NOT, which is what proves each reads the order.
The targets are read from the rest pass's own role table, never transcribed (E008).

Must-pass: the dense cases (the index rule's answers, the grading 2, 1, 0 with the bass, inner and
treble targets); the bottom-first order (2, 1, 0), where part 0 is the BOTTOM part: its hold under the
pair (1, 2) is BELOW it (the index rule said above) and the grading takes part 0 FIRST with the bass
target; the order (0, 2, 1), where part 1 is the lowest: under the pair (0, 2) (the index rule said
between), and graded first with the bass target.

Must-reject (E007, one broken rule each): a support that is also weaving; a support that is not one
of the parts; the grading of a two-part weave (no grammar names its tessitura roles).

Four parts (the N=4 fold): the top part takes the treble target, the bottom the bass, BOTH inner parts the inner
(the stated principle in `weave_rest_pass._MINED_ROLE_OF`), the bottom part graded first, on any order.
"""
from fractions import Fraction

import pytest

from weave import weave_rest_pass
from weave.weave_dwell import support_side
from weave.weave_parts import TESSITURA_ROLES, WeaveParts

_DENSE: WeaveParts = WeaveParts(order=(0, 1, 2), first=0, foundation=2)
_BOTTOM_FIRST: WeaveParts = WeaveParts(order=(2, 1, 0), first=0, foundation=2)
_INNER_LOWEST: WeaveParts = WeaveParts(order=(0, 2, 1), first=0, foundation=1)


def _target(role: str) -> Fraction:
    """The role's mined cell-length median as the rest pass's own table and beat state it, on the
    quarter-beat grid, in whole notes."""
    return Fraction(round(weave_rest_pass._TARGET_BEATS[role] * 4), 4) * weave_rest_pass._BEAT


# --- the support side (positive + REJECT) --------------------------------------------------------

def check_the_support_side_on_part_ordered_parts() -> None:
    assert support_side(support=0, weave_voices=(1, 2), parts=_DENSE) == "above"
    assert support_side(support=1, weave_voices=(0, 2), parts=_DENSE) == "between"
    assert support_side(support=2, weave_voices=(0, 1), parts=_DENSE) == "below"


def check_the_support_side_reads_the_parts_order() -> None:
    # Bottom-first: part 0 is the bottom part, so its hold sits UNDER the pair the index rule put it over.
    assert support_side(support=0, weave_voices=(1, 2), parts=_BOTTOM_FIRST) == "below"
    assert support_side(support=1, weave_voices=(0, 2), parts=_BOTTOM_FIRST) == "between"
    assert support_side(support=2, weave_voices=(0, 1), parts=_BOTTOM_FIRST) == "above"
    # Part 1 lowest: the index rule says BETWEEN (0 < 1 < 2); the order puts it under both.
    assert support_side(support=1, weave_voices=(0, 2), parts=_INNER_LOWEST) == "below"
    assert support_side(support=2, weave_voices=(0, 1), parts=_INNER_LOWEST) == "between"


def check_a_support_that_is_not_a_lone_part_is_refused() -> None:
    with pytest.raises(AssertionError, match="cannot also be weaving"):
        support_side(support=1, weave_voices=(1, 2), parts=_DENSE)
    with pytest.raises(AssertionError, match="is not one of the weave's parts"):   # WeaveParts.above
        support_side(support=3, weave_voices=(0, 1), parts=_DENSE)


# --- the rest pass's grading (positive + REJECT) -------------------------------------------------

def check_every_role_has_its_own_target() -> None:
    # The fixture is live: were two roles' targets equal, a part could take the wrong one unseen.
    assert len({_target(role) for role in TESSITURA_ROLES}) == len(TESSITURA_ROLES)
    assert _target("bass") < min(_target("inner"), _target("treble"))   # register-graded, bass shortest


def check_the_dense_grading_takes_the_bottom_part_first_with_its_role_s_target() -> None:
    assert weave_rest_pass._graded(_DENSE) == (
        (2, _target("bass")), (1, _target("inner")), (0, _target("treble")))


def check_a_bottom_first_order_grades_part_0_first_with_the_bass_target() -> None:
    graded = weave_rest_pass._graded(_BOTTOM_FIRST)
    assert graded[0] == (0, _target("bass")), graded
    assert graded == ((0, _target("bass")), (1, _target("inner")), (2, _target("treble")))


def check_the_lowest_part_takes_the_bass_target_wherever_its_index_lies() -> None:
    assert weave_rest_pass._graded(_INNER_LOWEST) == (
        (1, _target("bass")), (2, _target("inner")), (0, _target("treble")))


def check_the_grading_of_a_two_part_weave_is_refused() -> None:
    with pytest.raises(AssertionError, match="tessitura"):
        weave_rest_pass._graded(WeaveParts(order=(0, 1), first=0, foundation=1))


def check_a_four_part_weave_grades_both_inner_parts_with_the_inner_target() -> None:
    assert weave_rest_pass._graded(WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)) == (
        (3, _target("bass")), (2, _target("inner")), (1, _target("inner")), (0, _target("treble")))
    assert weave_rest_pass._graded(WeaveParts(order=(2, 0, 3, 1), first=2, foundation=1)) == (
        (1, _target("bass")), (3, _target("inner")), (0, _target("inner")), (2, _target("treble")))
