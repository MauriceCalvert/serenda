"""Per-voice pitch-span decoration (spec S1 ``tVoiceSpan``; vocabulary S6).

Compass / ambitus / tessitura / register kept strictly distinct (vocabulary S6):
- **ambitus** -- the line's realised span (lowest..highest note actually present);
- **tessitura** -- the line's central band (duration-weighted 10th..90th percentile:
  where it predominantly sits, independent of extremes) -- a soft band;
- **register** -- a qualitative locator (low/middle/high) from the median pitch.
Compass is an instrument capability, not a line property, so it is not stored here.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.decoration.rows import NoteRow

_LOW, _HIGH = 55, 72        # median-MIDI bands for the register locator


@dataclass(frozen=True)
class VoiceSpan:
    voice: str
    ambitus_lo: int
    ambitus_hi: int
    tessitura_lo: int
    tessitura_hi: int
    register: str


def voice_spans(notes: list[NoteRow]) -> list[VoiceSpan]:
    """One span record per voice present."""
    by_voice: dict[str, list[NoteRow]] = {}
    for n in notes:
        by_voice.setdefault(n.voice if n.voice is not None else "?", []).append(n)
    out: list[VoiceSpan] = []
    for voice, ns in sorted(by_voice.items()):
        pitches = [n.midi for n in ns]
        lo_t, hi_t = _weighted_band(ns, 0.10, 0.90)
        median = _weighted_band(ns, 0.5, 0.5)[0]
        out.append(VoiceSpan(
            voice=voice, ambitus_lo=min(pitches), ambitus_hi=max(pitches),
            tessitura_lo=lo_t, tessitura_hi=hi_t, register=_register(median)))
    return out


def _weighted_band(ns: list[NoteRow], lo_q: float, hi_q: float) -> tuple[int, int]:
    """Duration-weighted pitch quantiles (deterministic)."""
    samples = sorted((n.midi, n.duration) for n in ns)
    total = sum(d for _, d in samples)
    assert total > 0, "voice has zero total duration"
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
