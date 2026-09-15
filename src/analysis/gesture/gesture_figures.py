"""The frozen gesture alphabet + per-voice figure classifiers (finding #118, D1).

Lifted verbatim (behaviour) from the validated ruler, the research script
`validate_method2.py` (deleted with src/corpus/research/ on 2026-09-15; read it with
`git show 0d63d788:src/corpus/research/validate_method2.py`), so the composer-discrimination
proof still holds -- the alphabet and thresholds are FROZEN (gesture_stream_method.md S3): 6
tonal figures over a sliding 4-pitch window, 6 rhythmic figures in 16th-note units, and
the order-borne sequence fraction. The classifiers are declarative first-match rule
tables (A001), not if/elif dispatch.

A ``Line`` is one voice reduced to a single note per onset -- (offset, midi,
duration, bar, beat), in onset order. The features are TONIC-INVARIANT (the
classifiers read pitch DIFFERENCES, so the key cancels); the tonic is carried for
the grammar-mining phase (D2), not needed here.
"""

from collections import Counter
from typing import Callable

# One note of a reduced monophonic line: (offset, midi, duration, bar, beat).
LineNote = tuple[float, int, float, int, float]
Line = list[LineNote]

# FROZEN alphabets (validate_method2.py:18-19). Changing either re-opens the
# discrimination proof, so they are pinned here as the ruler's measured vocabulary.
TONAL: tuple[str, ...] = ("ascent", "descent", "turn", "neighbour", "leap", "repeat")
RHYTHM: tuple[str, ...] = ("run", "sustain", "dotted", "syncope", "plain", "other")
# The 29-d feature vector names: melody+bass tonal, melody+bass rhythm, seq, coord.
FEATURES: tuple[str, ...] = (
    tuple(f"mT_{v}" for v in TONAL) + tuple(f"bT_{v}" for v in TONAL)
    + tuple(f"mR_{v}" for v in RHYTHM) + tuple(f"bR_{v}" for v in RHYTHM)
    + ("mSeq", "bSeq", "sync", "gap", "mb"))

_LEAP_STEP: int = 3          # any window interval this large (semitones) => a leap
_SIXTEENTH: float = 0.0625

# Declarative tonal rules over (intervals, net) -- first match wins, default "turn".
_TONAL_RULES: tuple[tuple[str, Callable[[list[int], int], bool]], ...] = (
    ("leap", lambda iv, net: any(abs(x) >= _LEAP_STEP for x in iv)),
    ("repeat", lambda iv, net: sum(1 for x in iv if x == 0) >= 2),
    ("ascent", lambda iv, net: all(x > 0 for x in iv) or (net >= 2 and all(x >= 0 for x in iv))),
    ("descent", lambda iv, net: all(x < 0 for x in iv) or (net <= -2 and all(x <= 0 for x in iv))),
    ("neighbour", lambda iv, net: abs(net) <= 1),
)
# Declarative rhythm rules over (sixteenths, beat-phase, duration, next-duration).
_RHYTHM_RULES: tuple[tuple[str, Callable[[int, float, float, float | None], bool]], ...] = (
    ("dotted", lambda d, ph, dur, nxt: d in (3, 6, 12, 24) or (nxt is not None and abs(dur - 3 * nxt) < 1e-6)),
    ("syncope", lambda d, ph, dur, nxt: abs(ph) > 0.01 and d >= 4),
    ("sustain", lambda d, ph, dur, nxt: d >= 8),
    ("run", lambda d, ph, dur, nxt: d <= 2),
    ("plain", lambda d, ph, dur, nxt: d == 4),
)


def _classify_tonal(iv: list[int], net: int) -> str:
    for figure, predicate in _TONAL_RULES:
        if predicate(iv, net):
            return figure
    return "turn"


def _classify_rhythm(d: int, phase: float, dur: float, nxt: float | None) -> str:
    for figure, predicate in _RHYTHM_RULES:
        if predicate(d, phase, dur, nxt):
            return figure
    return "other"


def tonal_histogram(line: Line, tonic: int) -> list[float]:
    """The 6-figure tonal profile over sliding 4-pitch windows (validate_method2
    tonal_hist). Tonic-invariant: it reads interval shapes, so ``tonic`` only
    shifts every degree by a constant that cancels."""
    degrees: list[int] = [m - tonic for _o, m, _d, _b, _be in line]
    counts: Counter = Counter()
    for i in range(len(degrees) - 3):
        w = degrees[i:i + 4]
        iv = [w[k + 1] - w[k] for k in range(3)]
        counts[_classify_tonal(iv, w[3] - w[0])] += 1
    total = sum(counts.values()) or 1
    return [counts[k] / total for k in TONAL]


def sequence_fraction(line: Line) -> float:
    """The order feature: fraction of positions where a length-3 or length-2
    interval pattern immediately repeats (excluding a static run) -- the signal the
    contour-scramble control destroys (validate_method2 seq_frac)."""
    pitches = [m for _o, m, _d, _b, _be in line]
    iv = [b - a for a, b in zip(pitches, pitches[1:])]
    covered = 0
    for length in (3, 2):
        for i in range(len(iv) - 2 * length + 1):
            window = iv[i:i + length]
            if window == iv[i + length:i + 2 * length] and window != [0] * length:
                covered += 1
    return covered / (len(iv) or 1)


def rhythm_histogram(line: Line) -> list[float]:
    """The 6-figure rhythmic profile in 16th-note units (validate_method2
    rhythm_hist): dotted / syncope / sustain / run / plain / other."""
    counts: Counter = Counter()
    for k, (_o, _m, dur, _b, beat) in enumerate(line):
        nxt = line[k + 1][2] if k + 1 < len(line) else None
        counts[_classify_rhythm(round(dur / _SIXTEENTH), beat - round(beat), dur, nxt)] += 1
    total = sum(counts.values()) or 1
    return [counts[k] / total for k in RHYTHM]
