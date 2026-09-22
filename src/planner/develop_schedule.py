"""The per-bar DEVELOP schedule for a carrier-swap ground -- how the figure MOVES, bar by bar.

The mined ground (``D.trade``, the 32-bar median residual of a prelude) used to be pinned to ONE
develop mode, ``state`` -- the cell rotating in place for the whole ground. Read blind, that is a
wall of figuration that "wriggles in place rather than sings" (Bob, 2026-08-13): the harmony
travels underneath but the figure's own line pivots on a static register and never spells a
melody. The three modes are a PALETTE -- ``state`` arpeggiates the bar's chord, ``descend`` and
``ascend`` march the figure down/up a diatonic step per statement (a rosalia) -- and a ground
should draw from all three so the figure arpeggiates, climbs and descends across its span.

Two operator rulings (2026-08-13) shape the draw and nothing else does:

  * **Travel is UNRESTRICTED.** A marching run has no length at which it becomes wrong -- a
    travelling line is the whole principle of fortspinnung, and the rosalia re-seats to the
    chord every barline, so it never runs off the instrument. The retired ``_MAX_DEVELOP_RUN``
    cap that chopped a rosalia into <=3-bar runs was a misread of the real rule.
  * **No 3 identical consecutive bars** -- the one thing Bach never does. ``state`` runs cap at
    TWO and travel runs are free. The cap was argued from "a marching bar never repeats", and that
    premise is FALSE (#0415, planner_authority.md S12.2): the rosalia steps AFTER each statement,
    so a bar holding one statement never sounds the step and is note-for-note its ``state`` bar
    (``prelude`` C/1 bars 1 and 5, both ``descend``, identical at master 4834937bd; bars 25-26,
    both ``ascend``, adjacent and identical). At one statement per bar it is the harmony
    (``body_max_root_run: 1``) that keeps consecutive bars apart, not this draw.

One further constraint, and it is a register fact not a musical restriction: a ``descend`` bar
opens its figure +12 (high, room to fall) and an ``ascend`` bar -12 (figure_register_trajectory.
_DEVELOP_HOME_LIFT), so a descend run seamed straight into an ascend run would leap the register
two octaves at the join. Opposite travels are therefore separated by a ``state`` pivot -- which
is also how a real sequence reverses direction -- capping the register seam at one octave. So the
schedule alternates travel and state: a marching run, a short arpeggiating pivot, a marching run
in either direction, and so on.

Deterministic given the RNG (A005): the planner owns the draw; realisation consumes the frozen
schedule. Drawn on its OWN salted stream so it varies per seed without perturbing the cell, the
phrase plan or the relief draw.
"""
from __future__ import annotations

import random

_STATE: str = "state"
_TRAVEL: tuple[str, ...] = ("descend", "ascend")
_MODES: tuple[str, ...] = (_STATE,) + _TRAVEL
_OPPOSITE: dict[str, str] = {"descend": "ascend", "ascend": "descend"}

# A state run longer than this can go identical over a static harmony; two is the most that
# cannot triplicate (operator ruling 2026-08-13). Travel runs are UNRESTRICTED.
_MAX_STATE_RUN: int = 2
_STATE_RUN: tuple[int, int] = (1, 2)      # an arpeggiating pivot, inclusive
_TRAVEL_RUN: tuple[int, int] = (2, 5)     # a marching run, inclusive -- a bound on the DRAW, not the mode


def _next_mode(*, prev: "str | None", rng: random.Random) -> str:
    """Draw the next run's mode. It differs from *prev* (else the two runs are one), and an
    opposite travel cannot directly follow a travel -- a state pivot must separate them, so the
    register never seams two octaves and a sequence reverses direction through a rest. So a travel
    run is always followed by state, and a state run by a travel in either direction."""
    banned: set[str] = {prev} if prev is not None else set()
    if prev in _TRAVEL:
        banned.add(_OPPOSITE[prev])
    choices: list[str] = [m for m in _MODES if m not in banned]
    assert choices, f"no develop mode left after banning {banned}"
    return rng.choice(choices)


def plan_develop_runs(*, bars: int, rng: random.Random) -> tuple[str, ...]:
    """A per-bar develop schedule for a *bars*-bar ground: a tuple of mode strings
    (``state``/``descend``/``ascend``), one per bar, drawn as runs so the figure spells a line
    that arpeggiates, climbs and descends across the span instead of pinning to one mode.

    Travel runs are unrestricted in length (the draw bounds them at ``_TRAVEL_RUN`` for musical
    phrasing, not correctness); state runs cap at two -- which keeps three consecutive bars apart
    only where a bar holds two or more statements, because a one-statement marching bar renders
    as its state bar (module docstring, #0415); opposite travels are separated by a state pivot.
    Deterministic given *rng*."""
    assert bars >= 0, f"cannot plan a develop schedule for {bars} bars"
    out: list[str] = []
    prev: "str | None" = None
    while len(out) < bars:
        mode: str = _next_mode(prev=prev, rng=rng)
        lo, hi = _STATE_RUN if mode == _STATE else _TRAVEL_RUN
        run: int = rng.randint(lo, hi)
        out.extend([mode] * min(run, bars - len(out)))
        prev = mode
    return tuple(out)
