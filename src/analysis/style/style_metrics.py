"""The STYLE SCORECARD's measures of one keyboard piece (W4-03, docs/Tier3_Design/scarlatti_grips/studies/): the same
numbers for a Scarlatti sonata (from scarlatti.db) and for one of ours (from its `.note`), each aimed at a fault a
blind reader has named in our pieces. Read from the notes alone (`analysis.pattern.pattern_points.Onset`s and the
metre), so both sides are measured by one definition (L017).

- CHORDS: the chord share of each staff's onsets; the share of chords off the beat grid (`half` / `finer`); the share
  struck while the other staff RUNS (two or more of its onsets inside the chord's span).
- FIGURES: the rhythm-cell entropy of each staff's bars (bits); the longest run of bars with one upper rhythm cell;
  the share of upper bars whose line restates the bar before (`analysis.keyboard_texture.classify`); distinct upper
  bar figures (rhythm + intervals, transposition-free) per ten bars.
- HANDS: the median distance (semitones) between the upper line and the lower staff's sounding bass; the share of
  upper onsets within an octave of it (crowding); beat OCTAVES between them (both lines at an octave class on two
  consecutive beats, both having moved); the share of bars where the lower staff strikes more onsets than the upper.
- LINE: the upper line's range; where its highest pitch first sounds (0 = start, 1 = end); the median range of an
  eight-bar window; leaps (> 4 semitones), tritone leaps and repeated notes per line step.
- REPETITION: bars repeating the bar before note for note (both staves).
"""
from __future__ import annotations

import math
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction

from analysis.keyboard_texture import RESTATED, classify
from analysis.pattern.pattern_points import LOWER, UPPER, Onset

WHOLE: int = 5760                                    # ticks per whole note (ppq 1440)
_LEAP: int = 4                                       # a leap is wider than a major third
_TRITONE: int = 6
_OCTAVE: int = 12
_WINDOW: int = 8                                     # bars per line-range window
_PER: int = 10                                       # figures are counted per this many bars


def _metric_class(beat: Fraction, num: int, den: int) -> str:
    compound: bool = den == 8 and num % 3 == 0 and num > 3
    if beat.denominator == 1 and (not compound or (beat - 1) % 3 == 0):  # lawcheck: L028 a compound bar's dotted beats, one unit (beats)
        return "beat"
    return "off"


def _bars(found: tuple[Onset, ...], staff: int) -> dict[int, list[Onset]]:
    out: dict[int, list[Onset]] = defaultdict(list)
    for o in found:
        if o.staff == staff:
            out[o.bar].append(o)
    return out


def _entropy(counts: Counter) -> float:
    n = sum(counts.values())
    return -sum(c / n * math.log2(c / n) for c in counts.values()) if n else 0.0


def _chords(found: tuple[Onset, ...], num: int, den: int) -> dict[str, float]:
    up = [o for o in found if o.staff == UPPER]
    low = [o for o in found if o.staff == LOWER]
    low_ticks = [o.tick for o in low]
    up_ticks = [o.tick for o in up]
    chords = [o for o in found if o.chord]

    def runs(o: Onset) -> bool:
        ticks = low_ticks if o.staff == UPPER else up_ticks
        return bisect_right(ticks, o.tick + (max(o.releases) - o.tick) - 1) - bisect_right(ticks, o.tick) >= 2

    return {"chord_share_upper": sum(o.chord for o in up) / max(1, len(up)),
            "chord_share_lower": sum(o.chord for o in low) / max(1, len(low)),
            "chords_off_beat": sum(_metric_class(o.beat, num, den) == "off" for o in chords) / max(1, len(chords)),
            "chords_over_running_hand": sum(runs(o) for o in chords) / max(1, len(chords))}


