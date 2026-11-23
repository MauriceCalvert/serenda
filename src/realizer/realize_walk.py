"""The walking-bass companion (line_engine_socket.md S11 -- built after the follower).

Same socket, a different companion: a voice-led holder that moves by the SMALLEST clean step from
the previous seat, with no echo term (the follower's dialogue) -- a walking line, not an answer. One
clean own-side chord tone per window, minimising motion from `carry.low_seat` (the surviving bass) or
the seam, through the SAME `find_pair_parallels` filter (widen-or-throw) the follower uses (A007). A
finer per-beat strike grain is the deferred elaboration; one voice-led tone per window is its floor.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_context import RawNote
from realizer.realize_degree import degree_in_key
from realizer.realize_parallel_filter import clean_own_side

_WALK_INTENSITIES: frozenset[str] = frozenset({"moving", "held"})


def walk_companion(ctx: CompanionCtx) -> list[RawNote]:
    """The walking companion's note for ONE window: the clean own-side chord tone nearest the previous
    seat, held across the window (ties -> lower rung). Prev seat = the surviving low seat, else the
    seam, else the lead as a cold anchor. Companion-EXEMPT from assert_run_realizes (like the drone)."""
    assert ctx.intensity in _WALK_INTENSITIES, (
        f"walk_companion got intensity {ctx.intensity!r}; the walk is {sorted(_WALK_INTENSITIES)}"
    )
    lead_window: list[RawNote] = ctx.partner_notes()
    assert lead_window, (
        f"walk_companion has no committed lead in window [{ctx.win_start}, {ctx.win_end}) -- the runner "
        f"must be placed before the walk (the driver commits `placed[lead]` first)"
    )
    prev: int = ctx.carry.low_seat if ctx.carry.low_seat is not None else (
        ctx.carry.seam_foll if ctx.carry.seam_foll is not None else lead_window[0][2]
    )
    clean: list[int] = clean_own_side(
        chord_pcs=ctx.slot.chord_pcs, anchor=prev, is_upper=ctx.roles.is_upper,
        win_start=ctx.win_start, win_end=ctx.win_end, lead_window=lead_window,
        prior_lead=ctx.carry.prev_lead, prior_foll=ctx.carry.low_seat, band=ctx.band,
    )
    rung: int = min(clean, key=lambda m: (abs(m - prev), m))
    span: Fraction = ctx.win_end - ctx.win_start
    degree: int = degree_in_key(pitch=rung, local_key=ctx.slot.local_key)
    return [(ctx.win_start, span, rung, degree)]
