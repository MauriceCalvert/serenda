"""The head's DERIVATIONS: the related second figures a prelude's ground alternates with its head
(docs/Tier3_Design/prelude_break_plan.md S5.3 B2; operator decision 7 -- the 2026-07-21
derivation-tree direction's first step on the break plan, recall of an earlier bar the next).

A companion used to be an UNRELATED second cell drawn from the pool. Bach's second idea in a
motion prelude is the first one changed -- inverted, run stepwise in the same rhythm, its tail
lifted, its anchor dropped, its last note split -- so the piece stays monothematic while the
figure evolves. The verbs are `planner.cell_transforms`' (consumed, never re-implemented, A007);
this module names each derivation by its verb so the trace can say which one plays, and offers
the admissible set to ONE seeded draw -- never a per-bar coin, never authored weights.

Deterministic: pure functions of the head; the draw's RNG is the caller's stream (A005).
"""
from __future__ import annotations

import random
from typing import Callable

from common.domain import GestureCell
from planner.cell_transforms import (
    can_subdivide,
    drop_anchor,
    invert_cell,
    lift_rest,
    retrograde_cell,
    step_run,
    subdivide_cell,
)

Derivation = tuple[str, GestureCell]     # (verb name, the derived cell)


def derived_companions(*, head: GestureCell) -> tuple[Derivation, ...]:
    """Every derivation of *head* its verbs admit, in a fixed order, each named by its verb. A
    derivation identical to the head (a palindromic cell's retrograde, a symmetric cell's inversion)
    is dropped: it would be the head again under another name."""
    out: list[Derivation] = [
        ("inv", invert_cell(cell=head)), ("retro", retrograde_cell(cell=head)),
        ("run+", step_run(cell=head, direction=1)), ("run-", step_run(cell=head, direction=-1)),
        ("lift", lift_rest(cell=head)), ("drop", drop_anchor(cell=head)),
    ]
    if can_subdivide(cell=head):
        out += [("sub+", subdivide_cell(cell=head, direction=1)),
                ("sub-", subdivide_cell(cell=head, direction=-1))]
    return tuple((name, cell) for name, cell in out if cell != head)


def derivation_name(*, cell: GestureCell, head: GestureCell) -> "str | None":
    """The verb that derives *cell* from *head*, or None when it is not a derivation of it."""
    return next((name for name, c in derived_companions(head=head) if c == cell), None)


def draw_derived_companion(
    *, head: GestureCell, rng: random.Random, admits: Callable[[GestureCell], bool],
    prefer: "Callable[[GestureCell], bool] | None" = None,
) -> Derivation:
    """One admissible derivation, drawn on the caller's stream. Refuses loudly when none of the
    head's derivations is admissible (L021): the fix is the head's draw or the seat, never a
    silent head-only ground.

    *prefer* ranks the admissible derivations the caller would rather have -- the HEAD's own
    anti-blandness rule (`device_schedule_cells.is_bland`), passed in so this module keeps its one
    direction of dependency. A preference, never a filter: with nothing preferred the draw takes the
    whole admissible set, so no head can be left companionless by a ranking.

    **Why it exists** (#0508). This was a uniform `rng.choice` while the head's pool draw was
    ranked against blandness and gated by `_interesting`. The asymmetry never showed because the
    companion used to be a near-copy of a head that had already passed both; the moment #0508's
    contour rule pushed the draw onto the genuinely different derivations, it reached `run+`/`run-`
    -- a short uniform stepwise run -- and a run restated three times in a bar IS a literal
    pitch-and-duration repeat the checker faults. Ranking it is the fix at source; ordering the
    draw without saying what it should prefer would have been the knob."""
    admissible = [d for d in derived_companions(head=head) if admits(d[1])]
    assert admissible, (
        f"no derivation of the head {head.intervals} is admissible as its companion (its contour "
        f"turns over, at the piece's currency, seatable); the head's own draw or the figure "
        f"compass is the fix")
    preferred = [d for d in admissible if prefer(d[1])] if prefer is not None else []
    return rng.choice(preferred or admissible)
