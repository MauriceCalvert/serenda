"""The A001 figure-primitive dispatch table (recipe_driven_realizer.md S4.6).

`realize_figure` dispatches a run to its primitive by the mined `realize` string -- a declarative
table lookup, never an if-chain (A001/A002: one engine, per-figure behaviour is data). `suspend`
(the cadence engine's job) and `state_subject` (whole-span delegation to render_spun_span) are
deliberately NOT here -- reaching them per-run is a routing bug, so the assert fails loud (L021).
"""
from __future__ import annotations

from realizer.realize_broken_chord import realize_broken_chord
from realizer.realize_context import RawNote, Realizer, RealizeCtx
from realizer.realize_hold import realize_hold
from realizer.realize_osc_axis import realize_osc_axis
from realizer.realize_scale import realize_scale

_REALIZERS: dict[str, Realizer] = {
    "broken_chord": realize_broken_chord,
    "scale": realize_scale,
    "hold": realize_hold,
    # oscillate -> the DIATONIC subfamily (F.osc_axis, bariolage). The NARROW chromatic subfamily
    # (F.trill/turn/neighbour, reach 1-2 st) needs realize_neighbour (final-MIDI, out-of-stream,
    # S7.3) -- deferred; a bariolage genre schedules osc_axis-reach recipes, so this stands (S5.3).
    "oscillate": realize_osc_axis,
    # "state_subject" delegates the WHOLE span to render_spun_span (realize_span), not per-run.
    # "suspend" routes to the cadence engine (S7.5), never here.
}


def realize_figure(ctx: RealizeCtx) -> list[RawNote]:
    """Dispatch one run to its primitive. Asserts the primitive is bound (a fix-naming L021)."""
    assert ctx.recipe.realize in _REALIZERS, (
        f"figure {ctx.recipe.name!r} realizes {ctx.recipe.realize!r}, which has no per-run realizer "
        f"(bound: {sorted(_REALIZERS)}). state_subject delegates whole-span; suspend is the cadence "
        f"engine's; add the primitive to _REALIZERS if a new note-maker is genuinely needed."
    )
    return _REALIZERS[ctx.recipe.realize](ctx)
