"""The companion dispatch seam -- {drone | follower | walk | tacet} (line_engine_socket.md S2/S10.2).

The holder was a hardcoded `drone_bar` call in `realize_span._realize_bar`; that call site now reads
the PLANNED holder class of its bar (`texture.holder_by_bar`, drawn by the texture planner, S1.0 C6) and
dispatches it here through `companion_of`. `root_kick` and `tacet` lost their one producer, the pin
`FigurationSpec.companion`, at C6; they stay bound as the seam's vocabulary (line_engine_socket.md S2), kept
capabilities with no producer like the four FigurationSpec fields of 2026-09-15. This
table is the seam mirroring `realize_figure`'s `_REALIZERS` for
the runner side (A001/A002: one engine, per-companion behaviour is data). Each companion is a pure
`Companion = Callable[[CompanionCtx], list[RawNote]]`, figure-check EXEMPT (S4): a held sub-bar
duration would trip `assert_run_realizes('hold', ...)`; the span driver checks only the runner window.
"""
from __future__ import annotations

from typing import Callable

from realizer.realize_companion import drone_bar, root_kick_bar
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_companion_draw import HOLDER_DRONE, HOLDER_WALK
from realizer.realize_context import RawNote
from realizer.realize_degree import degree_in_key
from realizer.realize_follower import echo_follower
from realizer.realize_walk import walk_companion

Companion = Callable[[CompanionCtx], list[RawNote]]

_PITCH_CLASSES: int = 12


def _seat_root(*, root_pc: int, seat: int) -> int:
    """The chord ROOT pitch class placed in the octave NEAREST *seat* (the bass low seat); ties up."""
    delta: int = (root_pc - seat) % _PITCH_CLASSES
    if delta > _PITCH_CLASSES // 2:
        delta -= _PITCH_CLASSES
    return seat + delta


def tacet(ctx: CompanionCtx) -> list[RawNote]:
    """The solo/rest window: the companion is silent (S11). A held-nothing that never clashes."""
    return []


def drone(ctx: CompanionCtx) -> list[RawNote]:
    """The held-pedal companion: the surviving low seat (`carry.low_seat`) re-struck across the window
    -- `drone_bar` generalised into the holder socket (S2). A static pitch is oblique within its window, so it
    forms no parallel by motion there (D013), and its dissonances are pedal-exempt (R015 amended), so it takes no
    filter. Its ENTRY across a seam can parallel the previous span's close; nothing vetoes that -- a pedal span
    only logs its seam, against a pedal close (`seam_carry.seam_faults`), and the checker is the backstop
    (prelude_voices.md S4.7 "One seam carry")."""
    assert ctx.carry.low_seat is not None, (
        f"drone companion over [{ctx.win_start}, {ctx.win_end}) has no pinned low_seat in the carrier "
        f"token -- seat the pedal in the planner and thread it (the drone holds a FIXED pitch)"
    )
    pitch: int = ctx.carry.low_seat
    degree: int = degree_in_key(pitch=pitch, local_key=ctx.slot.local_key)
    return drone_bar(
        bar_start=ctx.win_start, bar_end=ctx.win_end, pedal_pitch=pitch, pedal_degree=degree,
    )


def root_kick(ctx: CompanionCtx) -> list[RawNote]:
    """The moving-root bass (s/violin-capriccio): THIS bar's chord root, placed in the bass low
    seat and re-struck SHORT on every beat -- the staccato note that launches each arpeggio turn.
    Unlike `walk` (voice-led nearest tone) it STATES the root, so the circle-of-fifths harmony is
    heard and D4's "the bass states the root" holds. Seats off the pinned low seat (`carry.low_seat`,
    else the cold-start `seat_hint`), so it stays in the bass instrument's compass."""
    # Anchor at the FIXED pedal seat, not the threaded low_seat: a kick bass STATES each root by
    # leaping to it around one low register, so it must not voice-lead (which drifts up round the
    # descending-fifths circle and off the instrument ceiling). seat_hint is the planner's pedal
    # pitch, already seated in the bass compass.
    seat: int | None = ctx.seat_hint if ctx.seat_hint is not None else ctx.carry.low_seat
    assert seat is not None, (
        f"root_kick over [{ctx.win_start}, {ctx.win_end}) has neither a seat_hint nor a threaded "
        f"low_seat -- the bass has nowhere to seat the root; seat the pedal pitch in the planner"
    )
    pitch: int = _seat_root(root_pc=ctx.slot.root_pc, seat=seat)
    degree: int = degree_in_key(pitch=pitch, local_key=ctx.slot.local_key)
    return root_kick_bar(
        bar_start=ctx.win_start, bar_end=ctx.win_end, root_pitch=pitch, root_degree=degree,
    )


_COMPANIONS: dict[str, Companion] = {
    HOLDER_DRONE: drone,
    "follower": echo_follower,
    HOLDER_WALK: walk_companion,
    "tacet": tacet,
    "root_kick": root_kick,
}


def companion_of(name: str) -> Companion:
    """Dispatch a companion by name (S2). Asserts it is bound (a fix-naming L021, like realize_figure)."""
    assert name in _COMPANIONS, (
        f"companion {name!r} has no holder (bound: {sorted(_COMPANIONS)}); add it to _COMPANIONS if a "
        f"new holder is genuinely needed -- never route to a silent default"
    )
    return _COMPANIONS[name]
