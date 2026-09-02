"""Per-bar figure assignment for a device block (device_schedule_executor.md S4.1).

Deterministic: a spin device states the invariant cell each bar (F.subject); a pedal device
realises its single upper figure (arpeggio this pass). ``draw_figure`` is the general weighted-draw
mechanism (A005: seeded) that per-bar upper-figure variety will use once the renderer realises more
than one family (S12 tested); the shipped policies use single-figure expands so the trace stays
honest to what the renderer actually realised (D003/S13).
"""
from __future__ import annotations

import random

from device_schedule.device_schedule_recipe_types import DeviceRecipe


def draw_figure(*, expands: tuple[tuple[str, int], ...], rng: random.Random) -> str:
    """Weighted draw of one figure from a device's expands distribution (deterministic per rng)."""
    assert expands, "cannot draw a figure from an empty expands distribution"
    total: int = sum(w for _v, w in expands)
    r: float = rng.random() * total
    acc: float = 0.0
    for figure, weight in expands:
        acc += weight
        if r <= acc:
            return figure
    return expands[-1][0]


def bar_figures(*, recipe: DeviceRecipe, bars: int) -> list[str]:
    """The per-bar figure the device's policy realises, for the trace's per-bar leaf. A spin device
    states the invariant cell (F.subject); a pedal device realises its single upper figure family
    (arpeggio this pass -- expands is single-figure, S13)."""
    if recipe.policy == "spin":
        return ["F.subject"] * bars
    if recipe.policy == "pedal":
        assert len(recipe.expands) == 1, (
            f"the pedal renderer realises ONE upper figure family this pass; expands for "
            f"{recipe.name!r} must be single-figure, got {recipe.expands} (see S13/finding)")
        return [recipe.expands[0][0]] * bars
    assert False, f"figure_schedule: policy {recipe.policy!r} has no figuration bars (only spin/pedal)"
