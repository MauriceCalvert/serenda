"""Seatable spun-cell selection for the device_schedule Form (finding 0163).

The Form's SPIN seats the drawn cell per bar with a seat that RESERVES the cell's reach both ways
(``realizer.spun_gesture._bar_bases``); a cell whose downward reach is too wide for the figure
voice's compass in some key/degree cannot be octave-placed and the seat aborts (~9% of seeds x keys).
This module chooses, against the REAL grid, the top-ranked kopfmotiv whose cell seats -- fixing
feasibility at the DRAW (L021), the same shape as #0164's kopfmotiv re-draw for the fortspinnung Form.

It ALSO seats the COMPANION figure (planner_authority.md S13): a device-schedule prelude carries a
per-bar figure schedule (head vs companion, drawn in the planner), and here the two cells are drawn
-- both seatable against the real grid -- and assigned per bar by splitting each ground span at its
figure-slot boundaries. A genre carrying no schedule (every non-prelude device-schedule genre) takes
the head-only path below, byte-for-byte the single-cell code.

Kept out of ``device_schedule_model`` (which already carries the model orchestration) so the new logic
lives in its own module (M008), exactly as #0164 put its seatable-subject draw in a sibling module.
"""
from __future__ import annotations

import dataclasses
import random

from common.domain import (
    FigurationSpec,
    GestureCell,
    HarmonicGrid,
    ResolvedBrief,
    Scoring,
)
from composition_model.device_schedule_cells import CELL_KIND_FIGURE, draw_cell
from composition_model.device_schedule_geometry import recipes
from planner.figure_slot_schedule import (
    FIGURE_COMPANION,
    FIGURE_HEAD,
    plan_ground_figure_slots,
)
from realizer.spun_seat import cell_seats_spans
from theory.metre import bar_length

# The two RNG streams the companion mechanism owns (A005: seed-derived, distinct from the cell,
# develop, walk and relief salts so it varies per seed without perturbing them). Kept here, with
# the mechanism, rather than in the shared model module.
_FIGURE_RNG_SALT: int = 0xF1607     # the ground's figure-schedule stream (head vs companion, S13)
_COMPANION_RNG_SALT: int = 0xC0FACE  # the companion-cell stream (a second seatable cell)


def _figure_slots(
    *, brief: ResolvedBrief, blocks: list[tuple[int, int, str]],
    climax: "int | None", liquidation: "int | None",
) -> dict[int, int]:
    """The per-bar figure schedule (head vs companion, planner_authority.md S13) over this piece's
    swap grounds. It is a FIGURE property -- a prelude alternates two figures over its ground -- so
    it is EMPTY unless the genre's cell is a figure, never where the cell is a SUBJECT (an invention
    develops ONE subject; a companion "second subject" would be a different, wrong claim). The
    device-schedule model is shared, so this genre gate keeps the change scoped. The climax
    (diminish) and liquidation (augment) panels are excluded so those two transforms never touch a
    scheduled bar -- and both DECLINE long blocks by construction, so the long ground is never one
    of them (S13.3).

    **Keyed on `cell_kind`, not `cell_source` (2026-08-15).** It gated on `cell_source == mined`
    while that happened to separate the prelude from the invention; when the prelude moved back onto
    the generator as a FIGURE, this silently switched the whole companion mechanism off. The
    distinction it always meant is figure-vs-subject, which is now a field of its own. The companion
    is therefore drawn from whatever source the genre declares -- a second MINED cell where the
    vocabulary is the source, a second GENERATED figure where the generator is -- because "alternate
    two figures" is a claim about the ground, not about where a figure came from."""
    if brief.cell_kind != CELL_KIND_FIGURE:
        return {}
    ground_blocks: list[tuple[int, int]] = [
        (start, bars) for i, (start, bars, dev) in enumerate(blocks)
        if recipes().device(dev).swap_period_bars is not None and i not in (liquidation, climax)
    ]
    return plan_ground_figure_slots(
        ground_blocks=ground_blocks, seed=brief.seed, salt=_FIGURE_RNG_SALT)


