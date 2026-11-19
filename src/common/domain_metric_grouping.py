"""A local grouping of attacks over an unchanged notated metre."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class MetricGrouping:
    """Articulate the listed parts by group starts over [start, end), in whole notes."""

    start: Fraction
    end: Fraction
    group_starts: tuple[Fraction, ...]
    parts: tuple[int, ...]
    detached_gate: Fraction

    def __post_init__(self) -> None:
        assert 0 <= self.start < self.end, "a grouping needs a positive window"
        assert (self.group_starts and self.group_starts[0] == self.start
                and self.group_starts[-1] < self.end
                and tuple(sorted(set(self.group_starts))) == self.group_starts), (
                    "group starts must be unique, ordered and begin at the window start")
        assert self.parts and tuple(sorted(set(self.parts))) == self.parts and self.parts[0] >= 0, (
            "grouping parts must be unique, ordered and nonnegative")
        assert 0 < self.detached_gate < 1, "the detached gate must shorten an attack"


def hemiola(*, start: Fraction, pulse: Fraction, part: int, detached_gate: Fraction) -> MetricGrouping:
    """Three groups of two pulses across two bars of three pulses."""
    return MetricGrouping(start, start + 6 * pulse, tuple(start + k * pulse for k in (0, 2, 4)),
                          (part,), detached_gate)
