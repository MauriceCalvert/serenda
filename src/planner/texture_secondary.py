"""The SECONDARY seat of a spun span at N>=3 (stage KB3.6a, `output/nvoice_parts/kb3/design_kb36a_kb33.md` revision
b): every part neither runner nor principal, its role drawn over {C, H} (`texture_secondary_roles`), its seat target
its drawn home (`texture_preset_load.texture_seat_targets`). Split from `planner.texture_plan` for M008.

A secondary is seated, never yet voiced: the render refuses a sounding one until fill 3 (KB3.8,
`realizer.span_render_loop`). A `solo` span seats it `(T, rest)`, as it seats the principal (S1.0 C7). Four parts seat
two secondaries, which KB4 draws: refused here by name.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from axis_draw.axis_streams import axis_rng
from common.constants_planner_axes import SEED_TEXTURE_SECONDARY_SALT
from common.constants_texture import (OWNER_CAUSE_SOLO, SEAT_CLASS_SECONDARY, SEAT_MATERIAL_REST, SEAT_ROLE_COMPANION,
                                      SEAT_ROLE_HELD, SEAT_ROLE_TACET)
from common.domain import FigurationSpec
from common.domain_formation import Formation
from common.domain_seat_targets import SeatTargets
from common.domain_span_texture import SeatRole
from planner.texture_secondary_roles import draw_role, load_secondary_roles, mined_principal_role, rank_of, resolve
from register.span_frame import seat_target

# The secondary's seat role and material per drawn role (S2.8): a companion line, or a held voice.
_SEAT: dict[str, tuple[str, str]] = {"C": (SEAT_ROLE_COMPANION, "line"), "H": (SEAT_ROLE_HELD, "held")}
SECONDARY_FROM: int = 3      # the part count from which a span seats a secondary
_SECONDARY_MAX: int = 1      # three parts; four (two secondaries) are KB4's


@dataclass(frozen=True)
class SecondaryDraw:
    """What the secondary draw reads beyond the span: the piece's seed and each span's DEVICE (its start bar -> the
    label of the block holding it; a Form that plans no blocks gives none, and its spans read `none`)."""
    seed: int
    devices: Mapping[int, str]


def devices_of(*, blocks: Sequence[tuple[int, int, str]], figurations: Sequence[FigurationSpec]) -> dict[int, str]:
    """span start bar -> the device of the block holding it; a block is (start bar, bars, device), as the device walk
    tiles the body (`device_schedule_geometry.tiled_blocks`)."""
    out: dict[int, str] = {}
    for spec in figurations:
        holding = [device for start, bars, device in blocks if start <= spec.start_bar < start + bars]
        assert len(holding) == 1, (
            f"the span at bar {spec.start_bar} lies in {len(holding)} blocks of {list(blocks)}: the device walk tiles "
            f"the body, so each span starts in exactly one block")
        out[spec.start_bar] = holding[0]
    return out


def secondary_coins(*, draw: SecondaryDraw, figurations: Sequence[FigurationSpec]) -> dict[int, float]:
    """span start bar -> its coin: one per span, in span order, every span consuming its own."""
    rng = axis_rng(seed=draw.seed, salt=SEED_TEXTURE_SECONDARY_SALT)
    return {spec.start_bar: rng.random() for spec in sorted(figurations, key=lambda f: f.start_bar)}


def secondary_seats(*, runner: int, principal: int, principal_role: str, holders: tuple[str, ...], cause: str,
                    formation: Formation, seat_targets: SeatTargets, coin: float | None,
                    device: str | None) -> tuple[SeatRole, ...]:
    """The span's secondary seats (module docstring); none at two parts, where *coin* is None."""
    parts = [p for p in range(len(formation.parts)) if p not in (runner, principal)]
    if not parts:
        return ()
    assert len(parts) <= _SECONDARY_MAX and coin is not None and device is not None, (
        f"formation {formation.name!r} seats {len(parts)} secondaries with coin {coin} on device {device!r}: three "
        f"parts seat one, drawn on the piece's secondary stream with each span's device (texture_plan's "
        f"SecondaryDraw); two secondaries are KB4's")
    # The seat-target lift is the PRINCIPAL's, an octave over a runner below it (S3.3); a secondary sits at its own
    # target -- at N>=3 its drawn home, where the lift is 0 anyway (`texture_preset_load.texture_seat_targets`).
    target = seat_target(seats=seat_targets, part=parts[0], above_runner=False)
    if cause == OWNER_CAUSE_SOLO:
        return (SeatRole(part=parts[0], role=SEAT_ROLE_TACET, klass=SEAT_CLASS_SECONDARY, material=SEAT_MATERIAL_REST,
                         cause=cause, target=target),)
    table = load_secondary_roles()
    distribution = resolve(table=table, runner_rank=rank_of(formation=formation, part=runner),
                           principal_role=mined_principal_role(role=principal_role, holders=holders), device=device)
    role = draw_role(distribution=distribution, vocabulary=table.vocabulary, coin=coin)
    assert role in _SEAT, f"secondary role {role!r} outside the plan vocabulary {sorted(_SEAT)}"
    seat_role, material = _SEAT[role]
    return (SeatRole(part=parts[0], role=seat_role, klass=SEAT_CLASS_SECONDARY, material=material, cause=cause,
                     target=target),)
