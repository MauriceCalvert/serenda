"""Falsifiable tests for T5 thematic detection (Tier 2, T5 / SPEC section 3, E007)."""
from __future__ import annotations

from corpus.tools.canonical.interpret_theme import Match, head_ivs, is_shapely, restatements


def check_head_ivs_takes_opening_intervals() -> None:
    assert head_ivs([2, 2, -1, 3, -4, 5, 6], [0] * 7) == [2, 2, -1, 3, -4]   # first HEAD=5
    assert head_ivs([2, 2], [0, 0]) is None                                   # too short


def check_an_interrupted_opening_has_no_head() -> None:
    """A head is a CONTIGUOUS figure. The retired version filtered the Nones out to reach the
    length, splicing a head across a line end; and a doubtful interval is not melodic, so a
    head containing one is not a head either. Both must refuse rather than assemble."""
    assert head_ivs([2, None, -1, 3, -4, 5], [0] * 6) is None
    assert head_ivs([2, 2, -1, 3, -4, 5], [0, 0, 1, 0, 0, 0]) is None


def check_exact_restatement_found() -> None:
    head = [2, -2, 1, -1, 2]
    out = restatements(head, "1:0", [2, -2, 1, -1, 2, None], [0.0, 1, 2, 3, 4, 5],
                       [0] * 6, False)
    assert out == [Match("1:0", 0.0, 5.0, "exact")]


def check_a_doubtful_window_is_not_a_restatement() -> None:
    """REJECT: an interval sequence that matches the head only because a harmonic interval was
    read as a melodic one."""
    head = [2, -2, 1, -1, 2]
    ivs, offs = [2, -2, 1, -1, 2, None], [0.0, 1, 2, 3, 4, 5]
    assert restatements(head, "1:0", ivs, offs, [0, 0, 1, 0, 0, 0], False) == []


def check_contour_gated_by_shapeliness() -> None:
    head = [2, 3, -1, -2, 1]                                            # up + down -> shapely
    assert is_shapely(head)
    ivs, offs = [1, 2, -3, -1, 4, None], [0.0, 1, 2, 3, 4, 5]           # same signs, new sizes
    assert restatements(head, "1:0", ivs, offs, [0] * 6, True) == [
        Match("1:0", 0.0, 5.0, "contour")]
    # reject: without allow_contour a non-exact contour match is NOT emitted.
    assert restatements(head, "1:0", ivs, offs, [0] * 6, False) == []


def check_bland_head_not_shapely() -> None:
    # reject: a bare ascending run has one direction only -> contour matching disallowed,
    # so it cannot flood the corpus with sign-only matches.
    assert not is_shapely([2, 2, 1, 2, 1])
    assert not is_shapely([-2, -1, -2, -1, -2])
