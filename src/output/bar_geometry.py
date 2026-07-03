"""Bar arithmetic with anacrusis (notation_output.md S10.5).

One authority for onset -> bar mapping across the notation layer. Without a
pickup, bar 1 starts at onset 0 (the .note convention). With one, bar 0 is
the IMPLICIT pickup measure occupying [0, anacrusis) -- notated as the TAIL
of a bar (its beat positions sit at the bar's end), and the FINAL bar is
shortened by the same amount so the piece's bar-sum stays whole.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class BarGeometry:
    metre:      tuple[int, int]
    total_bars: int              # numbered bars 1..total_bars (bar 0 = pickup)
    anacrusis:  Fraction         # whole-note pickup length; 0 = none

    def __post_init__(self) -> None:
        assert self.total_bars >= 1, f"total_bars {self.total_bars} < 1"
        assert Fraction(0) <= self.anacrusis < self.bar_len, (
            f"anacrusis {self.anacrusis} must lie in [0, bar length "
            f"{self.bar_len})"
        )

    @property
    def bar_len(self) -> Fraction:
        return Fraction(self.metre[0], self.metre[1])

    @property
    def first_bar(self) -> int:
        return 0 if self.anacrusis > 0 else 1

    @property
    def piece_end(self) -> Fraction:
        """Pickup + full bars + shortened final bar = total_bars whole bars."""
        return self.total_bars * self.bar_len

    def bar_of(self, onset: Fraction) -> int:
        """1-based bar at *onset* (0 = the pickup)."""
        assert Fraction(0) <= onset < self.piece_end, (
            f"onset {onset} outside the piece [0, {self.piece_end})"
        )
        if onset < self.anacrusis:
            return 0
        return int((onset - self.anacrusis) / self.bar_len) + 1

    def bar_start(self, bar: int) -> Fraction:
        assert self.first_bar <= bar <= self.total_bars, (
            f"bar {bar} outside [{self.first_bar}, {self.total_bars}]"
        )
        if bar == 0:
            return Fraction(0)
        return self.anacrusis + (bar - 1) * self.bar_len

    def bar_length_of(self, bar: int) -> Fraction:
        """Actual length: the pickup and the final bar may be short."""
        if bar == 0:
            return self.anacrusis
        if bar == self.total_bars and self.anacrusis > 0:
            return self.bar_len - self.anacrusis
        return self.bar_len

    def offset_in_bar(self, onset: Fraction) -> Fraction:
        """Metric position within the bar. Pickup notes sit at the END of
        their notional bar (a 4/4 quaver pickup is beat 4-and), so beat-
        revealing splits and beaming read the true metric placement."""
        bar: int = self.bar_of(onset)
        if bar == 0:
            return self.bar_len - self.anacrusis + onset
        return onset - self.bar_start(bar)
