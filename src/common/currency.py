"""The surface CURRENCY: the note-value class a passage is written in.

A passage's currency is the fastest duration CLASS carrying at least `CURRENCY_FLOOR_SHARE` of
its onsets. The single shortest duration is not it: one grace note (0.0052 wn in the last bars
of movement 1533, BWV 850) would make a passage a 64th passage, while a currency the ear hears is a class a run
is written in. A triplet 16th (1/24 wn, the 12/8 sextuplet of BWV 856) is its own class between
the 16th and the 32nd because the staircase 856 climbs passes through it; "8th" is the
8th-or-slower floor and "32nd" the 32nd-or-faster ceiling.

One definition, two readers that must agree: the prelude break-grammar mine
(`analysis.form.break_windows`, a window's currency) and the Bach-finals vocabulary
(`tools/research/extract_bach_finals.py`, the currency of the body a final closes and of the close
itself), which the running-final draw compares against the piece's own running note value
(`cadence.finals_surface`).
"""
from collections import Counter

CURRENCY_FLOOR_SHARE: float = 0.10
# (class name, shortest whole-note duration still in the class); slowest first, the last
# class is the floor every faster value clamps to.
CURRENCY_CLASSES: tuple[tuple[str, float], ...] = (
    ("8th", 1 / 8), ("16th", 1 / 16), ("16th_triplet", 1 / 24), ("32nd", 0.0),
)
CURRENCY_NAMES: tuple[str, ...] = tuple(name for name, _shortest in CURRENCY_CLASSES)
_DURATION_TOL: float = 1e-4


def currency_index(duration: float) -> int:
    """The class a single duration belongs to (index into CURRENCY_CLASSES)."""
    assert duration >= 0.0, f"currency_index: a negative duration {duration!r} is not a note"
    for index, (_name, shortest) in enumerate(CURRENCY_CLASSES):
        if duration >= shortest - _DURATION_TOL:
            return index
    raise AssertionError(f"currency_index: {duration!r} below the 0.0 floor class")


def currency_of(duration: float) -> str:
    """The class NAME of one note value -- a piece's running note value read as a currency."""
    return CURRENCY_CLASSES[currency_index(duration)][0]


def currency_class(durations: list[float]) -> str:
    """The fastest class carrying at least CURRENCY_FLOOR_SHARE of `durations`."""
    assert durations, "currency_class: a passage with no onsets has no currency"
    counts: Counter = Counter(currency_index(d) for d in durations)
    floor: float = CURRENCY_FLOOR_SHARE * len(durations)
    for index in range(len(CURRENCY_CLASSES) - 1, -1, -1):
        if counts[index] >= floor:
            return CURRENCY_CLASSES[index][0]
    raise AssertionError("currency_class: no class reaches the floor share -- impossible")


def faster(a: str, b: str) -> bool:
    """True when currency class `a` is a faster (shorter) note value than `b`."""
    assert a in CURRENCY_NAMES and b in CURRENCY_NAMES, (
        f"faster: unknown currency class in ({a!r}, {b!r}); the classes are {CURRENCY_NAMES}")
    return CURRENCY_NAMES.index(a) > CURRENCY_NAMES.index(b)