def seat_spun_cell(
    *,
    brief: ResolvedBrief,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    probe: GestureCell,
    cell_rng_salt: int,
    blocks: list[tuple[int, int, str]],
    climax: "int | None",
    liquidation: "int | None",
) -> list[FigurationSpec]:
    """Choose the spun cell(s) so every figure seats in compass on EVERY spun bar, then carry them on
    the spans (#0163). The grid, roles and voice compasses are cell-INDEPENDENT, so the *probe*-cell
    spans already built them; here the first SEATABLE mined cell is drawn against that real grid (the
    same seed stream as the probe, so it returns the probe when the probe already seats).

    The per-bar figure SLOT schedule is derived from the block structure (``_figure_slots``): head
    vs companion over each swap ground that is not the climax/liquidation panel (planner_authority.md
    S13). When some bar is a companion bar, a SECOND seatable cell -- distinct from the head -- is
    drawn on its own stream, and each plain ground span is SPLIT at its slot boundaries so the ground
    alternates the head with the companion. With no companion bar (every non-prelude device-schedule
    genre, and a prelude whose ground was too short to schedule one) this reduces EXACTLY to the
    single-cell behaviour: the head swapped onto every spun spec when it differs from the probe, and
    the spans returned untouched when it does not. A span carrying no ``spun_cell`` (a pedal block) is
    left alone; a transformed panel (the climax diminution or the terminal liquidation,
    ``spun_cell != probe``) is never scheduled and follows the head rule."""
    figure_slots: dict[int, int] = _figure_slots(
        brief=brief, blocks=blocks, climax=climax, liquidation=liquidation)
    bl = bar_length(metre=brief.metre)

    def seats(c: GestureCell) -> bool:
        return cell_seats_spans(
            cell=c, figurations=figurations, harmonic_grid=harmonic_grid,
            scoring=scoring, bar_length=bl)

    head: GestureCell = draw_cell(
        brief=brief, rng=random.Random(brief.seed + cell_rng_salt), seats=seats)
    if not any(slot == FIGURE_COMPANION for slot in figure_slots.values()):
        if head == probe:
            return figurations
        return [
            dataclasses.replace(f, spun_cell=head) if f.spun_cell is not None else f
            for f in figurations
        ]
    companion: GestureCell = draw_cell(
        brief=brief, rng=random.Random(brief.seed + _COMPANION_RNG_SALT),
        seats=lambda c: c != head and seats(c),
    )
    out: list[FigurationSpec] = []
    for f in figurations:
        if f.spun_cell is None or f.spun_cell != probe:
            # a pedal span (no cell) or a transformed panel (augment/diminish): the head rule,
            # exactly as the single-cell path -- these bars are never in the figure schedule.
            out.append(
                dataclasses.replace(f, spun_cell=head)
                if f.spun_cell is not None and head != probe else f)
            continue
        out.extend(_split_by_slot(spec=f, figure_slots=figure_slots, head=head, companion=companion))
    return out


def _split_by_slot(
    *, spec: FigurationSpec, figure_slots: dict[int, int], head: GestureCell,
    companion: GestureCell,
) -> list[FigurationSpec]:
    """Split one plain (``spun_cell == probe``) ground span into maximal runs of constant figure
    slot, each carrying the head or companion cell. Every field but ``start_bar`` / ``bars`` /
    ``progression`` / ``spun_cell`` is a per-SPAN constant (the lead role, develop mode, key, family),
    so a sub-run inherits it and only its per-bar ``progression`` is sliced. A span whose bars are all
    head (or absent from the schedule -- an episode) returns a single head span."""
    n: int = spec.bars
    slots: list[int] = [
        figure_slots.get(b, FIGURE_HEAD) for b in range(spec.start_bar, spec.start_bar + n)]
    out: list[FigurationSpec] = []
    b: int = 0
    while b < n:
        slot: int = slots[b]
        run: int = 1
        while b + run < n and slots[b + run] == slot:
            run += 1
        cell: GestureCell = companion if slot == FIGURE_COMPANION else head
        out.append(dataclasses.replace(
            spec, start_bar=spec.start_bar + b, bars=run,
            progression=spec.progression[b:b + run], spun_cell=cell))
        b += run
    return out
