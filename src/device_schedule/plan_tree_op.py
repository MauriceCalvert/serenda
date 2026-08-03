"""The per-device ``op`` line of the trace tree (device_schedule_executor.md S8.2).

One short line describing what the device DID over its span -- read at plan time, so it reflects
the frozen realisation. Declarative dispatch by harmony op (A001), no if-chain.
"""
from __future__ import annotations

from common.domain import FigurationSpec
from device_schedule.recipe_types import DeviceRecipe


def _cell_sig(specs: tuple[FigurationSpec, ...]) -> str:
    """The spun cell's signed-interval signature, e.g. ``cell (1, -2, 1)``."""
    cell = specs[0].spun_cell if specs else None
    return f"cell {cell.intervals}" if cell is not None else "cell -"


def _op_sequence(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    if recipe.swap_period_bars:
        return f"{_cell_sig(specs)}  develop=state  swap {_swap_runs(specs)}"
    runs: str = _develop_runs(specs) if specs else recipe.develop
    tag: str = " (rosalia)" if recipe.develop in ("descend", "ascend") else ""
    return f"{_cell_sig(specs)}  develop={runs}{tag}"


def _swap_runs(specs) -> str:
    """The exchange periods the block actually ran and how many exchanges each got, e.g.
    ``every 2 bars x12, then every 1 x9``.

    Read off the realised spans, not the recipe's nominal `swap_period_bars` (D003: the trace says
    what the executor DID). The period HALVES once at the piece's intensification, and that halving
    is the block's one structural event, so a line naming only the nominal period would hide it.
    The COUNTS are what keep the line honest: a block whose last exchange is a short remainder
    shows as `x1` rather than posing as a second escalation."""
    if not specs:
        return "-"
    groups: list[list[int]] = []
    for s in specs:
        if groups and groups[-1][0] == s.bars:
            groups[-1][1] += 1
        else:
            groups.append([s.bars, 1])
    head: str = f"every {groups[0][0]} bars x{groups[0][1]}"
    return ", ".join([head] + [f"then every {n} x{k}" for n, k in groups[1:]])


def _develop_runs(specs) -> str:
    """The per-chunk develop summary, e.g. ``descend x3 then state x3`` -- honest about the
    monotonic-run cap (device_isa._develop_specs breaks a long rosalia), not the recipe's nominal
    single mode (D003: the trace reflects what the executor did, per chunk)."""
    return " then ".join(f"{s.spun_develop or 'state'} x{s.bars}" for s in specs)


def _op_modulate(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    return f"{_cell_sig(specs)}  develop={recipe.develop}  key {from_key}->{to_key}"


def _op_solo(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    return f"{_cell_sig(specs)}  develop={recipe.develop}  solo (bass tacet)"


def _op_pedal(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    return f"pedal {recipe.harmony.degree}^ (bass {recipe.bass_figure}), moving harmony above"


_OP_BUILDERS = {
    "sequence": _op_sequence, "modulate": _op_modulate,
    "solo": _op_solo, "pedal": _op_pedal,
}


def op_line(
    *, recipe: DeviceRecipe, specs: tuple[FigurationSpec, ...], from_key: str, to_key: str,
) -> str:
    """The device's op line, dispatched on its harmony op."""
    builder = _OP_BUILDERS.get(recipe.harmony.op)
    assert builder is not None, (
        f"no op-line builder for harmony op {recipe.harmony.op!r}; add one in plan_tree_op")
    return builder(recipe=recipe, specs=specs, from_key=from_key, to_key=to_key)
