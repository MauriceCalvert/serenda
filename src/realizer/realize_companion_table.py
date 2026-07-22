"""The companion dispatch seam -- {drone | follower | walk | tacet} (line_engine_socket.md S2/S10.2).

No companion dispatch exists in the substrate today: the holder is a hardcoded `drone_bar` call in
`realize_span._realize_bar`. This table is the new seam mirroring `realize_figure`'s `_REALIZERS` for
the runner side (A001/A002: one engine, per-companion behaviour is data). Each companion is a pure
`Companion = Callable[[CompanionCtx], list[RawNote]]`, figure-check EXEMPT (S4): a held sub-bar
duration would trip `assert_run_realizes('hold', ...)`; the span driver checks only the runner window.
"""
from __future__ import annotations

from typing import Callable

from realizer.realize_companion import drone_bar
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_context import RawNote
from realizer.realize_degree import degree_in_key
from realizer.realize_follower import echo_follower
from realizer.realize_walk import walk_companion

Companion = Callable[[CompanionCtx], list[RawNote]]


def tacet(ctx: CompanionCtx) -> list[RawNote]:
    """The solo/rest window: the companion is silent (S11). A held-nothing that never clashes."""
    return []


def drone(ctx: CompanionCtx) -> list[RawNote]:
    """The held-pedal companion: the surviving low seat (`carry.low_seat`) re-struck across the window
    -- `drone_bar` generalised into the holder socket (S2). A static pitch forms no parallel by motion
    (D013) and its dissonances are pedal-exempt (R015 amended), so it needs no filter."""
    assert ctx.carry.low_seat is not None, (
        f"drone companion over [{ctx.win_start}, {ctx.win_end}) has no pinned low_seat in the carrier "
        f"token -- seat the pedal in the planner and thread it (the drone holds a FIXED pitch)"
    )
    pitch: int = ctx.carry.low_seat
    degree: int = degree_in_key(pitch=pitch, local_key=ctx.slot.local_key)
    return drone_bar(
        bar_start=ctx.win_start, bar_end=ctx.win_end, pedal_pitch=pitch, pedal_degree=degree,
    )


_COMPANIONS: dict[str, Companion] = {
    "drone": drone,
    "follower": echo_follower,
    "walk": walk_companion,
    "tacet": tacet,
}


def companion_of(name: str) -> Companion:
    """Dispatch a companion by name (S2). Asserts it is bound (a fix-naming L021, like realize_figure)."""
    assert name in _COMPANIONS, (
        f"companion {name!r} has no holder (bound: {sorted(_COMPANIONS)}); add it to _COMPANIONS if a "
        f"new holder is genuinely needed -- never route to a silent default"
    )
    return _COMPANIONS[name]