def _figures(found: tuple[Onset, ...]) -> dict[str, float]:
    up, low = _bars(found, UPPER), _bars(found, LOWER)
    cells = {b: tuple(o.beat for o in os) for b, os in up.items()}
    run, best, prev = 0, 0, None
    for b in sorted(cells):
        run = run + 1 if cells[b] == prev else 1
        best, prev = max(best, run), cells[b]
    figures = {b: tuple((o.beat, o.line) for o in os) for b, os in up.items()}
    restated = [classify(prev=figures[b - 1], cur=figures[b]) in RESTATED for b in sorted(figures)
                if b - 1 in figures and len(figures[b]) > 1 and len(figures[b - 1]) > 1]
    shapes = {(cells[b], tuple(y.line - x.line for x, y in zip(os, os[1:]))) for b, os in up.items()}
    return {"cell_entropy_upper": _entropy(Counter(cells.values())),
            "cell_entropy_lower": _entropy(Counter(tuple(o.beat for o in os) for os in low.values())),
            "longest_same_cell_run": float(best),
            "restated_share": sum(restated) / max(1, len(restated)),
            "figures_per_10_bars": len(shapes) * _PER / max(1, len(up))}


def _bass_at(low: list[Onset], ticks: list[int], tick: int) -> int | None:
    i = bisect_right(ticks, tick) - 1
    return low[i].line if i >= 0 and max(low[i].releases) > tick else None


def _hands(found: tuple[Onset, ...], num: int, den: int) -> dict[str, float]:
    up = [o for o in found if o.staff == UPPER]
    low = [o for o in found if o.staff == LOWER]
    ticks = [o.tick for o in low]
    gaps = [(o, b) for o in up if (b := _bass_at(low, ticks, o.tick)) is not None]
    dist = sorted(o.line - b for o, b in gaps)
    beats = [(o, b) for o, b in gaps if _metric_class(o.beat, num, den) == "beat"]
    octaves = sum(1 for (o1, b1), (o2, b2) in zip(beats, beats[1:])
                  if (o1.line - b1) % _OCTAVE == 0 and (o2.line - b2) % _OCTAVE == 0  # lawcheck: L028 interval class
                  and o1.line != o2.line and b1 != b2)
    ub, lb = _bars(found, UPPER), _bars(found, LOWER)
    bars = set(ub) | set(lb)
    return {"hand_gap_median": float(dist[len(dist) // 2]) if dist else 0.0,
            "hands_within_octave": sum(d < _OCTAVE for d in dist) / max(1, len(dist)),
            "beat_octaves_per_beat": octaves / max(1, len(beats) - 1),
            "lower_busier_bars": sum(len(lb.get(b, ())) > len(ub.get(b, ())) for b in bars) / max(1, len(bars))}


def _line(found: tuple[Onset, ...]) -> dict[str, float]:
    up = [o for o in found if o.staff == UPPER]
    pitches = [o.line for o in up]
    steps = [b - a for a, b in zip(pitches, pitches[1:])]
    top = max(pitches)
    first_top = next(i for i, p in enumerate(pitches) if p == top)
    bars = sorted({o.bar for o in up})
    windows = [[o.line for o in up if lo <= o.bar < lo + _WINDOW] for lo in range(bars[0], bars[-1] + 1, _WINDOW)]
    spans = sorted(max(w) - min(w) for w in windows if w)
    return {"line_range": float(top - min(pitches)),
            "climax_position": first_top / max(1, len(pitches) - 1),
            "window_range_median": float(spans[len(spans) // 2]),
            "leap_share": sum(abs(s) > _LEAP for s in steps) / max(1, len(steps)),
            "tritone_leap_share": sum(abs(s) == _TRITONE for s in steps) / max(1, len(steps)),
            "repeated_note_share": sum(s == 0 for s in steps) / max(1, len(steps))}


def _repeats(found: tuple[Onset, ...]) -> dict[str, float]:
    content: dict[int, list] = defaultdict(list)
    for o in found:
        content[o.bar].append((o.staff, o.beat, o.pitches))
    bars = sorted(content)
    same = sum(content[b] == content[b - 1] for b in bars if b - 1 in content)
    return {"exact_bar_repeats": same / max(1, len(bars) - 1)}


def metrics(found: tuple[Onset, ...], *, num: int, den: int) -> dict[str, float]:
    """Every measure of the piece (module docstring), by name."""
    return {**_chords(found, num, den), **_figures(found), **_hands(found, num, den), **_line(found),
            **_repeats(found)}
