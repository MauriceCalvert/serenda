"""Falsifiable checks for the four interior-cadence hygiene passes.

Each pass removes a KNOWN artefact of the `degree-arrival` detector, and each must remove
only its own: the duplicate rows the corpus holds, the half-bar repeats of BWV 846, a
subject restatement read as an arrival, and a step of a sequence read as a punctuation of
it. The counts are the contract -- a reader who disagrees with a pass adds its count back,
so a pass that silently absorbed another's rows would make that impossible.
"""
from __future__ import annotations

import pytest

from analysis.harmony.cadence_hygiene import MIN_SPACING_BARS, clean


def check_nothing_is_dropped_from_a_clean_series() -> None:
    rows = [(4, "IAC", 4, "i"), (12, "HC", 2, "v"), (24, "PAC", 5, "i")]
    got = clean(rows=rows, entry_bars=frozenset(), runs=())
    assert got.kept == tuple(rows)
    assert (got.dropped_duplicate, got.dropped_spacing, got.dropped_near_entry,
            got.dropped_in_sequence) == (0, 0, 0, 0)


def check_an_identical_row_is_one_cadence() -> None:
    got = clean(rows=[(57, "HC", 2, "i"), (57, "HC", 2, "i")],
                entry_bars=frozenset(), runs=())
    assert got.kept == ((57, "HC", 2, "i"),) and got.dropped_duplicate == 1


def check_rows_a_bar_apart_collapse_to_the_stronger() -> None:
    """The BWV 846 half-bar repeat: one cadence heard once."""
    got = clean(rows=[(10, "IAC", 4, "i"), (11, "PAC", 5, "i")],
                entry_bars=frozenset(), runs=())
    assert got.kept == ((11, "PAC", 5, "i"),) and got.dropped_spacing == 1


def check_a_tie_on_strength_keeps_the_earlier_row() -> None:
    got = clean(rows=[(10, "IAC", 4, "i"), (11, "IAC", 4, "v")],
                entry_bars=frozenset(), runs=())
    assert got.kept == ((10, "IAC", 4, "i"),)


def check_rows_at_the_spacing_bound_are_both_kept() -> None:
    rows = [(10, "IAC", 4, "i"), (10 + MIN_SPACING_BARS, "IAC", 4, "v")]
    assert len(clean(rows=rows, entry_bars=frozenset(), runs=()).kept) == 2


def check_a_row_within_one_bar_of_an_entry_is_dropped_and_counted() -> None:
    rows = [(9, "PAC", 5, "i"), (20, "PAC", 5, "V")]
    got = clean(rows=rows, entry_bars=frozenset({10}), runs=())
    assert got.kept == ((20, "PAC", 5, "V"),) and got.dropped_near_entry == 1


def check_a_row_inside_a_sequence_run_is_dropped_and_counted() -> None:
    got = clean(rows=[(6, "IAC", 4, "i"), (20, "PAC", 5, "V")],
                entry_bars=frozenset(), runs=((5, 3, -1),))
    assert got.kept == ((20, "PAC", 5, "V"),) and got.dropped_in_sequence == 1


def check_a_run_is_half_open_at_its_end() -> None:
    """Bars 5, 6, 7 are inside a run of three from bar 5; bar 8 is not."""
    got = clean(rows=[(8, "IAC", 4, "i")], entry_bars=frozenset(), runs=((5, 3, -1),))
    assert got.dropped_in_sequence == 0


def check_the_four_counts_partition_what_was_removed() -> None:
    rows = [(4, "IAC", 4, "i"), (4, "IAC", 4, "i"), (5, "HC", 2, "v"),
            (10, "PAC", 5, "i"), (20, "PAC", 5, "V"), (40, "deceptive", 3, "i")]
    got = clean(rows=rows, entry_bars=frozenset({10}), runs=((19, 3, 3),))
    removed = (got.dropped_duplicate + got.dropped_spacing + got.dropped_near_entry
               + got.dropped_in_sequence)
    assert len(rows) - len(got.kept) == removed


def check_an_unknown_type_a_zero_bar_and_a_zero_entry_bar_are_refused() -> None:
    with pytest.raises(AssertionError):
        clean(rows=[(4, "half", 2, "i")], entry_bars=frozenset(), runs=())
    with pytest.raises(AssertionError):
        clean(rows=[(0, "IAC", 4, "i")], entry_bars=frozenset(), runs=())
    with pytest.raises(AssertionError):
        clean(rows=[(4, "IAC", 4, "i")], entry_bars=frozenset({0}), runs=())
