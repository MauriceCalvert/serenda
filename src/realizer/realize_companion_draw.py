"""WHICH companion holds under the runner -- drawn, not hardcoded (T7).

`realize_span` called `drone_bar` directly, so the holder was a drone **100% of the time**,
chosen by the call site rather than by anything musical. `planner_authority_measurements.md`
S9 measured what Bach actually does underneath a `D.pedal`, and the drone is not the wrong
RATE -- it is the wrong COMPANION:

    In Bach's two-voice D.pedal spans the LOWER VOICE MOVES 93.3% of the time and holds
    6.7%. Its note values are quaver 39.6% / crotchet 31.1% / semiquaver 27.9%, and MINIM
    0.7%. Across all textures, 84.4% of pedal spans have NO voice sustaining anything at all.

So `D.pedal` is a harmonic PROLONGATION, not a held note, and realising it as a drone is a
category error. The measurement is cited here rather than left upstream because a number
with its provenance beside it is a measurement, and the same number bare is the authored
constant D018 forbids.

**Not a rate fix.** Re-tuning `_DRONE_STRIKE` would correct the 6.7% and leave the 93.3%
untouched -- reaching for a rate knob when the CHOICE is wrong is the fourth hard stop.

**A005: the executor draws no RNG.** Realisation is deterministic (the humanisation pass is
the one sanctioned exception), so this is not a random choice. It is the VM's existing
distribution kernel -- a `Dist` walked by `Locus.stream_index`, exactly as currency, contour,
direction, run length and axis are resolved. Same index, same companion, for ever.

**The pick is PLANNED** (prelude_voices.md S4.6, S1.0 C6): the texture planner draws each pedal span's
holder per bar through `planned_holders` at the span's own Locus and stamps it on the span
(`SpanTexture.holder_by_bar`); the render reads that, asserting the phrase index and the start bar
are its own, and draws nothing. This module is the one kernel both call.
"""
from __future__ import annotations

from realizer.realize_context import KIND_COMPANION, Locus
from realizer.realize_dist import Dist

# planner_authority_measurements.md S9: the pedal-span lower voice MOVES 93.3%, holds 6.7%.
# Rounded to integers because `Dist` requires weights in 1..100 summing to 100 (a mined
# distribution is apportioned over 100 slots, not sampled). Keys ascending, as Dist asserts.
HOLDER_DRONE: str = "drone"
HOLDER_WALK: str = "walk"
COMPANION_UNDER_PEDAL: Dist = Dist(pairs=((HOLDER_DRONE, 7), (HOLDER_WALK, 93)))


def draw_companion(*, locus: Locus, ordinal: int) -> str:
    """The companion for this bar of a pedal span: `walk` 93 times in 100, `drone` 7.

    Deterministic and index-driven, so the mined proportion reproduces finite-exact over the
    span (S6.1) and the same seed renders the same music (A005).
    """
    return str(COMPANION_UNDER_PEDAL.pick(
        index=locus.stream_index(kind=KIND_COMPANION, ordinal=ordinal)))


def planned_holders(*, locus: Locus, bars: int) -> tuple[str, ...]:
    """A pedal span's holder class for every bar, drawn at plan time by the SAME pick the render made at
    bar time (`draw_companion`, ordinal = the bar's index in the span): the planner's `holder_by_bar`
    (S1.0 C6), which the render now reads instead of drawing."""
    return tuple(draw_companion(locus=locus, ordinal=i) for i in range(bars))
