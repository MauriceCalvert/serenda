"""The STRUCK SUPPORT under a running line (docs/Tier3_Design/toccata.md S6d.2 item 5, S6d.3): the Adagio
opening's texture, and the chord technique's producer (S4).

`SupportDraw` is ONE mined `adagio_opening` witness row taken whole: its RATES only (strikes and chord sizes per
bar, the runner's onsets per bar, its smallest gap above the support, the inner parts' value, the runner's arch),
never its notes. `SupportPlan` is the plan the section planner builds from it over the span's grid: one STRIKE per
harmony slot, its bass and -- on a two-part support -- its candidate chord members, which the render certifies
against the runner it plans over them, dropping (and tracing) a member that fails (`realizer.realize_support`). On a
support with INNER PARTS (S6e) the members are voices instead: one `InnerLine` per inner part, planned whole.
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
    runner_gap_median: int                  # the row's usual gap: the hands reserve it for the run (S6h.6)
    inner_value: Fraction                   # the inner parts' note value (the walking part's rate, S6e.4 item 4)
    runner_apex_at: float                   # where the runner's apex falls, as a share of the span
    runner_start_height: float              # where its first note sits in its compass (0 lowest, 1 the apex)

    def __post_init__(self) -> None:
        assert 0 < self.inner_value <= 1 and 0.0 <= self.runner_apex_at <= 1.0 \
            and 0.0 <= self.runner_start_height <= 1.0, (
            f"support {self.witness}: inner value {self.inner_value} must be a note value, apex share "
            f"{self.runner_apex_at} and start height {self.runner_start_height} shares in [0, 1]")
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
class InnerLine:
    """One INNER PART of a support (S6e): its notes, (onset, duration, MIDI) in time order, back to back or with
    rests between, never overlapping (D008)."""

    part: int
    notes: tuple[tuple[Fraction, Fraction, int], ...]

    def __post_init__(self) -> None:
        assert self.notes and all(d > 0 for _o, d, _p in self.notes), (
            f"inner part {self.part}: notes {self.notes} must be non-empty with positive durations")
        assert all(a[0] + a[1] <= b[0] for a, b in zip(self.notes, self.notes[1:])), (
            f"inner part {self.part}: notes overlap -- a part sounds one note at a time (D008)")

    def top_in(self, *, start: Fraction, end: Fraction) -> int | None:
        """The highest pitch the part sounds inside [start, end), None where it is silent there."""
        inside: list[int] = [p for o, d, p in self.notes if o < end and o + d > start]
        return max(inside) if inside else None


@dataclass(frozen=True)
class SupportPlan:
    draw: SupportDraw
    strikes: tuple[Strike, ...]
    values: tuple[Fraction, ...]            # the runner's note value per bar of the span
    inner: tuple[InnerLine, ...] = ()       # the inner parts, top first; none on a two-part support
    lead_from: int | None = None            # the top's last pitch before the span (T2's approach, S6h.3): its arch
                                            # starts there

    def top(self, *, k: int) -> int:
        """The support's sounding top over strike *k*: its bass, members and every inner note sounding there."""
        s: Strike = self.strikes[k]
        tops = [t for t in (line.top_in(start=s.onset, end=s.onset + s.duration) for line in self.inner)
                if t is not None]
        return max([s.bass, *s.members, *tops])

    def window(self, *, k: int, hand: tuple[int, int], ceiling: int) -> tuple[int, int]:
        """The runner's window over strike *k*: from the drawn row's smallest gap above the support's sounding top
        (`top`: the alto, where there are inner parts, S6e) to the population's largest (Bach's runner stays near its
        support: S6c.4 Q4, 2-18 semitones over 58/58 attacks), inside the runner's *hand* and under its planning
        *ceiling*. Where the hand's lowest key lifts the floor (a lone low bass under the right hand), the window keeps
        that gap range as its WIDTH: Bach's support always carries inner notes the runner is measured against, a
        single struck bass does not, and the first build's runner got a window of five notes there. The plan reads
        the last strike's to seat the close (S6d.2 item 8)."""
        top: int = self.top(k=k)
        lo: int = max(top + self.draw.runner_gap_min, hand[0])
        width: int = self.draw.runner_gap_max - self.draw.runner_gap_min
        return lo, max(lo, min(max(top + self.draw.runner_gap_max, lo + width), ceiling, hand[1]))

    def __post_init__(self) -> None:
        assert self.strikes and len(self.values) == self.draw.bars and all(v > 0 for v in self.values), (
            f"support {self.draw.witness}: strikes {len(self.strikes)}, values {self.values} for {self.draw.bars} bars")
        assert all(a.onset + a.duration <= b.onset for a, b in zip(self.strikes, self.strikes[1:])), (
            f"support {self.draw.witness}: strikes overlap -- a strike holds to the next, never past it")
