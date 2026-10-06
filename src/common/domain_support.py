"""The STRUCK SUPPORT under a running line (docs/Tier3_Design/toccata.md S6d.2 item 5, S6d.3): the Adagio
opening's texture, and the chord technique's producer (S4).

`SupportDraw` is ONE mined `adagio_opening` witness row taken whole: its RATES only (strikes and chord sizes per
bar, the runner's onsets per bar, its smallest gap above the support), never its notes. `SupportPlan` is the plan
the section planner builds from it over the span's grid: one STRIKE per harmony slot, its bass and its candidate
chord members. The members are CANDIDATES: the render certifies each against the runner it plans over them and
drops (and traces) a member that fails (`realizer.realize_support`).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class SupportDraw:
    witness: str                            # the adagio_opening row drawn, e.g. "BWV 915/1"
    bars: int
    struck_per_bar: tuple[int, ...]         # chord strikes in each bar
    struck_sizes: tuple[int, ...]           # every struck chord's size on the merged surface (runner included)
    runner_onsets_per_bar: tuple[int, ...]
    runner_gap_min: int                     # the runner's smallest gap above the support's sounding top
    runner_gap_max: int                     # the population's largest: the runner never sounds further above

    def __post_init__(self) -> None:
        assert len(self.struck_per_bar) == self.bars == len(self.runner_onsets_per_bar), (
            f"support {self.witness}: one count per bar ({self.bars}) in {self.struck_per_bar}, "
            f"{self.runner_onsets_per_bar}")
        assert len(self.struck_sizes) == sum(self.struck_per_bar), (
            f"support {self.witness}: one size per struck chord, got {self.struck_sizes} for {self.struck_per_bar}")
        assert 1 <= self.runner_gap_min < self.runner_gap_max, (
            f"support {self.witness}: runner gaps {self.runner_gap_min}-{self.runner_gap_max} must be positive and "
            f"widen")


@dataclass(frozen=True)
class Strike:
    """One support attack: its bass and candidate members, all struck together and held to the next strike."""

    onset: Fraction
    duration: Fraction
    bass: int                               # natural MIDI
    members: tuple[int, ...]                # candidate chord members above the bass, ascending (0-2)

    def __post_init__(self) -> None:
        assert self.duration > 0, f"strike at {self.onset}: duration {self.duration} must be positive"
        assert all(m > self.bass for m in self.members) and list(self.members) == sorted(set(self.members)), (
            f"strike at {self.onset}: members {self.members} must ascend strictly above the bass {self.bass}")


@dataclass(frozen=True)
class SupportPlan:
    draw: SupportDraw
    strikes: tuple[Strike, ...]
    values: tuple[Fraction, ...]            # the runner's note value per bar of the span

    def window(self, *, k: int, hand: tuple[int, int], ceiling: int) -> tuple[int, int]:
        """The runner's window over strike *k*: from the drawn row's smallest gap above the strike's top to the
        population's largest (Bach's runner stays near its support: S6c.4 Q4, 2-18 semitones over 58/58 attacks), inside
        the runner's *hand* and under its planning *ceiling*. Where the hand's lowest key lifts the floor (a lone low
        bass under the right hand), the window keeps that gap range as its WIDTH: Bach's support always carries
        inner notes the runner is measured against, a single struck bass does not, and the first build's runner got
        a window of five notes there. The plan reads the last strike's to seat the close (S6d.2 item 8)."""
        top: int = max((self.strikes[k].bass,) + self.strikes[k].members)
        lo: int = max(top + self.draw.runner_gap_min, hand[0])
        width: int = self.draw.runner_gap_max - self.draw.runner_gap_min
        return lo, max(lo, min(max(top + self.draw.runner_gap_max, lo + width), ceiling, hand[1]))

    def __post_init__(self) -> None:
        assert self.strikes and len(self.values) == self.draw.bars and all(v > 0 for v in self.values), (
            f"support {self.draw.witness}: strikes {len(self.strikes)}, values {self.values} for {self.draw.bars} bars")
        assert all(a.onset + a.duration <= b.onset for a, b in zip(self.strikes, self.strikes[1:])), (
            f"support {self.draw.witness}: strikes overlap -- a strike holds to the next, never past it")
