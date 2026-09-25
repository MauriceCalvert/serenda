"""How evenly a sampled instrument sounds from key to key, read from one loudness per key.

Every Serenda instrument is a sample set recorded note by note, each note at whatever level the
session gave it. Nobody hears that as "unevenness": they hear a note that pops or a line that
sinks. The house organ spread 6.7 dB across its compass, its top octave 5 dB under the tenor
(operator 2026-09-25: *"the high notes are very quiet compared to the bass drone"*), and was
regulated (``publisher.sfz_regulate``). This module reads any instrument the same way, from each
key's measured loudness (``tools/measure_key_evenness.py``), and separates two things the
operator ruled apart:

- a **neighbour jump** -- two adjacent keys more than ``JUMP_DB`` apart BEYOND what the register
  trend moves in a semitone -- is almost always a recording artefact at a sample boundary:
  fix-worthy. Net of the trend, because a sample set records one note in two or three and plays
  it across its neighbours, so a steep trend arrives as a STAIRCASE: the VCSL tenor recorder
  climbs 11 dB an octave in steps of 2-2.5 dB at every sample, and each step is the trend, not
  an artefact;
- a **register trend** -- the straight line through every key, in dB per octave -- may be the
  instrument's own character (a recorder's weak low notes, a violin's string colours): reported,
  and his call by ear, never flattened by default.

The verdict is ``artefact jumps`` when any step net of the trend exceeds ``JUMP_DB``; else
``register trend`` when the line moves at least ``TREND_SPAN_DB`` across the compass; else ``even``.
"""
import math
from collections.abc import Mapping
from dataclasses import dataclass
from statistics import linear_regression

from common.constants import SAMPLE_JUMP_DB

JUMP_DB: float = SAMPLE_JUMP_DB   # the operator's "a jump between neighbouring samples"
TREND_SPAN_DB: float = 3.0   # a line that moves this much end to end is a register trend
_KEYS_PER_OCTAVE: int = 12
VERDICT_JUMPS: str = "artefact jumps"
VERDICT_TREND: str = "register trend"
VERDICT_EVEN: str = "even"


@dataclass(frozen=True)
class NeighbourJump:
    """Two adjacent keys, the loudness step from the lower to the upper, and that step net of
    the register trend's own semitone, in dB."""
    low_key: int
    high_key: int
    step_db: float
    excess_db: float


@dataclass(frozen=True)
class Evenness:
    """One instrument's key-to-key reading: its spread, jumps, trend and verdict."""
    low_key: int
    high_key: int
    spread_db: float
    jumps: tuple[NeighbourJump, ...]
    trend_db_per_octave: float
    trend_span_db: float
    scatter_rms_db: float
    verdict: str


def key_evenness(loudness: Mapping[int, float]) -> Evenness:
    """The evenness of an instrument whose keys sound at *loudness* (key -> LUFS), a compass
    without holes."""
    keys: list[int] = sorted(loudness)
    assert len(keys) >= 2, f"{len(keys)} key(s) measured: evenness needs at least two"
    assert keys == list(range(keys[0], keys[-1] + 1)), (
        f"keys {keys[0]}-{keys[-1]} have holes {sorted(set(range(keys[0], keys[-1])) - set(keys))}: "
        f"measure every key of the compass, or a jump across a hole reads as a neighbour's")
    levels: list[float] = [loudness[k] for k in keys]
    assert all(math.isfinite(v) for v in levels), (
        f"a key measured no finite loudness ({[k for k in keys if not math.isfinite(loudness[k])]}):"
        f" it was silent in the render; the reading of its neighbours would be wrong")
    slope, intercept = linear_regression(keys, levels)
    steps: list[tuple[int, float]] = [(k, loudness[k + 1] - loudness[k]) for k in keys[:-1]]
    jumps: tuple[NeighbourJump, ...] = tuple(
        NeighbourJump(low_key=k, high_key=k + 1, step_db=round(step, 2),
                      excess_db=round(step - slope, 2))
        for k, step in steps if abs(step - slope) > JUMP_DB)
    span: float = slope * (keys[-1] - keys[0])
    scatter: float = math.sqrt(sum((v - (slope * k + intercept)) ** 2
                                   for k, v in zip(keys, levels)) / len(keys))
    verdict: str = (VERDICT_JUMPS if jumps else
                    VERDICT_TREND if abs(span) >= TREND_SPAN_DB else VERDICT_EVEN)
    return Evenness(low_key=keys[0], high_key=keys[-1],
                    spread_db=round(max(levels) - min(levels), 2), jumps=jumps,
                    trend_db_per_octave=round(slope * _KEYS_PER_OCTAVE, 2),
                    trend_span_db=round(span, 2), scatter_rms_db=round(scatter, 2),
                    verdict=verdict)
