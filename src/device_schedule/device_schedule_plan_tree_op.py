"""The per-device ``op`` line of the trace tree (device_schedule_executor.md S8.2).

One short line describing what the device DID over its span -- read at plan time, so it reflects
the frozen realisation. Declarative dispatch by harmony op (A001), no if-chain.
"""
from __future__ import annotations

from annotation.vocab import voice_full
from common.constants import FIGURATION_LEAD_SOPRANO
from common.domain import FigurationSpec
from common.domain_span_texture import SpanTexture
from common.voice_layout import VoiceLayout, from_present
from device_schedule.device_schedule_recipe_types import DeviceRecipe


def _cell_sig(specs: tuple[FigurationSpec, ...]) -> str:
    """The spun cell's signed-interval signature, e.g. ``cell (1, -2, 1)``."""
    cell = specs[0].spun_cell if specs else None
    return f"cell {cell.intervals}" if cell is not None else "cell -"


def _op_sequence(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    if recipe.swap_period_bars:
        return (f"{_cell_sig(specs)}  swap {_role_runs(specs)}  "
                f"develop {_develop_runs(specs)}")
    runs: str = _develop_runs(specs) if specs else recipe.develop
    tag: str = " (rosalia)" if recipe.develop in ("descend", "ascend") else ""
    return f"{_cell_sig(specs)}  develop={runs}{tag}"


def _bar_runs(specs, *, label) -> str:
    """Consecutive bars sharing a *label*, e.g. ``S x2, B x1, S x2``: coalesce the realised spans
    by whatever *label* reads off each, summing bars (D003: the trace says what the executor DID,
    read off the spans, not the recipe's nominal knob)."""
    if not specs:
        return "-"
    groups: list[list] = []
    for s in specs:
        lab = label(s)
        if groups and groups[-1][0] == lab:
            groups[-1][1] += s.bars
        else:
            groups.append([lab, s.bars])
    return ", ".join(f"{lab} x{n}" for lab, n in groups)


def _role_runs(specs) -> str:
    """The CARRIER exchange: consecutive bars per lead role (``S`` soprano, ``B`` bass), e.g.
    ``S x2, B x1, S x2``. The role turns ARE the swap -- and a turn shrinking (``S x2`` -> ``S x1``)
    is the piece's one structural escalation, the period halving, shown by what ran rather than by
    a nominal period, now that a turn may be split across develop runs."""
    return _bar_runs(specs, label=lambda s: "S" if s.lead_role == FIGURATION_LEAD_SOPRANO else "B")


def _develop_runs(specs) -> str:
    """The DEVELOP profile: consecutive bars per mode, e.g. ``descend x3, state x2, ascend x4`` --
    how the figure MOVED across the span (the ground's per-bar develop schedule,
    planner.develop_schedule), read off the realised spans (D003)."""
    return _bar_runs(specs, label=lambda s: s.spun_develop or "state")


def _op_modulate(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    return f"{_cell_sig(specs)}  develop={recipe.develop}  key {from_key}->{to_key}"


def _op_solo(*, recipe: DeviceRecipe, specs, from_key: str, to_key: str) -> str:
    """Which voice is TACET is drawn per piece (#0359) and planned: the trace names the voices the
    span's texture seats T (`SpanTexture.tacet_voices`, S1.0 C7; not rendered since S1.4 B1), by the
    texture's own seats, rather than working the silent voice out again; the span is a solo by the
    texture's one test (`SpanTexture.runner_alone`). A bass-led solo rests the soprano."""
    assert specs, "a D.solo device realises at least one figuration spec; got none"
    texture: SpanTexture | None = specs[0].texture
    assert texture is not None and texture.runner_alone, (
        f"the D.solo span at bar {specs[0].start_bar} seats no voice tacet: the texture planner seats a solo "
        f"span's non-runner T (planner.texture_plan)")
    seated: VoiceLayout = from_present(indices=sorted(s.voice for s in texture.seats))
    tacet: str = " and ".join(voice_full(v, seated) for v in sorted(texture.tacet_voices))
    return f"{_cell_sig(specs)}  develop={recipe.develop}  solo ({tacet} tacet)"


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
