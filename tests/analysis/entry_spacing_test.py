"""Falsifiable checks for the entry population and its spacing.

Two things must not drift. The EXACT flag is derived from (role, confidence) and not from a
threshold, so a `subject` at 0.5 is contour and a `ritornello` at 0.5 is exact -- read the
two the same way and the population triples. And two rows at ONE offset in two actuators are
ONE entry: parallel thirds are not an imitation, and counting them twice halves every gap.

The pile / link / stretch classes are relative to the movement's own subject, which is what
makes them comparable across metres; the bins are a report grid and are checked only for
being half-open and exhaustive.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.form.entry_population import (Entry, POPULATION_ROLES, bar_of,
                                            entries_from_rows)
from analysis.form.entry_spacing import (BINS, bin_shares, classify, gaps_in_bars,
                                         gaps_whole_notes, histogram, piles)

_BAR: Fraction = Fraction(1)


def _rows(*rows: tuple[float, int, str, float]) -> list:
    return list(rows)


def check_the_exact_flag_comes_from_the_role_and_its_confidence() -> None:
    entries = entries_from_rows(
        rows=_rows((0.0, 1, "head", 0.9), (1.0, 2, "answer", 0.5),
                   (2.0, 1, "subject", 0.85), (3.0, 2, "subject", 0.5),
                   (4.0, 1, "ritornello", 0.5)),
        runs=(), bar_length=_BAR)
    assert [e.exact for e in entries] == [True, True, True, False, True]


def check_two_rows_at_one_offset_are_one_entry_and_the_earlier_actuator_is_kept() -> None:
    entries = entries_from_rows(
        rows=_rows((0.0, 2, "head", 0.9), (0.0, 1, "subject", 0.85)),
        runs=(), bar_length=_BAR)
    assert len(entries) == 1 and entries[0].actuator == 1


def check_a_non_entry_role_or_an_unknown_confidence_is_refused() -> None:
    with pytest.raises(AssertionError) as caught:
        entries_from_rows(rows=_rows((0.0, 1, "episode", 0.4)), runs=(), bar_length=_BAR)
    assert "episode" in str(caught.value)
    with pytest.raises(AssertionError):
        entries_from_rows(rows=_rows((0.0, 1, "subject", 0.7)), runs=(), bar_length=_BAR)


def check_the_role_vocabulary_has_one_home() -> None:
    assert POPULATION_ROLES == frozenset({"subject", "answer", "ritornello", "head"})


def check_in_sequence_reads_the_runs_it_is_given() -> None:
    entries = entries_from_rows(rows=_rows((0.0, 1, "head", 0.9), (4.0, 2, "answer", 0.5)),
                                runs=((5, 3, -1),), bar_length=_BAR)
    assert [e.in_sequence for e in entries] == [False, True]


def check_bar_of_is_one_based_and_exact_under_an_anacrusis() -> None:
    assert bar_of(off_lo=Fraction(0), bar_length=Fraction(3, 4)) == 1
    assert bar_of(off_lo=Fraction(3, 4), bar_length=Fraction(3, 4)) == 2
    assert bar_of(off_lo=Fraction(1, 2), bar_length=Fraction(3, 4)) == 1


def _entries(*offsets: Fraction, exact: bool = True) -> tuple[Entry, ...]:
    return tuple(Entry(off_lo=o, actuator=1, role="head", exact=exact, in_sequence=False)
                 for o in offsets)


def check_gaps_are_reported_in_the_movements_own_bars() -> None:
    entries = _entries(Fraction(0), Fraction(3, 4), Fraction(9, 4))
    assert gaps_whole_notes(entries=entries, exact_only=True) == (
        Fraction(3, 4), Fraction(3, 2))
    assert gaps_in_bars(entries=entries, bar_length=Fraction(3, 4), exact_only=True) == (
        Fraction(1), Fraction(2))


def check_exact_only_filters_the_population_it_takes_gaps_over() -> None:
    mixed = _entries(Fraction(0), Fraction(1)) + _entries(Fraction(2), exact=False)
    assert len(gaps_whole_notes(entries=mixed, exact_only=True)) == 1
    assert len(gaps_whole_notes(entries=mixed, exact_only=False)) == 2


def check_the_three_classes_are_relative_to_the_subject() -> None:
    gaps = (Fraction(1, 2), Fraction(3, 4), Fraction(1), Fraction(2))
    assert classify(gaps_whole_notes=gaps, subject_whole_notes=Fraction(1)) == (
        "pile", "pile", "pile", "stretch")
    assert classify(gaps_whole_notes=gaps, subject_whole_notes=Fraction(1, 2)) == (
        "pile", "link", "stretch", "stretch")


def check_classify_refuses_a_subject_of_no_length() -> None:
    with pytest.raises(AssertionError):
        classify(gaps_whole_notes=(Fraction(1),), subject_whole_notes=Fraction(0))


def check_the_bins_are_half_open_and_every_bin_is_reported() -> None:
    counts = histogram(gaps_bars=(Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3),
                                  Fraction(8), Fraction(20)))
    assert set(counts) == set(BINS)
    assert counts == {"0-0.5": 1, "0.5-1": 1, "1-2": 1, "2-3": 0, "3-5": 1, "5-8": 0,
                      "8+": 2}


def check_bin_shares_refuse_a_work_with_no_gap_rather_than_reporting_zeros() -> None:
    with pytest.raises(AssertionError):
        bin_shares(gaps_bars=())


def check_a_pile_is_a_maximal_run_of_entries_a_subject_apart() -> None:
    entries = _entries(Fraction(0), Fraction(1, 2), Fraction(1), Fraction(5),
                       Fraction(11, 2))
    assert piles(entries=entries, subject_whole_notes=Fraction(1, 2), exact_only=True) == (
        (3, Fraction(0), Fraction(1)), (2, Fraction(5), Fraction(11, 2)))


def check_a_movement_with_no_pile_reports_none() -> None:
    entries = _entries(Fraction(0), Fraction(4), Fraction(8))
    assert piles(entries=entries, subject_whole_notes=Fraction(1), exact_only=True) == ()
