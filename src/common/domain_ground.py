"""An exact repeating line reserved by the formal planner."""

from dataclasses import dataclass
from fractions import Fraction

from common.domain_chordal import Line


@dataclass(frozen=True)
class PlannedGround:
    voice: int
    start: Fraction
    period: Fraction
    cycles: int
    motif: Line  # offsets relative to a single cycle

    def __post_init__(self) -> None:
        assert self.voice >= 0 and self.start >= 0, "ground needs a valid voice and onset"
        assert self.period > 0 and self.cycles >= 3, "ground needs at least three positive cycles"
        assert len({pitch for _, _, pitch in self.motif}) >= 2, "ground must move between pitches"
        assert all(0 <= onset < onset + duration <= self.period for onset, duration, _ in self.motif), (
            "every ground event must lie inside its cycle")
        assert all(a[0] + a[1] <= b[0] for a, b in zip(self.motif, self.motif[1:])), (
            "ground events must be ordered and monophonic")

    @property
    def end(self) -> Fraction:
        return self.start + self.period * self.cycles

    def overlaps(self, onset: Fraction, duration: Fraction) -> bool:
        return onset < self.end and self.start < onset + duration

    def events(self) -> Line:
        return tuple((self.start + cycle * self.period + onset, duration, pitch)
                     for cycle in range(self.cycles) for onset, duration, pitch in self.motif)
