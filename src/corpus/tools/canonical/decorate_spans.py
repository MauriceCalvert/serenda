"""Per-stream pitch-span decoration (`tStreamSpan`; vocabulary S6).

Ported from `analysis/decoration/spans`. The vocabulary distinctions are kept strictly
apart (vocabulary S6):

- **ambitus** -- the line's realised span (lowest..highest note actually present);
- **tessitura** -- the line's central band (duration-weighted 10th..90th percentile:
  where it predominantly sits, independent of extremes) -- a soft band;
- **register** -- a qualitative locator (low/middle/high) from the median pitch.

Compass is an instrument capability, not a line property, so it is not stored here.

The record is per STREAM, not per voice, so where a stream carries two lines its ambitus
is their union -- wider than either. Real, not an error: it is the span that stream
actually occupies.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_rows import DecoRow, by_stream

_LOW, _HIGH = 55, 72        # median-MIDI bands for the register locator


@dataclass(frozen=True)
class StreamSpan:
    actuator:     int
    ambitus_lo:   int
    ambitus_hi:   int
    tessitura_lo: int
    tessitura_hi: int
    register:     str


def stream_spans(notes: list[DecoRow]) -> list[StreamSpan]:
    """One span record per actuator present."""
    out: list[StreamSpan] = []
    for actuator, ns in sorted(by_stream(notes).items()):
        pitches = [n.midi for n in ns]
        lo_t, hi_t = _weighted_band(ns, 0.10, 0.90)
        median = _weighted_band(ns, 0.5, 0.5)[0]
        out.append(StreamSpan(
            actuator=actuator, ambitus_lo=min(pitches), ambitus_hi=max(pitches),
            tessitura_lo=lo_t, tessitura_hi=hi_t, register=_register(median)))
    return out


def _weighted_band(ns: list[DecoRow], lo_q: float, hi_q: float) -> tuple[int, int]:
    """Duration-weighted pitch quantiles (deterministic)."""
    samples = sorted((n.midi, n.duration) for n in ns)
    total = sum(d for _, d in samples)
    assert total > 0, (
        f"actuator {ns[0].actuator} has zero total duration across {len(ns)} notes; "
        f"a tessitura cannot be weighted by nothing")
    return _quantile(samples, total, lo_q), _quantile(samples, total, hi_q)


def _quantile(samples: list[tuple[int, float]], total: float, q: float) -> int:
    target = q * total
    acc = 0.0
    for midi, dur in samples:
        acc += dur
        if acc >= target - 1e-9:
            return midi
    return samples[-1][0]


def _register(median_pitch: int) -> str:
    if median_pitch < _LOW:
        return "low"
    if median_pitch >= _HIGH:
        return "high"
    return "middle"
