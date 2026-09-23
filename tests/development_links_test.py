"""The trade-link population in SUBJECT LENGTHS, rendered at the piece's own subject (W1 layout
settle, fact 6).

The link depends on the subject's length, so the population is `(gap - subject) / subject` and a
piece renders it as `int(v * entry_bars + 1/2)`, keeping only what reaches the renderable floor. A
value under the floor is left out, never raised to it, and a work with no renderable value is not a
blend member. The fixtures are authored, or read from the committed `entry_spacing.yaml` through
the loader the engine reads -- nothing is extracted from a composed piece (E008).
"""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import MIN_EPISODE_BARS
from planner.development_links import LinkDraw, draw_links, load_link_populations, next_link

# Fact 6's two named works are facts of Bach's two-part inventions, so these fixtures name that
# corpus SLICE (not a roster genre, M010).
_INVENTIONS: str = "inventions"
_BWV_777: str = "BWV 777"
_BWV_785: str = "BWV 785"
# Enough seeds that every work able to blend is sampled: 3 of 9 or 10 candidates per draw, so a
# candidate missed by all forty has odds under one in a million. The seeds are fixed, so the
# result is deterministic, and the control fixture shows they DO reach BWV 785 where it renders.
_SEEDS: range = range(40)
_FIXTURE_SLICE: str = "fixture"
# Authored, each value chosen for what it proves. W1: a 1-bar subject whose links are 3 and 2
# bars (3 and 2 SL). W2: a 2-bar subject whose one link is 6 bars -- 3 SL, so 3 bars at a 1-bar
# subject and 6 at a 2-bar one. W3: a 1-bar subject whose one link is 1 SL, which renders 1 bar
# at a 1-bar subject (under the floor: W3 is then NOT a member) and 2 at a 2-bar one.
_AUTHORED: str = """\
population: {population_ruling: exact}
per_work:
  W1: {metre: [4, 4], subject_whole_notes: "1", exact: {gaps_bars: ["4", "3", "1"]}}
  W2: {metre: [4, 4], subject_whole_notes: "2", exact: {gaps_bars: ["8"]}}
  W3: {metre: [4, 4], subject_whole_notes: "1", exact: {gaps_bars: ["2"]}}
"""


def _authored(*, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the loader's mined root at an authored slice."""
    (tmp_path / _FIXTURE_SLICE).mkdir()
    (tmp_path / _FIXTURE_SLICE / "entry_spacing.yaml").write_text(_AUTHORED, encoding="utf-8")
    monkeypatch.setattr("planner.development_links._MINED", tmp_path)


def _draws(*, entry_bars: int, slice_name: str = _INVENTIONS) -> list[LinkDraw]:
    return [
        draw_links(slice_name=slice_name, rng=random.Random(seed), entry_bars=entry_bars,
                   floor=MIN_EPISODE_BARS)
        for seed in _SEEDS]


def check_the_population_is_in_subject_lengths() -> None:
    """BWV 777's 12- and 14-bar links are 3 and 3.5 lengths of its 4-bar subject."""
    assert load_link_populations(slice_name=_INVENTIONS)[_BWV_777] == (Fraction(3), Fraction(7, 2))


def check_a_one_bar_subject_renders_bwv_777_as_three_and_four_bars() -> None:
    """Drawn in bars they were 12 and 14 subject lengths at a 1-bar subject; rendered, 3 and 4."""
    blended = [d for d in _draws(entry_bars=1) if _BWV_777 in d.members]
    assert blended, f"no seed of {len(_SEEDS)} blended {_BWV_777}: it is a candidate at 1 bar"
    for draw in blended:
        assert draw.populations[draw.members.index(_BWV_777)] == (3, 4), draw


def check_bwv_785_is_no_member_at_a_one_or_two_bar_subject() -> None:
    """Its one link is 18/31 of its subject: 1 bar at either subject, under the floor. It is left
    out of the candidates, never blended with its link raised to the floor."""
    for entry_bars in (1, 2):
        members = {work for draw in _draws(entry_bars=entry_bars) for work in draw.members}
        assert _BWV_785 not in members, f"{_BWV_785} blended at a {entry_bars}-bar subject"


def check_bwv_785_becomes_a_member_where_its_link_renders() -> None:
    """The control that makes the fixture above falsifiable: at a 4-bar subject 18/31 SL renders
    2 bars, at the floor, so the same sampling DOES reach it."""
    members = {work for draw in _draws(entry_bars=4) for work in draw.members}
    assert _BWV_785 in members, f"{_BWV_785} never blended at a 4-bar subject"


def check_every_rendered_value_reaches_the_floor() -> None:
    for entry_bars in (1, 2):
        for draw in _draws(entry_bars=entry_bars):
            assert all(v >= MIN_EPISODE_BARS for p in draw.populations for v in p), draw


def check_a_link_is_drawn_from_its_members_rendered_values() -> None:
    for seed in _SEEDS:
        rng = random.Random(seed)
        draw = draw_links(
            slice_name=_INVENTIONS, rng=rng, entry_bars=1, floor=MIN_EPISODE_BARS)
        link = next_link(draw=draw, rng=rng, floor=MIN_EPISODE_BARS)
        assert any(link in p for p in draw.populations), (link, draw)


def check_an_authored_slice_renders_at_the_subject(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """At a 2-bar subject all three authored works render: W2's 3 SL is 6 bars, W3's 1 SL is 2."""
    _authored(tmp_path=tmp_path, monkeypatch=monkeypatch)
    draw = draw_links(
        slice_name=_FIXTURE_SLICE, rng=random.Random(0), entry_bars=2, floor=MIN_EPISODE_BARS)
    assert dict(zip(draw.members, draw.populations)) == {"W1": (6, 4), "W2": (6,), "W3": (2,)}


def check_a_work_whose_links_fall_under_the_floor_is_left_out(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUST REJECT. At a 1-bar subject W3's one link renders 1 bar: W3 is not a member, so only two
    works can blend and the three-work hull refuses -- where `max(floor, ...)` would have blended
    W3 with a 2-bar link it does not have."""
    _authored(tmp_path=tmp_path, monkeypatch=monkeypatch)
    with pytest.raises(AssertionError, match="never a clamped link"):
        draw_links(slice_name=_FIXTURE_SLICE, rng=random.Random(0), entry_bars=1,
                   floor=MIN_EPISODE_BARS)


def check_next_link_refuses_a_value_under_the_floor() -> None:
    """MUST REJECT: the removed clamp. A population holding a value under the floor was not built
    by `draw_links`; its link is refused, never raised to the floor (L021)."""
    draw = LinkDraw(members=("fixture",), weights=(1.0,), populations=((MIN_EPISODE_BARS - 1,),))
    with pytest.raises(AssertionError, match="never a link raised to the floor"):
        next_link(draw=draw, rng=random.Random(0), floor=MIN_EPISODE_BARS)


def check_a_member_with_no_population_is_refused() -> None:
    """MUST REJECT: a work with no renderable value is not a member."""
    with pytest.raises(AssertionError, match="empty population"):
        LinkDraw(members=("a", "b"), weights=(0.5, 0.5), populations=((3,), ()))
