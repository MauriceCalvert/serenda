"""Pure measurements over a figure's claimed runs (the mined params of grammar_yaml_schema.md).

A "run" is a gesture-sized list of Tok the partition assigned to one figure. These functions
aggregate runs into the recipe distributions; `pct` normalises a count map to integer weights
summing to exactly 100 (largest-remainder, deterministic). No RNG.
"""
from __future__ import annotations

import collections

from analysis.device.decorated_read import Tok
from analysis.device.figure_shapes_osc import axis_interval

Run = list[Tok]


def pct(counter: collections.Counter, k: int = 4) -> dict:
    """Top-k of a count map as integer weights summing to exactly 100 (largest-remainder).

    A category whose share rounds BELOW one weight is DROPPED, never emitted as 0. These weights
    are read as selection weights: the realizer spreads them over exactly 100 slots
    (realizer.realize_dist.Dist, which asserts each weight is in 1..100), so a category under the
    resolution of that spread cannot be represented at all -- and a 0 would claim a vocabulary
    member the realizer can never pick while stating the observed category never happens. Both
    are false; the honest form is absence. The sum is unaffected (a dropped 0 adds nothing), so
    the exactly-100 contract above still holds.
    """
    items = counter.most_common(k)
    total = sum(v for _key, v in items)
    if not total:
        return {}
    raw = [(key, v * 100 / total) for key, v in items]
    out = {key: int(x) for key, x in raw}
    short = 100 - sum(out.values())
    for key, _x in sorted(raw, key=lambda kv: -(kv[1] - int(kv[1])))[:short]:
        out[key] += 1
    return {key: weight for key, weight in out.items() if weight}


def currency(runs: list[Run]) -> collections.Counter:
    """Note-value-denominator histogram over the run notes (unknown denom 0 skipped)."""
    return collections.Counter(t.rhy_denom for r in runs for t in r if t.rhy_denom)


def _net(run: Run) -> int:
    return run[-1].midi - run[0].midi if len(run) >= 2 else 0


def directions(runs: list[Run]) -> collections.Counter:
    """up / down per run by net pitch change (flat and singletons skipped) -- for scales."""
    out: collections.Counter = collections.Counter()
    for r in runs:
        n = _net(r)
        if n:
            out["up" if n > 0 else "down"] += 1
    return out


def contours(runs: list[Run]) -> collections.Counter:
    """up / down / arch per run (arch = the extreme pitch is interior) -- for arpeggios."""
    out: collections.Counter = collections.Counter()
    for r in runs:
        if len(r) < 2:
            continue
        hi, lo = max(t.midi for t in r), min(t.midi for t in r)
        mid = {t.midi for t in r[1:-1]}
        if (hi in mid and hi > r[0].midi and hi > r[-1].midi) or (
                lo in mid and lo < r[0].midi and lo < r[-1].midi):
            out["arch"] += 1
        else:
            out["up" if _net(r) > 0 else "down" if _net(r) < 0 else "flat"] += 1
    return out


def axis_intervals(runs: list[Run]) -> collections.Counter:
    """The dominant axis interval per oscillation run -- for the oscillate family."""
    return collections.Counter(axis_interval(r) for r in runs if len(r) >= 2)


def chordtone_pct(runs: list[Run]) -> int:
    """Percent of run notes that are chord tones (evidence for pitch_source)."""
    notes = [t for r in runs for t in r]
    return round(100 * sum(t.chordtone for t in notes) / len(notes)) if notes else 0


def band(runs: list[Run]) -> list:
    """[p25, p75] of run lengths in notes (the observable stand-in for span_beats)."""
    xs = sorted(len(r) for r in runs)
    if not xs:
        return []
    return [xs[len(xs) // 4], xs[(3 * len(xs)) // 4]]


BEATS_PER_WHOLE: int = 4      # a beat = a quarter note (offset/duration are whole-note units)


def span_beats(runs: list[Run]) -> list:
    """[p25, p75] of each run's beat-extent, measured from onsets (finding #0166 -- needs
    offset-bearing Toks from db_structured; runs off the offset-free `.txt` carry duration 0 and
    are skipped). last_onset + last_dur - first_onset, in quarter-note beats, integer, min 1."""
    xs = sorted(max(1, round((r[-1].offset + r[-1].duration - r[0].offset) * BEATS_PER_WHOLE))
                for r in runs if r and r[-1].duration > 0)
    if not xs:
        return []
    return [xs[len(xs) // 4], xs[(3 * len(xs)) // 4]]
