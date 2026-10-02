"""The ONE dispatch of a device_schedule piece's owner schedule by its texture preset's TENURE LAW (stage KB3.2:
output/nvoice_parts/kb3/design.md; nvoice_parts.md S4.2): `period_pair` (keyboard N=2, the carrier swap,
`planner.device_schedule_owner.plan_owner_schedule`) or `rotation` (a new formation, the longest-waiting part at the
Form's events, `planner.spun_rotation_owner.plan_rotation_schedule`). The Form (`DeviceScheduleModel.build_spans`) and
the plan mirror (`tools/nvoice_plan_blocks.device_blocks`) both call it, so the schedule a census re-derives is the
one the piece was built with.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

from common.constants_texture import TENURE_LAW_PERIOD_PAIR, TENURE_LAW_ROTATION
from common.domain_formation import Formation
from common.domain_owner_schedule import OwnerSchedule
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from planner.device_schedule_owner import plan_owner_schedule
from planner.owner_clock import OwnerParts
from planner.spun_rotation_owner import plan_rotation_schedule
from tracer import Tracer


def plan_spun_owners(
    *, law: str, blocks: Sequence[tuple[int, int, str]], devices: Mapping[str, DeviceRecipe], contract: str,
    total_bars: int, migration: tuple[int, int] | None, corun: tuple[int, int] | None, seed: int,
    formation: Formation, parts: OwnerParts, solo_part: int, principal_of: Callable[[int], int], tracer: Tracer,
) -> OwnerSchedule:
    """The owner schedule under *law* (module docstring); a law the device_schedule Form does not run is refused."""
    if law == TENURE_LAW_ROTATION:
        return plan_rotation_schedule(
            blocks=blocks, devices=devices, contract=contract, migration=migration, corun=corun, formation=formation,
            first_lead=parts.rotation[0], seed=seed, principal_of=principal_of, tracer=tracer)
    assert law == TENURE_LAW_PERIOD_PAIR, (
        f"the device_schedule Form runs {TENURE_LAW_PERIOD_PAIR!r} or {TENURE_LAW_ROTATION!r}, not {law!r}; the "
        f"texture preset's clock names a law no owner schedule here plans")
    return plan_owner_schedule(
        blocks=blocks, devices=devices, contract=contract, total_bars=total_bars, migration=migration, seed=seed,
        corun=corun, principal_of=principal_of, parts=parts, solo_part=solo_part)
