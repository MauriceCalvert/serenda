# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The countersubject SPAN law over a subject LONGER than Bach's longest mined class (operator 2026-10-05).

Bach's countersubject spans are mined per subject length up to the longest class (`span_draw`, 4 bars), and a
countersubject keeps a span drawn from its class over its whole line. A subject longer than that is never a library
sweep's (the sweep's frames stop at the mined lengths): it is an operator's IMPORT -- a song tune -- and the law
applies to it at the length it was measured over, not a length it was not. Every bar-aligned WINDOW of the longest
class's length (bars 1-4, 2-5, ... of an 8-bar line) keeps a span drawn from that class for a Bach line of the
window's own density, and the whole line keeps that class's ceiling (`windowed_ceiling`), the widest compass any one
window may reach, so the sweep gates and the register-neutral domain read one bound.

A frame no longer than the longest class is ONE window, the whole line, drawn by exactly the call it always made
(`draw_span_bound`), so every existing frame draws and constrains what it did before, byte for byte.
"""
import random
from dataclasses import dataclass
from itertools import accumulate
from fractions import Fraction
from pathlib import Path

from counterpoint.span_draw import SPAN_TABLE_PATH, draw_span_bound, span_ceiling, span_classes


@dataclass(frozen=True)
class SpanWindow:
    """One stretch of a countersubject, [start, end) in whole notes, and the diatonic span it keeps."""

    start: Fraction
    end: Fraction
    bound: int


def window_bars(n_bars: int, path: Path = SPAN_TABLE_PATH) -> int:
    """The length a span is measured over for an *n_bars* subject: the subject's own, up to the longest class."""
    assert isinstance(n_bars, int) and n_bars > 0, f"a subject spans a positive whole number of bars, got {n_bars!r}"
    return min(n_bars, span_classes(path)[-1].length_bars)


def windowed_ceiling(n_bars: int, path: Path = SPAN_TABLE_PATH) -> int:
    """The widest span a countersubject of an *n_bars* subject may reach: its window class's ceiling."""
    return span_ceiling(window_bars(n_bars, path), path)


def line_onsets(durations: list[Fraction]) -> list[Fraction]:
    """The attack times of a line of *durations* starting at 0."""
    return [Fraction(0)] + list(accumulate(durations))[:-1]


def sounding(*, onsets: list[Fraction], end: Fraction, lo: Fraction, hi: Fraction) -> int:
    """How many of a line's notes (attacks at *onsets*, the last held to *end*) sound inside [lo, hi)."""
    stops: list[Fraction] = onsets[1:] + [end]
    return sum(1 for on, off in zip(onsets, stops) if on < hi and off > lo)


def draw_span_windows(*, rng: random.Random, n_bars: int, bar: Fraction, onsets: list[Fraction],
                      path: Path = SPAN_TABLE_PATH) -> tuple[SpanWindow, ...]:
    """The span windows of one countersubject whose attacks are *onsets* over an *n_bars* subject of *bar*-long bars,
    each with its bound drawn for the notes sounding in it. Deterministic in *rng*."""
    assert onsets, "a countersubject has at least one attack"
    end: Fraction = bar * n_bars
    width: int = window_bars(n_bars, path)
    if width == n_bars:
        return (SpanWindow(start=Fraction(0), end=end,
                           bound=draw_span_bound(rng=rng, n_bars=n_bars, notes=len(onsets), path=path)),)
    windows: list[SpanWindow] = []
    for first in range(n_bars - width + 1):
        lo, hi = bar * first, bar * (first + width)
        windows.append(SpanWindow(start=lo, end=hi, bound=draw_span_bound(
            rng=rng, n_bars=width, notes=sounding(onsets=onsets, end=end, lo=lo, hi=hi), path=path)))
    return tuple(windows)
