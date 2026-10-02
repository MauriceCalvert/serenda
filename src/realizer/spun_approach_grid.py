"""Over a phrase breath's APPROACH, no second-voice onset finer than the approach (stage M1w, the design C3's S5.4;
docs/Tier3_Design/breath_and_attention.md).

A moving second voice that keeps its own onsets over the breath's approach [P, t) -- the moving peer, and the leaping
bass's drawn bar -- strikes there on the approach rhythm's own grid at most: an onset whose offset from P is not a
whole number of the approach rhythm's shortest value is dropped. Where the approach moves in quavers the second
voice strikes on the quaver grid at most, so the composite slows into the landing; where the approach keeps the
cell's own rhythm nothing is removed. The breath's own role onsets (the landing, a hold, a carried rhythm) are BR's
(`realizer.spun_breath.role_table`) and are not read here. Off a breath every onset is kept.

Not "the skeleton only" over P: that would make an upper peer's step note into the landing a felt beat or more at
every breath and fire BR's carry switch -- one more homorhythmic beat at most upper-peer breaths, the "parallel
rhythms" he named (C3 S5.4).
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from realizer.spun_request import SpunWindow


def approach_grid(*, window: SpunWindow, onsets: Sequence[Fraction]) -> list[Fraction]:
    """*onsets* of *window* with every onset over the breath's approach finer than its rhythm removed (module
    docstring)."""
    touch = window.breath
    if touch is None:
        return list(onsets)
    breath = touch.breath
    unit: Fraction = min(touch.approach_rhythm)
    return [o for o in onsets
            if not breath.approach <= o < breath.landing or (o - breath.approach) % unit == 0]  # lawcheck: L028 a time offset on its own grid, one unit
