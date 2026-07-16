"""The bar-budget run-packing loop (recipe_driven_realizer.md S4.7 / S5.0).

`pack_runs` tiles successive runs from `bar_start` until the remaining budget is below one grain,
re-resolving currency/contour/run-length at each run's ordinal (consecutive per-span indexing,
S6.1). Each run starts where the previous ended; the last run truncates at bar_end (R016, in the
primitive); sub-grain residue is left as a trailing REST (never a stretched note -- D008: construct
correct, do not repair). Deterministic; no RNG (A005).
"""
from __future__ import annotations

from dataclasses import replace

from theory.sg_constants import VALID_DURATIONS

from realizer.realize_context import RawNote, Realizer, RealizeCtx

_MIN_GRAIN = min(VALID_DURATIONS)      # the finest engraveable note (1/16); residue below it = a rest


def pack_runs(*, ctx: RealizeCtx, make_run: Realizer) -> tuple[list[RawNote], int]:
    """Fill the bar [ctx.bar_start, ctx.bar_end) with tiled runs of `make_run`. Returns the
    packed notes AND the number of runs packed, so the caller advances the per-span run ordinal
    CONSECUTIVELY across bars (the finite-exact indexing property, S6.1)."""
    out: list[RawNote] = []
    cursor = ctx.bar_start
    ordinal = ctx.run_ordinal0
    notes_before = ctx.notes_before                                 # the bar-global note index
    max_runs = int((ctx.bar_end - ctx.bar_start) / _MIN_GRAIN) + 2   # L011 iteration bound
    for _ in range(max_runs):
        if ctx.bar_end - cursor < _MIN_GRAIN:
            break
        run = make_run(replace(ctx, bar_start=cursor, run_ordinal0=ordinal, notes_before=notes_before))
        if not run:
            break
        out.extend(run)
        cursor = max(onset + duration for onset, duration, _m, _g in run)
        ordinal += 1
        notes_before += len(run)
    return out, ordinal - ctx.run_ordinal0
