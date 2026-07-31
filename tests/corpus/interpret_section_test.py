"""Falsifiable tests for the Tier-2 rhetorical phase map (T4 `tSection`, E007).

The load-bearing check is the last one: bars in this corpus are FILE-ABSOLUTE, so a movement cut
from a combined source runs 137..180 and a thirds-split over 1..max_bar would place its exordium
inside a different movement. The retired code did exactly that, and the rows it wrote were
well-formed -- only the numbers were wrong, which is why it needs a test rather than a comment.
"""
from __future__ import annotations

import pytest

from corpus.tools.canonical.interpret_section import sections


def check_two_key_areas_give_exordium_and_conclusion() -> None:
    found = sections([(1, 4, "C major"), (5, 8, "G major")], 1, 8)
    assert [s.phase for s in found] == ["exordium", "conclusion"]
    assert (found[0].bar_lo, found[0].bar_hi) == (1, 4)
    assert (found[-1].bar_lo, found[-1].bar_hi) == (5, 8)


def check_a_single_key_area_splits_in_thirds() -> None:
    found = sections([(1, 9, "C major")], 1, 9)
    assert [s.phase for s in found] == ["exordium", "body", "conclusion"]
    assert [(s.bar_lo, s.bar_hi) for s in found] == [(1, 3), (4, 6), (7, 9)]


def check_the_thirds_split_uses_the_movements_own_bars() -> None:
    """The file-absolute bar check. A movement spanning 137..145 must be split inside 137..145 --
    a section starting at bar 1 describes another movement entirely."""
    found = sections([(137, 145, "C major")], 137, 145)
    assert [(s.bar_lo, s.bar_hi) for s in found] == [(137, 139), (140, 142), (143, 145)]
    assert found[0].bar_lo == 137, "the exordium fell outside the movement's own bars"


def check_same_key_runs_coalesce() -> None:
    # granular flicker G,G at the start coalesces so the exordium is not a 1-bar sliver.
    found = sections([(1, 1, "G major"), (2, 2, "G major"), (3, 6, "D major"),
                      (7, 9, "G major")], 1, 9)
    assert found[0].phase == "exordium" and found[0].bar_hi == 2
    assert found[-1].phase == "conclusion" and found[-1].bar_lo == 7


def check_a_two_bar_movement_is_one_body() -> None:
    found = sections([], 5, 6)
    assert [(s.phase, s.bar_lo, s.bar_hi) for s in found] == [("body", 5, 6)]


def check_an_inverted_bar_range_is_rejected() -> None:
    """REJECT: a range whose ends are the wrong way round. Both come from the notes themselves,
    so an inversion means the caller computed them separately and one is not this movement's."""
    with pytest.raises(AssertionError, match="is inverted"):
        sections([(1, 4, "C major")], 9, 2)
