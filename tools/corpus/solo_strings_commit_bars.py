"""Bars and pickup of a committed solo-string source, on the grid the build will draw.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.1 "Bars, pickup, metre"). The grid
is the committed file's own: its time signatures, anchored on tick 0 -- a committed file has one
movement starting at tick 0 and writes an upbeat as a padded bar 1, so the build's origin (the bar line
at or before the first note, `plan_metre.music_origin`) is tick 0. The table's pickup is checked on it:
an upbeat of p quarters must put the first onset exactly p quarters before bar 2; no upbeat means the
first onset lies in bar 1, on its downbeat or after a rest the text writes.
"""
from __future__ import annotations

from fractions import Fraction

import mido

from corpus.tools.canonical.quantise_rebar import build_metre_map
from solo_strings_audit_midi import BarGrid, SourceNote, bar_quarters, locate
from solo_strings_audit_names import at_text

_QUARTERS_PER_WHOLE: int = 4


def committed_grid(ppq: int, conductor: list[tuple[int, mido.MetaMessage]]) -> BarGrid:
    changes = tuple((Fraction(tick, _QUARTERS_PER_WHOLE * ppq), m.numerator, m.denominator)
                    for tick, m in conductor if m.type == "time_signature")
    grid = BarGrid(ppq=ppq, origin=0, metre=build_metre_map(changes=changes))
    assert grid.metre.usable, f"the committed metre cannot bar the movement: {grid.metre.reason}"
    return grid


def bar_facts(grid: BarGrid, played: tuple[SourceNote, ...], committed: tuple[SourceNote, ...],
              pickup: Fraction, folded: bool) -> dict:
    """Played and committed bar counts, the first onset, and the table's pickup checked against it."""
    single = len(grid.metre.segments) == 1
    assert single or not folded, "a folded movement must hold one metre: its played bars are counted on it"
    bar, at = locate(grid, committed[0].onset)
    length = bar_quarters(grid, 0)
    assert bar == 1, f"the first onset is in bar {bar}: a count-in bar the committed file must not carry"
    assert (at == length - pickup) if pickup else True, (
        f"the table's pickup of {pickup} quarters puts the first onset at {length - pickup}; it is at {at}")
    return {"played_bars": locate(grid, played[-1].onset)[0], "committed_bars": locate(grid, committed[-1].onset)[0],
            "first_onset": {"bar": bar, "at": at_text(at)}, "pickup_quarters": at_text(pickup),
            "bar_quarters": at_text(length)}
