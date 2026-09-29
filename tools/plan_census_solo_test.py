"""tools/plan_census_solo: census item (iii) -- solo blocks, the voice each rests and the re-entry reach.

No compose: plans are hand-built (dto_builders) with the walk seats `attach_register_plan` would stamp and the
planned textures `plan_texture` would stamp -- a span whose START bar is named seats its principal T, as the planner
seats a span starting in a `solo` owner turn (S1.0 C7, C21), and its walk carries no lane, as the register plan
scripts a T walk no window (S1.4 B3) -- and the named and device bar sets are handed in, as `measure` hands in the
census's own re-walk (`named_solo_bars`) and the proved device blocks. A plan whose marks leave the named rule is
RECORDED. Falsifiers (E007): a spun neighbour bar with no walk seat, a solo bar whose resting voice carries a walk
lane, a solo span with no lane door, a block whose spans rest two different voices, a bar in no span and no
cadence, overlapping spans, a bar that is not 1-based and a duplicate summary row are each REFUSED; a named or built
solo bar whose walk the render does not rest is RECORDED, never asserted.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_solo as solo  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.domain import FormalPlan, GestureCell  # noqa: E402
from common.domain_lane import WindowLane  # noqa: E402
from common.voice_layout import from_scoring  # noqa: E402
from common.testing.dto_builders import (  # noqa: E402
    a_brief, a_cadence_spec, a_figuration_spec, a_plan, a_scoring, a_textured, a_variant)
from composition_model import get_model  # noqa: E402
from register.span_frame import span_roles  # noqa: E402

S, B = "soprano", "bass"
TOP, BASS = 0, 1   # a_scoring's layout: voice 0 is the top seat, voice 1 the bass
_PART_OF: dict[str, int] = {S: TOP, B: BASS}   # the lead PART each fixture role word names (K3)
CELL = GestureCell(intervals=(2, -1), durations=(Fraction(1, 8),) * 3)
TOTAL = 12         # body bars 1-10, the close's cadence 11-12
WT = (50, 52, 55, 57, 48, 60, 62, 72, 45, 47, 0, 0)   # the walk's DP seat per bar; the cadence has none
# (start, bars, lead_role, spun): solos at 3-4 (between soprano-led spans) and 9-10 (after a bass-led bar)
RUNS = ((1, 2, S, True), (3, 2, S, True), (5, 1, S, True), (6, 2, S, False), (8, 1, B, True), (9, 2, S, True))


def _plan(runs: tuple[tuple[int, int, str, bool], ...] = RUNS, targets: tuple[int, ...] = WT,
          marked: frozenset[int] = frozenset(), laned_tacet: frozenset[int] = frozenset()) -> FormalPlan:
    """The plan, each span whose START bar is in *marked* seating its principal T; *targets* are the walk's
    seats per bar, stamped as each SOUNDING spun span's walk-voice first-window lanes (a 0 seat leaves the bar
    unlaned) -- a marked span's walk is tacet and gets none (S1.4 B3), save the bars in *laned_tacet*, the
    register-plan defect the census refuses. Each span carries a texture shaped as the planner's (`a_textured`): a
    spun span a dialogue, an unspun one a pedal (a walk holder every bar)."""
    spans = [a_figuration_spec(start_bar=start, bars=bars, lead_part=_PART_OF[role], gait_variant=a_variant())
             for start, bars, role, _spun in runs]
    spans = [replace(f, spun_cell=CELL) if run[3] else f for f, run in zip(spans, runs)]
    layout = from_scoring(scoring=a_scoring())
    lanes: dict[int, dict[tuple[int, int], WindowLane]] = {}
    for f in spans:
        walk = span_roles(spec=f, layout=layout).walk_voice
        for bar in range(f.start_bar, f.start_bar + f.bars):
            tacet = f.start_bar in marked and bar not in laned_tacet
            if f.spun_cell is not None and not tacet and bar <= len(targets) and targets[bar - 1]:
                lanes.setdefault(walk, {})[(bar, 0)] = WindowLane(target=targets[bar - 1], lo=0, hi=127,
                                                                  derived=False)
    spans = [replace(f, gait_variant=replace(f.gait_variant, lanes=lanes)) for f in spans]
    return a_plan(genre="prelude", total_bars=TOTAL, entries=[], cadences=[a_cadence_spec(bar=TOTAL, bars=2)],
                  figurations=[a_textured(spec=f, scoring=a_scoring(), tacet=f.start_bar in marked) for f in spans])


def _row(*, named: set[int], device: set[int], seed: int = 1, plan: FormalPlan | None = None) -> dict[str, object]:
    """The row of *plan* -- by default the fixture plan marked by the *named* rule, as the planner marks it."""
    built = _plan(marked=frozenset(named)) if plan is None else plan
    row = solo.solo_row(plan=built, scoring=a_scoring(), named=named, device=device)
    return {"genre": "prelude", "seed": seed, "key": "C", "lead_role": S, **row}


def check_solo_bars_group_into_contiguous_blocks() -> None:
    assert solo.solo_blocks({9, 3, 4, 10, 12}) == [(3, 4), (9, 10), (12, 12)]
    assert solo.solo_blocks([]) == []
    with pytest.raises(AssertionError, match="1-based"):
        solo.solo_blocks({0, 1})


def check_the_reach_is_the_dropped_walk_seat_leap_across_the_solo() -> None:
    row = _row(named={3, 4, 9, 10}, device={3, 4, 9, 10})
    assert row["blocks"][0] == {
        "start": 3, "end": 4, "bars": 2, "dropped_voice": BASS,
        "seat_before": {"bar": 2, "voice": BASS, "midi": 52}, "before_reason": None,
        "seat_after": {"bar": 5, "voice": BASS, "midi": 48}, "after_reason": None,
        "reentry_reach": 4, "reentry_null": None}
    assert (row["solo_drawn"], row["solo_bars"], row["named_off_render"], row["device_off_render"]) == (True, 4, [], [])


def check_the_reach_is_null_beside_a_walk_in_the_other_voice_or_a_cadence() -> None:
    block = _row(named={3, 4, 9, 10}, device={3, 4, 9, 10})["blocks"][1]
    assert block["seat_before"] == {"bar": 8, "voice": TOP, "midi": 72}, "the bass-led bar walks in the top voice"
    assert (block["before_reason"], block["seat_after"], block["after_reason"]) == ("other_walk_voice", None, "cadence")
    assert (block["reentry_reach"], block["reentry_null"]) == (None, "before_other_walk_voice")


def check_the_reach_is_null_beside_a_pedal_and_at_the_piece_start() -> None:
    runs = ((1, 2, S, True), (3, 2, S, False), (5, 2, S, True), (7, 4, S, True))
    first, second = _row(plan=_plan(runs, marked=frozenset({1, 2, 5, 6})), named={1, 2, 5, 6}, device={1, 2, 5, 6})["blocks"]
    assert (first["before_reason"], first["after_reason"], first["reentry_null"]) == (
        "outside_piece", "pedal", "before_outside_piece")
    assert (second["before_reason"], second["after_reason"], second["reentry_null"]) == ("pedal", None, "before_pedal")
    assert second["seat_after"] == {"bar": 7, "voice": BASS, "midi": 62} and second["reentry_reach"] is None


def check_a_solo_bar_is_read_with_no_walk_lane() -> None:
    """S1.4 B3: a solo's walk is tacet, so the block reads no seat inside it -- none is stamped, and the row
    stands on the neighbours alone."""
    plan = _plan(marked=frozenset({3}))
    assert all((bar, 0) not in plan.figurations[1].gait_variant.lanes.get(BASS, {}) for bar in (3, 4))
    assert _row(plan=plan, named={3, 4}, device={3, 4})["blocks"][0]["reentry_reach"] == 4


def check_a_solo_bar_with_a_walk_lane_is_refused() -> None:
    """Must-reject: a lane on a T bar is the register plan scripting a tacet walk (S1.4 B3), never a seat to read."""
    with pytest.raises(AssertionError, match=r"bars 3-4 rests v1, yet bars \[4\] carry a walk lane"):
        _row(plan=_plan(marked=frozenset({3}), laned_tacet=frozenset({4})), named={3, 4}, device={3, 4})


def check_a_solo_span_with_no_lane_door_is_refused() -> None:
    """Must-reject: a T span carrying no lane door never reached `attach_register_plan`, so its lanes are unread,
    never taken for none."""
    plan = _plan(marked=frozenset({3}))
    doorless = replace(plan.figurations[1], gait_variant=replace(plan.figurations[1].gait_variant, lanes=None))
    plan = replace(plan, figurations=[plan.figurations[0], doorless, *plan.figurations[2:]])
    with pytest.raises(AssertionError, match=r"a span covering the solo block at bars 3-4 carries no planned "
                                             r"texture or no lane door"):
        _row(plan=plan, named={3, 4}, device={3, 4})


def check_a_spun_neighbour_with_no_walk_seat_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"bar 2 \(span at bar 1\) has no walk seat stamped"):
        _row(plan=_plan(targets=(50, 0) + WT[2:], marked=frozenset({3})), named={3, 4}, device={3, 4})


def check_a_block_whose_spans_rest_two_voices_is_refused() -> None:
    """Must-reject: the bass-led solo at bar 8 rests v0, the soprano-led one at 9-10 rests v1 -- one passage rests
    one voice (the one-voice assert over the covering spans' `tacet_voices`)."""
    with pytest.raises(AssertionError, match=r"bars 8-10 rests voices \[0, 1\]"):
        _row(named={8, 9, 10}, device={8, 9, 10})


def check_a_bar_in_no_span_and_no_cadence_is_refused() -> None:
    holed = ((1, 2, S, True), (3, 2, S, True), (6, 5, S, True))
    with pytest.raises(AssertionError, match="bar 5 lies in no figuration span and no cadence"):
        _row(plan=_plan(holed, marked=frozenset({3})), named={3, 4}, device={3, 4})


def check_overlapping_spans_are_refused() -> None:
    with pytest.raises(AssertionError, match="figuration spans overlap"):
        _row(plan=_plan(RUNS + ((10, 1, S, True),), marked=frozenset({3})), named={3, 4}, device={3, 4})


def check_a_plan_whose_marks_leave_the_named_rule_is_recorded() -> None:
    """The plan seats the b3-4 span's principal T where the rule names no solo: the render renders that span's
    runner alone, so bars 3-4 are heard alone and recorded against the named rule -- never asserted."""
    row = _row(plan=_plan(marked=frozenset({3})), named=set(), device=set())
    assert (row["solo_bars"], row["named_off_render"], row["device_off_render"]) == (2, [3, 4], [3, 4])


def check_a_span_with_no_planned_texture_is_refused() -> None:
    plan = _plan()
    bare = replace(plan, figurations=[replace(plan.figurations[0], texture=None), *plan.figurations[1:]])
    with pytest.raises(AssertionError, match="carries no planned texture"):
        _row(plan=bare, named=set(), device=set())


def check_a_named_or_built_bar_whose_walk_the_render_does_not_rest_is_recorded() -> None:
    widened = _row(named={9}, device={9, 10})
    assert (widened["solo_bars"], widened["named_off_render"], widened["device_off_render"]) == (2, [10], [])
    mid_span = _row(named={4}, device={3, 4})
    assert (mid_span["solo_bars"], mid_span["blocks"], mid_span["named_off_render"]) == (0, [], [4])
    assert mid_span["device_off_render"] == [3, 4] and mid_span["solo_drawn"]


def check_the_summary_keys_every_seed_and_records_every_disagreement() -> None:
    rows = [_row(named={3, 4, 9, 10}, device={3, 4, 9, 10}, seed=1), _row(named=set(), device=set(), seed=2),
            _row(named={9}, device={9, 10}, seed=3)]
    summary = solo.summarise(rows)
    assert summary["by_genre_seed"] == {"prelude": {1: {"solo_drawn": True, "solo_bars": 4},
                                                    2: {"solo_drawn": False, "solo_bars": 0},
                                                    3: {"solo_drawn": True, "solo_bars": 2}}}
    assert summary["per_genre"] == {"prelude": {
        "plans": 3, "solo_plans": 2, "incidence": 0.667, "solo_seeds": [1, 3], "lead_role": {S: 2}, "blocks": 3,
        "block_bars": [2, 2, 2], "reentry_reach": [4], "reentry_null": {"before_other_walk_voice": 2}}}
    assert summary["negative_results"] == [
        {"genre": "prelude", "seed": 3, "check": solo.CHECK_NAMED, "detail": "bars [10]"}]
    assert summary["definitions"] == {"reentry_reach": solo.REENTRY_REACH}


def check_a_duplicate_summary_row_is_refused() -> None:
    row = _row(named=set(), device=set())
    with pytest.raises(AssertionError, match="prelude seed 1 has two rows"):
        solo.summarise([row, row])


def check_measure_skips_every_plan_it_does_not_apply_to() -> None:
    def read(model: str, stage: str) -> PlanRead:
        return PlanRead(genre="fixture", seed=1, home_key=None, stage_reached=stage, refusal=None,
                        brief=a_brief(), scoring=a_scoring(), model=get_model(model), pair=None, plan=_plan(),
                        trace=())
    assert solo.measure(read("imitative", DONE)) == []
    assert solo.measure(read("device_schedule", "register")) == []
    assert [item.artefact for item in solo.ITEMS] == [solo.ARTEFACT]
