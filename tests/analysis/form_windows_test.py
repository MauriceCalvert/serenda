"""Falsifiable tests for offset-derived bar numbering (form_windows.bar_of/rebar).

The corpus `tNote.bar`/`beat` are unreliable -- the corpus builder mis-computed them
for most pieces (confirmed against the raw MIDI: BWV846 tops out at bar 145 for a
~35-bar piece, BWV874 at 673 for ~113 bars, BWV890 at 466 for ~175; see
workflow/findings/0155). The form digest must therefore derive the bar from the
reliable whole-note offset + the header metre, NEVER trust the stored bar. These
fixtures carry DELIBERATELY corrupt stored bars that the correct code must override;
they fail the moment anyone reverts to trusting `r.bar`.
"""
from __future__ import annotations

import pytest

from analysis.io.corpus_reader import Row
from analysis.form.form_windows import bar_of, rebar, window_rows, window_stat


def _row(offset: float, bad_bar: int) -> Row:
    """A note whose stored bar is deliberately wrong; only the offset is truth."""
    return Row(offset=offset, midi=60, duration=0.25, track="0",
               bar=bad_bar, beat=1.0, pitch="C4")


def check_bar_of_derives_from_offset_and_metre() -> None:
    # 4/4 -> 1.0 whole note per bar
    assert bar_of(0.0, 1.0) == 1
    assert bar_of(0.999, 1.0) == 1
    assert bar_of(1.0, 1.0) == 2
    assert bar_of(36.0, 1.0) == 37      # BWV846 stray note: 37, NOT the DB's 145
    # 12/8 -> 1.5 whole notes per bar
    assert bar_of(1.5, 1.5) == 2
    assert bar_of(168.0, 1.5) == 113    # BWV874: 113, NOT the DB's 673
    # 12/16 -> 0.75 whole notes per bar
    assert bar_of(130.5, 0.75) == 175   # BWV890: 175, NOT the DB's 466


def check_bar_of_rejects_degenerate_metre() -> None:
    with pytest.raises(AssertionError):
        bar_of(1.0, 0.0)


def check_rebar_overrides_corrupt_stored_bar() -> None:
    # stored bars are garbage (88, 5, 145); the offsets are the ground truth.
    rows = [_row(0.0, 88), _row(1.0, 5), _row(36.0, 145)]
    fixed = rebar(rows, 1.0)
    assert [r.bar for r in fixed] == [1, 2, 37]
    # the frozen input is untouched
    assert [r.bar for r in rows] == [88, 5, 145]


def check_windowing_uses_rebarred_values() -> None:
    # FALSIFIABLE: with the corrupt stored bars, window_rows(1,5) would capture the
    # wrong notes; after rebar it selects exactly bars 1..4, and the re-barred tail
    # note lands in its true window, not a phantom b145.
    fixed = rebar([_row(0.0, 88), _row(1.0, 5), _row(36.0, 145)], 1.0)
    assert [r.offset for r in window_rows(fixed, 1, 5)] == [0.0, 1.0]
    assert [r.offset for r in window_rows(fixed, 37, 41)] == [36.0]
    assert window_rows(fixed, 145, 149) == []


@pytest.mark.parametrize(
    ("last_bar", "offsets", "rate"),
    [
        (5, (4.0, 4.25), "2.0"),
        (6, (4.0, 4.25, 5.0), "1.5"),
        (8, (4.0, 4.25, 7.0), "0.8"),
    ],
)
def check_density_counts_the_bars_printed_in_the_window(
    last_bar: int, offsets: tuple[float, ...], rate: str,
) -> None:
    rows = rebar([_row(offset, 88) for offset in offsets], 1.0)
    stat = window_stat(5, 9, rows, last_bar)
    assert stat.line.split()[:4] == ["b5", f"-{last_bar}", "quarter", rate]
