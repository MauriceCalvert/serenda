"""Per-window NUMBERS for the prelude break-grammar mine (prelude_break_plan.md S5.2).

`form_windows.window_stat` measures the same quantities and exposes only a formatted digest
line; the break mine needs them as numbers, per piece, over the window's REAL bar count (the
digest divides every window by WIN_BARS, so a short final window under-counts: 1533's b33-35
prints 15.8 for 21.0). Pure over already-rebarred rows; the digest's own definitions are kept
so the two readings agree: treble/bass are the highest- and lowest-MEAN streams (#0256), and
homorhythm is the share of the busiest stream's onsets that coincide with another stream's.

The window's CURRENCY is `common.currency.currency_class` over the window's onsets: the fastest
duration CLASS carrying at least its floor share. The digest reports the single shortest
duration, so one grace note (0.0052 wn in 1533's last bars) makes a window a 64th window there;
a currency the ear hears is a class a run is written in. The definition lives in `common` because
the Bach-finals vocabulary measures a close's currency with it too, and the two must agree.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.form.form_windows import WIN_BARS
from analysis.io.corpus_reader import Row, voices
from common.currency import currency_class


@dataclass(frozen=True)
class WindowNumbers:
    lo: int              # first bar, 1-based inclusive
    hi: int              # last bar, inclusive
    notes_per_bar: float
    treble: int          # onsets of the highest-mean stream (0 never: a window has notes)
    bass: int            # onsets of the lowest-mean stream; 0 when the window holds one stream
    homorhythm: float
    currency: str        # a common.currency.CURRENCY_NAMES name


def window_numbers(*, win: list[Row], lo: int, hi: int) -> WindowNumbers:
    """One window's numbers. A single-stream window reports bass 0 and homorhythm 0."""
    assert win, f"window_numbers: bars {lo}-{hi} hold no notes"
    assert hi >= lo, f"window_numbers: bars {lo}-{hi} are not a window"
    streams = sorted(voices(win).values(), key=lambda v: sum(r.midi for r in v) / len(v))
    busiest = max(streams, key=len)
    others = {round(r.offset, 4) for v in streams if v is not busiest for r in v}
    homo: float = sum(1 for r in busiest if round(r.offset, 4) in others) / len(busiest)
    return WindowNumbers(
        lo=lo, hi=hi, notes_per_bar=round(len(win) / (hi - lo + 1), 2),
        treble=len(streams[-1]), bass=len(streams[0]) if len(streams) > 1 else 0,
        homorhythm=round(homo, 3), currency=currency_class([r.duration for r in win]),
    )


def piece_windows(*, rows: list[Row], max_bar: int) -> list[WindowNumbers]:
    """The piece cut into WIN_BARS-bar windows from bar 1; the last may be short."""
    assert max_bar >= 1, f"piece_windows: max_bar {max_bar} is not a bar"
    out: list[WindowNumbers] = []
    for lo in range(1, max_bar + 1, WIN_BARS):
        hi: int = min(lo + WIN_BARS - 1, max_bar)
        out.append(window_numbers(win=[r for r in rows if lo <= r.bar <= hi], lo=lo, hi=hi))
    return out
