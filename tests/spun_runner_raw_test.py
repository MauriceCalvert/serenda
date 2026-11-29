"""planner.spun_runner_raw: planned statements' raw notes (stage M1c; figure_memory.md S3.1 "Geometry").

- Planned anchors equal to today's rotation rebuild today's raw figure BYTE FOR BYTE on every whole state window of a
  real plan (the one builder, `realizer.spun_bar.bar_raw_figure`, design A2 S2): the carry's geometry is today's.
- Must-reject: anchors and starts of different lengths, or no statement.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))
from nvoice_plan_read import plan_read  # noqa: E402

from common.testing.spun_plans import genres_on  # noqa: E402
from composition_model.device_schedule_model import DeviceScheduleModel  # noqa: E402
from planner.spun_runner_geometry import rotation, seat  # noqa: E402
from planner.spun_runner_plan import runner_windows  # noqa: E402
from planner.spun_runner_raw import node_raw  # noqa: E402
from realizer.spun_bar import bar_raw_figure, entry_opening  # noqa: E402

_SEED: int = 7


@pytest.fixture(scope="module")
def parts() -> dict:
    genre = genres_on(DeviceScheduleModel.name)[0]
    read = plan_read(genre, _SEED, None)
    assert read.refusal is None, read.refusal
    plan, brief = read.plan, read.brief
    return runner_windows(figurations=plan.figurations, grid=plan.harmonic_grid, scoring=read.scoring,
                          metre=brief.metre)


def _today_raw(rw, member: int) -> list:
    f = rw.frame
    return sorted(bar_raw_figure(
        spec=f.spec, cell=f.cell, fig_base=seat(rw, 0), up=f.up, down=f.down, fig_inst=f.fig_inst, bar=rw.bar,
        bar_start=rw.bar_start, bar_end=rw.bar_end, metre=f.metre, pos_midi=f.pos_midi, slot=rw.windows[rw.w].slot,
        opening_offset=member))


def check_today_s_rotation_as_planned_anchors_rebuilds_today_s_raw_figure(parts: dict) -> None:
    checked = 0
    for rws in parts.values():
        for rw in rws:
            if rw.frame.spec.spun_develop is not None or not rw.whole or not rw.starts:
                continue
            member = entry_opening(runner_is_foundation=rw.frame.runner_is_foundation, opens_on_root=False,
                                   member=None)
            rot = rotation(rw, 0, member)
            planned = node_raw(bar_rws=(rw,), w=0, shift=0, starts=rw.starts,
                               anchors=tuple(rot[s % len(rot)] for s in range(len(rw.starts))))
            assert list(planned) == _today_raw(rw, member), (rw.bar, rw.part)
            checked += 1
    assert checked, "the plan held no whole state window: the check would be vacuous"


def check_a_ragged_or_empty_anchor_list_is_refused(parts: dict) -> None:
    rw = next(rw for rws in parts.values() for rw in rws if rw.starts and rw.frame.spec.spun_develop is None)
    with pytest.raises(AssertionError, match="one planned anchor each"):
        node_raw(bar_rws=(rw,), w=0, shift=0, starts=rw.starts[:1], anchors=(1, 2))
    with pytest.raises(AssertionError, match="one planned anchor each"):
        node_raw(bar_rws=(rw,), w=0, shift=0, starts=(), anchors=())
