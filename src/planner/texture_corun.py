"""The CO-RUN's texture stamp (stage A3b, `output/nvoice_parts/a3b/design.md` S2.3): the spans of a realised swell
panel become the co-run, before the texture plan seats them (`planner.texture_plan`, stamp 5).

Every span of the panel's turn (the owner held, cause `swell`; `planner.device_schedule_owner`) is re-stamped:
- its family `FIGURE_FAMILY_CORUN` (the texture copies it; its principal row is a RUNNER's), its peer grammar None;
- its relief bars the pace's C bars, where the figure walks -- each asserted statable by the relief stamp's own
  predicate (`relief_schedule.relieved_bar_statable`, an L030 naming the bar otherwise);
and the turn's `CoRunMaterial` is handed to the texture plan: the member, the PACE (`swell_corun_pace.pace_of`), the
DIRECTION (`swell_corun.corun_direction`, off the register trajectory's planned runner seats of the turn's first and
last bars, `BarSeat.chosen`) and the member's second shape (`SwellMember.shape`, A3b.3).

Every earlier pass read the device's family, so no harmony moves and no stream re-rolls. Pure: no RNG.
The turn's C bars are known from the break plan alone (`planned_walk_bars`), so the harmonic grid is told them
first and its half-bar clock holds each on one chord: the relief predicate this stamp asserts then reads a bar
whose harmony the walk can attack.
"""
from __future__ import annotations

from dataclasses import replace

from common.constants_figuration import FIGURE_FAMILY_CORUN
from common.domain import FigurationSpec, HarmonicGrid
from common.domain_break_plan import BreakPlan
from common.domain_corun import CORUN_CORUNNER, CoRunMaterial
from planner.figure_register_trajectory import BarSeat
from planner.relief_schedule import relieved_bar_statable
from planner.swell_corun import corun_direction
from planner.swell_corun_grammar import SwellMember, load_swell_corun, swell_corun_path
from planner.swell_corun_pace import pace_of, walk_bars


def stamp_corun(*, spans: list[FigurationSpec], break_plan: BreakPlan, bar_seats: dict[int, BarSeat],
                grid: HarmonicGrid, metre: tuple[int, int],
                schedule_type: str) -> tuple[list[FigurationSpec], dict[int, CoRunMaterial]]:
    """(the spans, the co-run turn's spans re-stamped; each co-run span's material by its start bar) -- module
    docstring. A plan with no realised swell is returned unchanged with no material."""
    panel = break_plan.corun
    if panel is None:
        return spans, {}
    first, bars = panel
    turn = sorted((s for s in spans if first <= s.start_bar < first + bars), key=lambda s: s.start_bar)
    covered = [b for s in turn for b in range(s.start_bar, s.start_bar + s.bars)]
    assert covered == list(range(first, first + bars)) and all(s.elaborate and s.spun_cell == turn[0].spun_cell
                                                               for s in turn), (
        f"the co-run panel b{first}-{first + bars - 1} is not tiled exactly by elaborate spun spans of one cell "
        f"(spans at {[s.start_bar for s in turn]}): the swell's panel is one climax block (L030, design S2.3)")
    member, pace = _turn_pace(break_plan=break_plan, schedule_type=schedule_type)
    span_of = {b: s for s in turn for b in range(s.start_bar, s.start_bar + s.bars)}
    relief, _walk = walk_bars(pace=pace, first_bar=first, statable=lambda bar: relieved_bar_statable(
        span=span_of[bar], bar=bar, grid=grid, metre=metre))
    material = CoRunMaterial(
        member=member.work, pace=pace, shape=member.shape,
        direction=corun_direction(member=member, seat_first=bar_seats[first].chosen,
                                  seat_last=bar_seats[first + bars - 1].chosen))
    stamped = {s.start_bar: replace(s, figure_family=FIGURE_FAMILY_CORUN, peer_grammar=None, relief_bars=frozenset(
        b for b in relief if s.start_bar <= b < s.start_bar + s.bars)) for s in turn}
    return [stamped.get(s.start_bar, s) for s in spans], {bar: material for bar in stamped}


def planned_walk_bars(*, break_plan: BreakPlan, schedule_type: str) -> frozenset[int]:
    """The bars a realised co-run's FIGURE walks -- its pace's C bars -- from the break plan alone, before any span
    or grid exists (the harmonic grid's half-bar clock holds them); empty with no realised swell."""
    panel = break_plan.corun
    if panel is None:
        return frozenset()
    _member, pace = _turn_pace(break_plan=break_plan, schedule_type=schedule_type)
    return frozenset(panel[0] + i for i, c in enumerate(pace) if c == CORUN_CORUNNER)


def _turn_pace(*, break_plan: BreakPlan, schedule_type: str) -> tuple[SwellMember, tuple[str, ...]]:
    """The realised panel's swell member and its pace over the panel (`swell_corun_pace.pace_of`)."""
    panel = break_plan.corun
    assert panel is not None, "a co-run pace is read only for a realised swell panel (BreakPlan.corun)"
    member = load_swell_corun(swell_corun_path(schedule_type=schedule_type)).member(break_plan.member)
    return member, pace_of(sequence=member.bar_classes, bars=panel[1])
