"""Falsifiable tests for T5 thematic detection (spec T5 / S3, E007)."""
from __future__ import annotations

from analysis.interpret.theme import Match, head_ivs, is_shapely, restatements


def check_head_ivs_takes_opening_intervals() -> None:
    assert head_ivs([2, 2, -1, 3, -4, 5, 6]) == [2, 2, -1, 3, -4]     # first HEAD=5
    assert head_ivs([2, 2]) is None                                    # too short


def check_exact_restatement_found() -> None:
    head = [2, -2, 1, -1, 2]
    out = restatements(head, "S", [2, -2, 1, -1, 2, None], [0.0, 1, 2, 3, 4, 5], False)
    assert out == [Match("S", 0.0, 5.0, "exact")]


def check_contour_gated_by_shapeliness() -> None:
    head = [2, 3, -1, -2, 1]                                            # up + down -> shapely
    assert is_shapely(head)
    ivs, offs = [1, 2, -3, -1, 4, None], [0.0, 1, 2, 3, 4, 5]           # same signs, new sizes
    assert restatements(head, "S", ivs, offs, True) == [Match("S", 0.0, 5.0, "contour")]
    # reject: without allow_contour a non-exact contour match is NOT emitted.
    assert restatements(head, "S", ivs, offs, False) == []


def check_bland_head_not_shapely() -> None:
    # reject: a bare ascending run has one direction only -> contour matching disallowed,
    # so it cannot flood the corpus with sign-only matches.
    assert not is_shapely([2, 2, 1, 2, 1])
    assert not is_shapely([-2, -1, -2, -1, -2])
