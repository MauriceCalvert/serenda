"""Per-window NUMBERS for the prelude break-grammar mine (prelude_break_plan.md S5.2).

`form_windows.window_stat` measures the same quantities and exposes only a formatted digest
line; the break mine needs them as numbers, per piece, over the window's REAL bar count (the
digest divides every window by WIN_BARS, so a short final window under-counts: 1533's b33-35
prints 15.8 for 21.0). Pure over already-rebarred rows; the digest's own definitions are kept
so the two readings agree: treble/bass are the highest- and lowest-MEAN streams (#0256), and
homorhythm is the share of the busiest stream's onsets that coincide with another stream's.

The window's CURRENCY is the fastest duration CLASS carrying at least `CURRENCY_FLOOR_SHARE`
of the window's onsets. The digest reports the single shortest duration, so one grace note
(0.0052 wn in 1533's last bars) makes a window a 64th window there; a currency the ear hears
is a class a run is written in. A triplet 16th (1/24 wn, the 12/8 sextuplet of BWV 856) is
its own class between the 16th and the 32nd because the staircase 856 climbs passes through
it; "8th" is the 8th-or-slower floor.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from analysis.form.form_windows import WIN_BARS
from analysis.io.corpus_reader import Row, voices

CURRENCY_FLOOR_SHARE: float = 0.10
# (class name, shortest whole-note duration still in the class); slowest first, the last
# class is the floor every faster value clamps to.
CURRENCY_CLASSES: tuple[tuple[str, float], ...] = (
    ("8th", 1 / 8), ("16th", 1 / 16), ("16th_triplet", 1 / 24), ("32nd", 0.0),
)
_DURATION_TOL: float = 1e-4


@dataclass(frozen=True)
class WindowNumbers:
    lo: int              # first bar, 1-based inclusive
    hi: int              # last bar, inclusive
    notes_per_bar: float
    treble: int          # onsets of the highest-mean stream (0 never: a window has notes)
    bass: int            # onsets of the lowest-mean stream; 0 when the window holds one stream
    homorhythm: float
    currency: str        # a CURRENCY_CLASSES name


def currency_index(duration: float) -> int:
    """The class a single duration belongs to (index into CURRENCY_CLASSES)."""
    assert duration >= 0.0, f"currency_index: a negative duration {duration!r} is not a note"
    for index, (_name, shortest) in enumerate(CURRENCY_CLASSES):
        if duration >= shortest - _DURATION_TOL:
            return index
    raise AssertionError(f"currency_index: {duration!r} below the 0.0 floor class")


def currency_class(durations: list[float]) -> str:
    """The fastest class carrying at least CURRENCY_FLOOR_SHARE of `durations`."""
    assert durations, "currency_class: a window with no onsets has no currency"
    counts: Counter = Counter(currency_index(d) for d in durations)
    floor: float = CURRENCY_FLOOR_SHARE * len(durations)
    for index in range(len(CURRENCY_CLASSES) - 1, -1, -1):
        if counts[index] >= floor:
            return CURRENCY_CLASSES[index][0]
    raise AssertionError("currency_class: no class reaches the floor share -- impossible")


def faster(a: str, b: str) -> bool:
    """True when currency class `a` is a faster (shorter) note value than `b`."""
    names = [name for name, _shortest in CURRENCY_CLASSES]
    assert a in names and b in names, f"faster: unknown currency class in ({a!r}, {b!r})"
    return names.index(a) > names.index(b)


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
