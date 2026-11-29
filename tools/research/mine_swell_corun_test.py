"""tools/research/mine_swell_corun: the A3b.0 swell measurement.

Falsifiers first (E007), on hand-built bars whose answer is known (never the tool's own output, E008): a trill window is
an ornament and never a co-run, an 8th second under a 16th figure is a figure fill, a co-run of one bar is no co-run,
the stream rule picks the part that joins, the bar classes and the relation read as stated. No corpus.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_swell_corun as ms  # noqa: E402

SIXTEENTH, EIGHTH = Fraction(1, 16), Fraction(1, 8)


def _run(step: Fraction, count: int, pitch: int = 60) -> list[tuple[Fraction, int]]:
    return [(step * i, pitch + i % 3) for i in range(count)]


def _bars(spec: dict[int, dict[int, list[tuple[Fraction, int]]]]) -> ms.Bars:
    bars: ms.Bars = defaultdict(lambda: defaultdict(list))
    for bar, acts in spec.items():
        for act, notes in acts.items():
            bars[bar][act].extend(notes)
    return bars


def _sixteenths_both(window: range) -> ms.Bars:
    return _bars({b: {1: _run(SIXTEENTH, 16, 72), 2: _run(SIXTEENTH, 16, 48)} for b in window})


def check_a_trill_window_is_an_ornament_never_a_co_run() -> None:
    window = range(9, 13)
    bars = _sixteenths_both(window)
    trill = [(Fraction(2, 77) * i, 64 + i % 2) for i in range(12)]
    bars[9][2] = trill
    bars[10][2] = list(trill)
    assert ms.mechanism(bars, window, 1, 2, 16) == "ornament"
    assert ms.mechanism(_sixteenths_both(window), window, 1, 2, 16) == "co_run"


def check_an_eighth_second_under_a_sixteenth_figure_is_a_figure_fill() -> None:
    window = range(9, 13)
    bars = _bars({b: {1: _run(SIXTEENTH, 16, 72), 2: _run(EIGHTH, 8, 48)} for b in window})
    assert ms.mechanism(bars, window, 1, 2, 16) == "figure_fill"


def check_a_one_bar_co_run_is_no_co_run() -> None:
    window = range(9, 13)
    bars = _bars({b: {1: _run(SIXTEENTH, 16, 72), 2: _run(SIXTEENTH, 16 if b == 10 else 2, 48)} for b in window})
    assert ms.mechanism(bars, window, 1, 2, 16) == "none"


def check_the_second_is_the_part_that_joins_the_swell() -> None:
    window = range(5, 9)
    spec = {b: {1: _run(SIXTEENTH, 16, 72), 2: _run(SIXTEENTH, 16 if b >= 5 else 1, 48),
                3: _run(SIXTEENTH, 4, 60)} for b in range(1, 9)}
    assert ms.streams(_bars(spec), window) == (1, 2)


def check_bar_classes_overlap_figure_and_second() -> None:
    both = _sixteenths_both(range(1, 2))
    assert ms.bar_class(both, 1, 1, 2)[0] == "B"
    walk_second = _bars({1: {1: _run(SIXTEENTH, 16), 2: _run(EIGHTH, 8)}})
    assert ms.bar_class(walk_second, 1, 1, 2) == ("F", 0.5)
    walk_figure = _bars({1: {1: _run(EIGHTH, 8), 2: _run(SIXTEENTH, 16)}})
    assert ms.bar_class(walk_figure, 1, 1, 2) == ("C", 0.5)


def check_the_swell_windows_reader_refuses_a_malformed_grammar(tmp_path: Path) -> None:
    good = tmp_path / "good.yaml"
    good.write_text("preludes:\n  BWV 860: {events: [{kind: swell, bars: [13, 16]}, {kind: seam, bars: [1, 2]}]}\n",
                    encoding="utf-8")
    assert ms.swell_windows(good) == {"860": (13, 16)}
    for name, text in (("none.yaml", "preludes:\n  BWV 860: {events: [{kind: seam, bars: [1, 2]}]}\n"),
                       ("reversed.yaml", "preludes:\n  BWV 860: {events: [{kind: swell, bars: [16, 13]}]}\n"),
                       ("empty.yaml", "preludes: {}\n")):
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        with pytest.raises(AssertionError):
            ms.swell_windows(path)
