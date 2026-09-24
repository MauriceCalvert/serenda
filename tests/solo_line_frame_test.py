"""The frame DRAW and its trace (`docs/Tier3_Design/violin_prelude.md` S11.6, S11.12).

A draw is key-free and memoized: one seed and mode give one frame, every time. It draws only what its mode's
pools offer (minor never leaves late), its sections are the rules' in the Q11 order with their bars, and its
one trace line states everything a pre-registration reads -- the timing and the head's length -- so the
seeds 1000-1039 are swept into the trace here. The placement's own plan states its walk conditioning: the
guard covers every fall bar but each passage's first, and only the departure may carry applied dominants.
"""
from __future__ import annotations

import typing
from dataclasses import replace

import pytest

from common.domain import FrameDraw, FrameWalkView, WalkPlan
from composition_model.solo_line_frame import drawn_frame, frame_draw
from composition_model.solo_line_frame_trace import draw_line, placed_lines
from tests.solo_line_frame_fixtures import SEEDS, SLICE, combination_draw, place

_ORDER = ("head", "statement", "home", "M1", "M2", "approach", "summit", "arrival", "return", "final")


def check_a_draw_is_memoized_and_key_free() -> None:
    first = drawn_frame(slice_name=SLICE, seed=1000, mode="major")
    assert drawn_frame(slice_name=SLICE, seed=1000, mode="major") is first
    assert frame_draw(slice_name=SLICE, seed=1000, mode="major", metre=first.metre, timing=first.timing,
                      head=first.head) == first


@pytest.mark.parametrize("mode", ["major", "minor"])
def check_the_sweep_draws_only_the_pools_and_states_them_in_the_trace(mode: str) -> None:
    lines = []
    for seed in SEEDS:
        draw = drawn_frame(slice_name=SLICE, seed=seed, mode=mode)
        line = draw_line(draw=draw)
        assert (draw.metre, draw.head) in {((3, 4), 1), ((3, 4), 2)}
        assert draw.timing in (("early", "late") if mode == "major" else ("early",))
        assert f"seed {seed} {mode}, 3/4, timing {draw.timing}, head {draw.head};" in line and line.endswith(
            f"; {draw.bars} bars")
        lines.append(line)
    assert len(set(lines)) == len(lines)


@pytest.mark.parametrize("timing, head, bars", [("early", 1, 22), ("early", 2, 24), ("late", 1, 27),
                                                ("late", 2, 29)])
def check_the_sections_are_the_q11_order_with_their_bars(timing: str, head: int, bars: int) -> None:
    draw = combination_draw("major", timing, head)
    assert [role for role, _b in draw.roles] == [r for r in _ORDER if timing == "late" or r != "home"]
    lengths = dict(draw.roles)
    assert (lengths["head"], lengths["return"], lengths["statement"], lengths["M1"], lengths["M2"],
            lengths["approach"], lengths["summit"], lengths["arrival"], lengths["final"]) == (
        head, head, 5, 3, 5, 3, 1, 2, 1)
    assert draw.bars == bars


def check_a_malformed_draw_refuses() -> None:
    draw = combination_draw("major", "early", 1)
    with pytest.raises(AssertionError, match="mode is one of"):
        replace(draw, mode="dorian")
    with pytest.raises(AssertionError, match="names each section once"):
        replace(draw, roles=draw.roles + (draw.roles[0],))
    with pytest.raises(AssertionError, match="a frame is drawn in a mode among"):
        drawn_frame(slice_name=SLICE, seed=1000, mode="dorian")


def check_the_plan_states_its_walk_conditioning() -> None:
    draw: FrameDraw = combination_draw("major", "late", 2)
    plan = place(draw=draw, home_key="G")
    spans = {p.name: (p.first_bar, p.last_bar) for p in plan.walk.phases}
    falls = [p for p in plan.passages if p.figure == "fall"]
    assert [p.role for p in falls] == ["statement", "M1", "approach", "arrival"]
    assert plan.walk.guarded == frozenset(b for p in falls for b in range(p.first_bar + 1, p.last_bar + 1))
    assert plan.walk.plain == frozenset(range(1, plan.walk.bars + 1)) - set(range(spans["M1"][0], spans["M1"][1] + 1))
    assert set(plan.walk.admits) == {b for p in plan.passages for b in range(p.first_bar, p.last_bar + 1)}
    block = plan.walk.pedals[plan.walk.block]
    assert (block.degree, block.first_bar, block.last_bar) == ("V", spans["approach"][0], spans["summit"][0])
    assert [r.degree for r in plan.walk.regions] == ["I", "I", "V", "I"]
    assert [r.key for r in plan.walk.regions] == ["G", "G", "D", "G"]


def check_the_placement_lines_state_the_plan() -> None:
    plan = place(draw=combination_draw("minor", "early", 2), home_key="Bm")
    lines = placed_lines(plan=plan)
    assert lines[0].endswith("in Bm, T B3 D F#4 apex D6; candidate #1 (0 skipped on an empty bar)")
    assert lines[1] == "L1 Frame keys: i Bm bars 1-7 | III D bars 8-15 | i Bm bars 16-24"
    assert "M2 bars 11-15 pin open A4, walker below F#4 E4 D4 C#4 B3" in lines[3]


def check_the_frame_walk_view_carries_every_walk_plan_field_with_its_type() -> None:
    """The walk reads a frame through `FrameWalkView`, so it must satisfy `WalkPlan` field for field."""
    fields = typing.get_type_hints(FrameWalkView)
    members = [name for name, value in vars(WalkPlan).items() if isinstance(value, property)]
    assert len(members) == 11
    for name in members:
        assert name in fields, f"FrameWalkView has no {name}, so it does not satisfy WalkPlan"
        assert typing.get_type_hints(getattr(WalkPlan, name).fget)["return"] == fields[name], name
