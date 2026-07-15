"""Per-bar verb assignment for a device block (device_schedule_executor.md S4.1).

Deterministic: a spin device states the invariant cell each bar (V.subject); a pedal device
realises its single upper verb (arpeggio this pass). ``draw_verb`` is the general weighted-draw
mechanism (A005: seeded) that per-bar upper-verb variety will use once the renderer realises more
than one family (S12 tested); the shipped policies use single-verb expands so the trace stays
honest to what the renderer actually realised (D003/S13).
"""
from __future__ import annotations

import random

from device_schedule.recipe_types import DeviceRecipe


def draw_verb(*, expands: tuple[tuple[str, int], ...], rng: random.Random) -> str:
    """Weighted draw of one verb from a device's expands distribution (deterministic per rng)."""
    assert expands, "cannot draw a verb from an empty expands distribution"
    total: int = sum(w for _v, w in expands)
    r: float = rng.random() * total
    acc: float = 0.0
    for verb, weight in expands:
        acc += weight
        if r <= acc:
            return verb
    return expands[-1][0]


def bar_verbs(*, recipe: DeviceRecipe, bars: int) -> list[str]:
    """The per-bar verb the device's policy realises, for the trace's per-bar leaf. A spin device
    states the invariant cell (V.subject); a pedal device realises its single upper figure family
    (arpeggio this pass -- expands is single-verb, S13)."""
    if recipe.policy == "spin":
        return ["V.subject"] * bars
    if recipe.policy == "pedal":
        assert len(recipe.expands) == 1, (
            f"the pedal renderer realises ONE upper figure family this pass; expands for "
            f"{recipe.name!r} must be single-verb, got {recipe.expands} (see S13/finding)")
        return [recipe.expands[0][0]] * bars
    assert False, f"verb_schedule: policy {recipe.policy!r} has no figuration bars (only spin/pedal)"
