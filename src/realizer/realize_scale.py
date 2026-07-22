"""The `scale` runner primitive -- F.scale (recipe_driven_realizer.md S5.2).

ONE run: N consecutive DIATONIC positions stepping one direction (|delta| <= a whole tone), so the
run re-DETECTs as F.scale. N and grain come from the mined recipe; the mined `direction` sets the
sign. The first note is the bar chord's root (a chord tone), so no dissonance is leapt into (R015).
Every pitch is an EXPLICIT diatonic position (L025); the last note truncates at bar_end (R016).
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import degree_of_pos
from realizer.realize_resolve import resolve_currency, resolve_direction, resolve_run_len


def realize_scale(ctx: RealizeCtx) -> list[RawNote]:
    """Realize one F.scale run at `ctx.bar_start`, stepping from the chord root."""
    n = resolve_run_len(ctx=ctx)
    denom = resolve_currency(ctx=ctx)
    step = -1 if resolve_direction(ctx=ctx) == "down" else 1
    grain = Fraction(1, denom)
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n):
        if onset >= ctx.bar_end:
            break
        pos = ctx.fig_base_pos + step * k              # base_pos is the chord root (a chord tone)
        duration = min(grain, ctx.bar_end - onset)
        out.append((onset, duration, ctx.roles.pos_midi(pos), degree_of_pos(pos=pos)))
        onset += grain
    return out
