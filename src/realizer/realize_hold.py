"""The `hold` primitive -- F.hold, the holder/frame line (recipe_driven_realizer.md S5.4).

1-2 chord tones per bar sustained at a frame note-value (denom <= FRAME_DENOM), the slow line a
runner braids against (R.roleBraid). Voice-agnostic (D011): the register is the caller's role, not
this primitive's. This is the MOVING support (the chord follows the harmony); a fixed drone (a
held pedal degree) is the `_drone` companion instead (realize_companion), not this.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import chord_tone_pos, degree_of_pos
from realizer.realize_resolve import resolve_currency, resolve_run_len


def realize_hold(ctx: RealizeCtx) -> list[RawNote]:
    """Realize one F.hold run: 1-2 sustained chord tones from `ctx.bar_start`."""
    n = resolve_run_len(ctx=ctx)
    denom = resolve_currency(ctx=ctx)
    grain = Fraction(1, denom)
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n):
        if onset >= ctx.bar_end:
            break
        pos = chord_tone_pos(base_pos=ctx.fig_base_pos, rung=k, slot=ctx.slot)   # the third, then the fifth (the root is the bass's, D4)
        duration = min(grain, ctx.bar_end - onset)
        out.append((onset, duration, ctx.roles.pos_midi(pos), degree_of_pos(pos=pos)))
        onset += grain
    return out
