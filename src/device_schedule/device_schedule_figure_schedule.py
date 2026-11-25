"""Per-bar figure assignment for a device block (device_schedule_executor.md S4.1).

Deterministic: a spin device states the invariant cell each bar (F.subject); a pedal device
realises its single upper figure (arpeggio this pass). ``draw_figure`` is the general weighted-draw
mechanism (A005: seeded) that per-bar upper-figure variety will use once the renderer realises more
than one family (S12 tested); the shipped policies use single-figure expands so the trace stays
honest to what the renderer actually realised (D003/S13).
"""
from __future__ import annotations

import random

from common.domain_subject import GestureCell
from device_schedule.device_schedule_device_isa import POLICY_PEDAL, POLICY_SPIN
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from planner.cell_derivations import derivation_name
from planner.cell_transforms import augment_cell, can_augment, can_diminish, diminish_cell

# The trace's per-bar figure labels, read off the REALISED cell (D003: the label must say what the
# notes play). The head is the piece's identity figure; its diminution and augmentation are the
# climax wave and the closing ritard on that same figure; anything else is the COMPANION, the second
# figure the ground alternates with (planner_authority.md S13) -- which used to be labelled
# F.subject too, so a scheduled companion was invisible in the trace (prelude_break_plan.md A1).
FIGURE_SUBJECT: str = "F.subject"
FIGURE_SUBJECT_DIMINISHED: str = "F.subject/2"
FIGURE_SUBJECT_AUGMENTED: str = "F.subject*2"
FIGURE_COMPANION_LABEL: str = "F.companion"


def cell_figure_label(*, cell: GestureCell, head: GestureCell, rhythm: str = "") -> str:
    """The figure label of a realised spun cell against the piece's head cell; *rhythm* is the span's sectional
    rhythm treatment (planner.figure_rhythm_sections), which restates the head itself in another rhythm."""
    if cell == head:
        return FIGURE_SUBJECT
    if rhythm:
        return f"{FIGURE_SUBJECT}~{rhythm}"
    if can_diminish(cell=head) and cell == diminish_cell(cell=head):
        return FIGURE_SUBJECT_DIMINISHED
    if can_augment(cell=head) and cell == augment_cell(cell=head):
        return FIGURE_SUBJECT_AUGMENTED
    verb: "str | None" = derivation_name(cell=cell, head=head)
    return FIGURE_COMPANION_LABEL if verb is None else f"{FIGURE_SUBJECT}~{verb}"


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
    if recipe.policy == POLICY_SPIN:
        return [FIGURE_SUBJECT] * bars
    if recipe.policy == POLICY_PEDAL:
        assert len(recipe.expands) == 1, (
            f"the pedal renderer realises ONE upper figure family this pass; expands for "
            f"{recipe.name!r} must be single-figure, got {recipe.expands} (see S13/finding)")
        return [recipe.expands[0][0]] * bars
    assert False, f"figure_schedule: policy {recipe.policy!r} has no figuration bars (only spin/pedal)"
