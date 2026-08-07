"""The `oscillate` primitive, diatonic subfamily -- F.osc_axis (recipe_driven_realizer.md S5.3).

ONE run: a fixed AXIS chord tone alternates with an OFF-axis chord tone a third/fifth away (the
mined `axis_interval` reach, in SEMITONES), the axis recurring on alternate onsets so `osc_mask`
claims it and DETECT re-labels F.osc_axis (bariolage / broken-third -- the corpus's dominant
oscillate idiom). Natural-midi throughout (no chromatic neighbour -- that narrow subfamily,
F.trill/turn/neighbour, is realize_neighbour, out-of-stream, deferred). Dark on preludes; first
exercised by a bariolage genre (Phase 2). Every pitch is an EXPLICIT ladder position (L025).
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import chord_tone_pos, degree_of_pos
from realizer.realize_resolve import resolve_axis, resolve_currency, resolve_run_len

_OFF_RUNGS: tuple[int, ...] = (1, 2, 3)     # candidate off-axis chord tones (3rd / 5th / octave)


def _off_axis_pos(*, ctx: RealizeCtx, axis_midi: int, reach: int) -> int:
    """The chord tone whose interval from the axis best matches the mined reach (semitones)."""
    return min(
        (chord_tone_pos(base_pos=ctx.fig_base_pos, rung=r, slot=ctx.slot) for r in _OFF_RUNGS),
        key=lambda pos: abs(ctx.roles.pos_midi(pos) - axis_midi - reach),
    )


def realize_osc_axis(ctx: RealizeCtx) -> list[RawNote]:
    """Realize one F.osc_axis run: axis / off-axis alternation from `ctx.bar_start`."""
    n = resolve_run_len(ctx=ctx)
    denom = resolve_currency(ctx=ctx)
    grain = Fraction(1, denom)
    axis_pos = ctx.fig_base_pos
    axis_midi = ctx.roles.pos_midi(axis_pos)
    off_pos = _off_axis_pos(ctx=ctx, axis_midi=axis_midi, reach=resolve_axis(ctx=ctx))
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n):
        if onset >= ctx.bar_end:
            break
        pos = axis_pos if k % 2 == 0 else off_pos       # axis recurs on alternate onsets (osc_mask)
        duration = min(grain, ctx.bar_end - onset)
        out.append((onset, duration, ctx.roles.pos_midi(pos), degree_of_pos(pos=pos)))
        onset += grain
    return out
