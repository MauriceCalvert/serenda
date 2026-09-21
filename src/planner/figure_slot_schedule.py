"""The per-bar FIGURE schedule for a carrier-swap ground -- WHICH of the piece's two figures
each bar spins, bar by bar.

A whole prelude used to spin ONE mined cell (`probe`) for its entire length -- the single
invariant cell S11.7c named as untouched by the ranked draw, the density floor or the develop
schedule. Read blind, that is what Bob has named at every audition: *"the head-gesture returns
too often nearly intact, merely transposed... one cell short of variety... more etude than
song."* The develop schedule (develop_schedule.py) varies the figure's REGISTER and DIRECTION;
it does not vary the figure ITSELF.

The corpus recon (planner_authority.md S13.1, measured on canonical.db) is the ground for this:
the textbook mono-figure preludes (BWV 846/846a/999) hold one contour for ~94% of their bars, but
they are the ~6% TAIL -- the median prelude's most-common figure covers only 13% of its figure
bars, and 48 of 94 movements present a DIFFERENT dominant figure in each quartile. A real prelude
is not one figure; it presents a small set across sections. So a prelude should draw a COMPANION
figure and alternate it with the head across the ground.

This module owns only the SCHEDULE -- a per-bar assignment of figure SLOT (0 = head, 1 = companion)
-- not the cells themselves: the actual head/companion are drawn seatable against the real grid
later (device_schedule_seat), so the schedule is a slot pattern independent of which cells fill the
two slots, exactly as the develop schedule is a mode pattern independent of the cell. The ground
opens on the HEAD (the piece states its identity first) and alternates in section-sized runs, so
the figure changes a handful of times across the span rather than pinning to one cell or flipping
every bar.

What this does NOT reach (planner_authority.md S13.2): the HARMONIC recurrence (verbatim-bar
duplication is a harmonic fact, S5.14), and RHYTHM (the density floor admits only 1/16-based dense
cells, so the companion is another running-16th figure -- this is CONTOUR variety, not rhythmic).

Deterministic given the RNG (A005): the planner owns the draw on its OWN salted stream, so it
varies per seed without perturbing the cell, the develop schedule, the phrase plan or the relief
draw; realisation consumes the frozen schedule.
"""
from __future__ import annotations

import random

# The two figure slots. 0 = the head cell (the piece's identity figure, drawn as `probe`);
# 1 = the companion cell (the contrasting figure, drawn distinct from the head).
FIGURE_HEAD: int = 0
FIGURE_COMPANION: int = 1

# A figure run is SECTION-sized, not a bar-flip: the figure changes a handful of times across a
# ~33-bar ground rather than every bar (which would read as restless) or once (which would leave
# each half a monolith of one cell -- the very recurrence this breaks). The band is a bound on the
# DRAW for phrasing, not a correctness rule: any run length states a legitimate figure section.
_FIGURE_RUN: tuple[int, int] = (4, 8)      # inclusive, in bars


def plan_figure_runs(*, bars: int, rng: random.Random) -> tuple[int, ...]:
    """A per-bar figure schedule for a *bars*-bar ground: a tuple of figure slots
    (``FIGURE_HEAD`` / ``FIGURE_COMPANION``), one per bar, drawn as alternating section-sized runs
    STARTING ON THE HEAD, so the ground opens on the piece's identity figure and then trades it with
    a contrasting companion across the span.

    A ground too short for even one head run stays all-head (no companion appears), which the seat
    pass reads as the head-only, byte-identical case. Deterministic given *rng* (A005)."""
    assert bars >= 0, f"cannot plan a figure schedule for {bars} bars"
    out: list[int] = []
    slot: int = FIGURE_HEAD
    while len(out) < bars:
        lo, hi = _FIGURE_RUN
        run: int = rng.randint(lo, hi)
        out.extend([slot] * min(run, bars - len(out)))
        slot = FIGURE_COMPANION if slot == FIGURE_HEAD else FIGURE_HEAD
    return tuple(out)


def phase_figure_slots(*, grounds: list[list[tuple[int, int]]]) -> dict[int, int]:
    """The per-bar figure slot map assigned per journey PHASE (prelude_break_plan.md B2, operator
    decision 9: one texture per phase): every swap ground is handed as its spine-split sub-blocks --
    a sub-block is one phase's stretch of a ground -- and they alternate HEAD / COMPANION from the
    head, so a new phase is a new figure and the head returns on the one after. No RNG: the phases
    are the spine's, drawn upstream.

    **The parity runs across the PIECE, not per ground** (#0508, operator ruling 2026-09-21: *a
    second figure is required per piece*). It used to restart at each ground, so a piece whose one
    four-phase ground was split by a skipped climax or liquidation panel became two single-phase
    grounds -- each all-head, and the companion never appeared at all. That was 2 of 30 drawn
    preludes silently running one figure end to end. Counting phases through the whole piece cannot
    produce that: a second phase anywhere is a companion."""
    slots: dict[int, int] = {}
    phase: int = 0
    for sub_blocks in grounds:
        for start, bars in sub_blocks:
            slot: int = FIGURE_COMPANION if phase % 2 else FIGURE_HEAD  # lawcheck: L028 phase parity, not a bar clock
            for bar in range(start, start + bars):
                slots[bar] = slot
            phase += 1
    return slots


def plan_ground_figure_slots(
    *, ground_blocks: list[tuple[int, int]], seed: int, salt: int,
) -> dict[int, int]:
    """The per-bar figure SLOT map over every swap ground to be scheduled: a ``bar -> slot`` union
    over *ground_blocks* (each a ``(start_bar, bars)`` swap ground). Each block draws its own run
    schedule on the seed's stream OFFSET by its start bar, so a piece with two grounds schedules
    them independently. An empty *ground_blocks* (a genre whose cell is not a mined figure, or a
    piece with no schedulable ground) returns an empty map, which the seat pass reads as the
    head-only, single-cell path. Deterministic given (*seed*, *salt*) (A005)."""
    slots: dict[int, int] = {}
    for start, bars in ground_blocks:
        schedule = plan_figure_runs(bars=bars, rng=random.Random(seed + salt + start))
        for bar, slot in zip(range(start, start + bars), schedule):
            slots[bar] = slot
    return slots
