"""The ONE dispatch of a device_schedule piece's owner schedule by its texture preset's TENURE LAW (nvoice_parts.md
S4.2): `period_pair` (keyboard N=2, the carrier swap, `planner.device_schedule_owner.plan_owner_schedule`), the one law
the Form runs. (KB3.2's `rotation` for a new formation went with KB3: KB3 was ruled WONTFIX 2026-10-06 and its dark code
deleted 2026-10-07 (survey_2026-10-07_constraints S4).) The Form (`DeviceScheduleModel.build_spans`) and
the plan mirror (`tools/research/nvoice_plan_blocks.device_blocks`) both call it, so the schedule a census re-derives is the
one the piece was built with.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

from common.constants_texture import TENURE_LAW_PERIOD_PAIR
from common.domain_owner_schedule import OwnerSchedule
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from planner.device_schedule_owner import plan_owner_schedule
from planner.owner_clock import OwnerParts


def plan_spun_owners(
    *, law: str, blocks: Sequence[tuple[int, int, str]], devices: Mapping[str, DeviceRecipe], contract: str,
    total_bars: int, migration: tuple[int, int] | None, corun: tuple[int, int] | None, seed: int,
    parts: OwnerParts, solo_part: int, principal_of: Callable[[int], int],
) -> OwnerSchedule:
    """The owner schedule under *law* (module docstring); a law the device_schedule Form does not run is refused."""
    assert law == TENURE_LAW_PERIOD_PAIR, (
        f"the device_schedule Form runs {TENURE_LAW_PERIOD_PAIR!r}, not {law!r}; the texture preset's clock names a "
        f"law no owner schedule here plans")
    return plan_owner_schedule(
        blocks=blocks, devices=devices, contract=contract, total_bars=total_bars, migration=migration, seed=seed,
        corun=corun, principal_of=principal_of, parts=parts, solo_part=solo_part)
