"""ControlCurve: the time-within-note expressive dimension (perf-render spec 1).

A piecewise-linear control expressed as breakpoints, not dense samples. The
value is abstract intensity in [0, 1]; the target adapter maps it to a concrete
MIDI range (a velocity sampled at onset for a plucked target, a CC stream for a
sustained one). A single breakpoint is a constant curve -- that is how the
keyboard's "one value" is expressed in the general type, the unification the
whole performance-render design turns on.

See docs/Tier3_Design/performance_render_model.md and
docs/Tier4_Specs/performance_render.md.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple


class Breakpoint(NamedTuple):
    """One breakpoint of a ControlCurve: an `onset` in whole-note units and a
    `value` of abstract intensity in [0.0, 1.0] (L015: a named pair, not a bare
    tuple)."""

    onset: Fraction
    value: float


@dataclass(frozen=True)
class ControlCurve:
    """A piecewise-linear control over whole-note time.

    `points` MUST be non-empty and strictly increasing in `onset`, with every
    `value` in [0.0, 1.0]. The invariants are asserted at construction so a
    malformed curve never reaches the emitter (CLAUDE.md Coding: throw where the
    fix is obvious)."""

    points: tuple[Breakpoint, ...]

    def __post_init__(self) -> None:
        assert self.points, (
            "ControlCurve.points must be non-empty; a single breakpoint is a "
            "constant curve (the keyboard's one sampled value)"
        )
        prev: Fraction | None = None
        for bp in self.points:
            assert 0.0 <= bp.value <= 1.0, (
                f"ControlCurve value {bp.value} at onset {bp.onset} is outside "
                f"[0.0, 1.0]; the curve is abstract intensity in [0, 1] and the "
                f"target maps it to a MIDI range"
            )
            assert prev is None or bp.onset > prev, (
                f"ControlCurve.points must be strictly increasing in onset; "
                f"onset {bp.onset} does not exceed the previous onset {prev}"
            )
            prev = bp.onset

    def sample(self, t: Fraction) -> float:
        """Value at `t` by linear interpolation between breakpoints; held flat
        before the first breakpoint and after the last. A single-breakpoint
        curve is constant everywhere."""
        points: tuple[Breakpoint, ...] = self.points
        first: Breakpoint = points[0]
        if t <= first.onset:
            return first.value
        last: Breakpoint = points[-1]
        if t >= last.onset:
            return last.value
        for left, right in zip(points, points[1:]):
            if t <= right.onset:
                span: Fraction = right.onset - left.onset  # > 0 by invariant
                ratio: float = float((t - left.onset) / span)
                return left.value + ratio * (right.value - left.value)
        return last.value  # unreachable: the t >= last.onset guard covers it


def constant_curve(value: float, onset: Fraction = Fraction(0)) -> ControlCurve:
    """A constant (single-breakpoint) curve -- the keyboard's degenerate case,
    where a flat curve and a shaped curve collapse to the same sampled value."""
    return ControlCurve(points=(Breakpoint(onset=onset, value=value),))
