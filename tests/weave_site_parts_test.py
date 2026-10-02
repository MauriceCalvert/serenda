# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Each converted weave site reads the parts' ORDER, never an index (the parts core's W,
docs/Tier3_Design/nvoice_parts.md S10.6 items 142 and 147).

The pure `WeaveParts` rules are `weave_parts_test.py`'s; here each SITE that reads them runs on a
complex built past the resolver -- Example A with only its `parts` replaced, its register dicts kept --
on an order that is not part order, where the index read and the order read disagree. A revert of any
site to the index read fails here:

- `weave_stretto.stretto_notes`: which subject bounds the dwell lane from above (the lead, when the
  order puts it above the follower), and the dwell-between assert;
- `weave_episode._outer_parts`: the top and bottom parts the sequence model seats in;
- `weave_march.march_notes`: the weaving pair beside the support, top first by the order;
- `weaver_episode.march_candidates`: each tessitura role of the support preference mapped onto the
  part that takes it in the order.

Must-reject (E007): a stretto whose dwell part is not between its lead and follower in the ORDER,
though it is between them by index (0 < 1 < 2): the index rule admitted it.
"""
from dataclasses import replace
from fractions import Fraction
from typing import Any

import pytest

from weave import weave_march, weave_stretto, weaver_episode
from weave.weave_complex import WeaveComplex, example_a
from weave.weave_episode import _outer_parts, sequence_models
from weave.weave_march import march_notes
from weave.weave_note import Placed
from weave.weave_parts import WeaveParts
from weave.weave_place import realize_line
from weave.weave_stretto import stretto_notes
from weave.weave_support import load_support_shares, support_order
from weave.weaver_episode import march_candidates

# Part 1 lowest: part 0 on top, part 2 in the middle.
_ORDERED: WeaveComplex = replace(example_a(), parts=WeaveParts(order=(0, 2, 1), first=0, foundation=1))
# Bottom first: part 2 on top, part 0 at the bottom.
_BOTTOM_FIRST_ORDER: tuple[int, ...] = (2, 1, 0)
_BOTTOM_FIRST: WeaveComplex = replace(
    example_a(), parts=WeaveParts(order=_BOTTOM_FIRST_ORDER, first=0, foundation=2))


def check_a_stretto_dwell_between_by_index_but_not_by_order_is_rejected() -> None:
    # Part 1 is between lead 2 and follower 0 by index; the order (0, 2, 1) puts it under both.
    with pytest.raises(AssertionError, match="in the vertical order"):
        stretto_notes(cx=_ORDERED, delta=Fraction(1, 2), lead_voice=2, follow_voice=0, dwell_voice=1,
                      level=0, onset=Fraction(0), prov="st")


def check_the_stretto_lane_is_bounded_above_by_the_part_the_order_puts_on_top(
        monkeypatch: pytest.MonkeyPatch) -> None:
    firsts: dict[int, int] = {}
    bounds: list[tuple[int, int]] = []

    def realize(**kwargs: Any) -> list[Placed]:
        notes: list[Placed] = realize_line(**kwargs)
        firsts[kwargs["voice"]] = notes[0].pitch
        return notes

    def lane(*, upper: int, lower: int, **_: Any) -> tuple[int, int]:
        bounds.append((upper, lower))
        return 1, 0   # empty (low > high): no dwell, so the call returns None

    monkeypatch.setattr(weave_stretto, "realize_line", realize)
    monkeypatch.setattr(weave_stretto, "dwell_lane", lane)
    assert stretto_notes(cx=_BOTTOM_FIRST, delta=Fraction(1, 2), lead_voice=2, follow_voice=0,
                         dwell_voice=1, level=0, onset=Fraction(0), prov="st") is None
    assert firsts[2] != firsts[0], firsts   # the fixture is live: the two readings name different notes
    assert bounds == [(firsts[2], firsts[0])], (bounds, firsts)   # the lead (part 2) is on top


def check_the_sequence_model_seats_in_the_order_s_outer_parts() -> None:
    assert _outer_parts(_BOTTOM_FIRST) == (2, 0)
    assert _outer_parts(_ORDERED) == (0, 1)


def check_the_march_weaves_the_other_two_parts_top_first_by_the_order(
        monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[int, int, int]] = []

    def copy(*, roles: tuple[int, ...], **_: Any) -> None:
        seen.append(roles)   # and refuse the copy (None), so the walk offers the next part

    monkeypatch.setattr(weave_march, "copy_notes", copy)
    model = next(m for m in sequence_models(example_a(), copies=3) if m[2] == -1)
    # One copy offering part 1, then part 0: every offer refuses, so the copy walks both.
    assert march_notes(cx=_ORDERED, model=model, orders=(((1,), (0,)),), onset=Fraction(0), prov="m",
                       last={}) is None
    # Part 1 supports: (0, 2), as by index. Part 0 supports: (2, 1) -- the index read says (1, 2).
    assert [r[:2] for r in seen] == [(0, 2), (2, 1)], seen


def check_the_march_maps_each_support_role_onto_its_part_in_the_order(
        monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[tuple[tuple[int, ...], ...], ...]] = []

    def march(*, orders: tuple[tuple[tuple[int, ...], ...], ...], **_: Any) -> None:
        seen.append(orders)   # and refuse the march (None), so the walk offers every model

    monkeypatch.setattr(weaver_episode, "_MODEL_MEMO", {})
    monkeypatch.setattr(weaver_episode, "march_notes", march)
    assert list(march_candidates(cx=_BOTTOM_FIRST, onset=Fraction(0), copies=3, direction=-1,
                                 seed=0, used=frozenset(), last={})) == []
    shares = load_support_shares()
    ranked = tuple(support_order(shares=shares, index=c) for c in range(3))   # onset 0: copy c is step c
    expected = tuple(tuple((_BOTTOM_FIRST_ORDER[r],) for r in roles) for roles in ranked)
    assert expected != tuple(tuple((r,) for r in roles) for roles in ranked), (
        "the fixture is dead: the order maps no role off its own index")
    assert seen, "no march was offered, so no support order was read"
    assert all(orders == expected for orders in seen), (seen, expected)
