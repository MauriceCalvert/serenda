"""Per-voice / per-piece feature calculators (analysis_harness.md move A/B).

Pure functions over `corpus_reader.Row` lists -- the falsifiable, reproducible basis
for a grammar doc (every claim must trace to a number here). Split out of the
feature extractor so `features.py` stays within the M008 cap. Ported from the
Telemann pass's extract_features.py; the DB layer now comes from corpus_reader.
"""
from __future__ import annotations

from collections import Counter

from analysis.io.corpus_reader import Row


def max_pedal_run(voice: list[Row]) -> int:
    """Longest run of the SAME pitch at successive onsets (the pedal/axis hallmark)."""
    best = run = 1
    for a, b in zip(voice, voice[1:]):
        run = run + 1 if b.midi == a.midi else 1
        best = max(best, run)
    return best


def axis_recurrence(voice: list[Row]) -> tuple[str, float]:
    """The most-recurring pitch in a voice and its share of the voice's onsets."""
    if not voice:
        return ("", 0.0)
    pitch, n = Counter(r.pitch for r in voice).most_common(1)[0]
    return (pitch, n / len(voice))


def imitation_lag(voices: dict[str, list[Row]]) -> float | None:
    """If a later voice restates the lead's opening interval string at a fixed onset
    lag, the lag in whole notes (an imitative entry); else None."""
    if len(voices) < 2:
        return None
    ranked = sorted(voices.values(), key=len, reverse=True)[:2]
    lead, follow = sorted(ranked, key=lambda v: v[0].offset)
    lead_ms = [r.midi for r in lead[:6]]
    lead_iv = [b - a for a, b in zip(lead_ms, lead_ms[1:])]
    if len(lead_iv) < 4:
        return None
    fm = [r.midi for r in follow]
    fiv = [b - a for a, b in zip(fm, fm[1:])]
    for start in range(0, max(1, len(fiv) - len(lead_iv) + 1)):
        if fiv[start:start + len(lead_iv)] == lead_iv and follow[start].offset > lead[0].offset:
            return round(follow[start].offset - lead[0].offset, 4)
    return None


def homorhythm(voices: dict[str, list[Row]]) -> float:
    """Fraction of the busier voice's onsets that coincide (within a 16th) with an
    onset in another voice -- high => chordal, low => independent."""
    if len(voices) < 2:
        return 0.0
    ranked = sorted(voices.values(), key=len, reverse=True)
    busy = ranked[0]
    others = {round(r.offset, 4) for v in ranked[1:] for r in v}
    hits = sum(1 for r in busy if round(r.offset, 4) in others)
    return round(hits / len(busy), 3) if busy else 0.0


def bass_step_profile(voice: list[Row]) -> dict[str, float]:
    """Bass motion: share of steps (<=2 semitones), leaps (>=3), and static repeats."""
    if len(voice) < 2:
        return {"step": 0.0, "leap": 0.0, "static": 0.0}
    moves = [abs(b.midi - a.midi) for a, b in zip(voice, voice[1:])]
    n = len(moves)
    return {
        "step": round(sum(1 for m in moves if 1 <= m <= 2) / n, 3),
        "leap": round(sum(1 for m in moves if m >= 3) / n, 3),
        "static": round(sum(1 for m in moves if m == 0) / n, 3),
    }
