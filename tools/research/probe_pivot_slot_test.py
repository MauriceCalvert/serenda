"""tools/research/probe_pivot_slot: the #0439 class-2 pivot-slot measurement.

Falsifiers first (E007). The numbers this probe produced closed a finding, so each pure step is
pinned on hand-built input whose answer is known: the key-spelling conversion, the per-half-bar
statistic, the pooled n/n line, the threshold census, and the key-area COLLAPSE (a collapse that
did not merge consecutive equal keys would invent a seam per corpus segment and inflate every
pooled denominator). No corpus DB: `_corpus_areas` is exercised against an in-memory table of the
same shape.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_pivot_slot as pp  # noqa: E402

# D major's dominant triad: A, C#, E.
_A_MAJOR_TRIAD: frozenset[int] = frozenset({9, 1, 4})


def check_a_corpus_key_becomes_the_internal_spelling() -> None:
    assert pp._internal_key(corpus_key="A# major") == "A#"
    assert pp._internal_key(corpus_key="E minor") == "Em"
    assert pp._internal_key(corpus_key="C major") == "C"
    with pytest.raises(AssertionError):
        pp._internal_key(corpus_key="Em")          # the internal spelling is NOT a corpus key
    with pytest.raises(AssertionError):
        pp._internal_key(corpus_key="E dorian")    # the mode vocabulary is closed


def check_the_half_bar_statistic_counts_what_is_outside_the_chord() -> None:
    # A(9) C#(1) E(4) are in; B(11) D(2) are not. Two of the five sit on a beat, one outside.
    row = pp._shares(pcs=[9, 11, 1, 2, 4], beat_pcs=[9, 11], chord=_A_MAJOR_TRIAD, tonic_pc=2)
    assert row == (2, 5, 1, 2, True)               # D major's leading tone is C# = 1, and it sounds
    quiet = pp._shares(pcs=[9, 4], beat_pcs=[9], chord=_A_MAJOR_TRIAD, tonic_pc=2)
    assert quiet == (0, 2, 0, 1, False)            # no C#: the pivot's chromatic signature is absent
    # With no incoming key there is no leading tone to look for, and the field is None -- never a
    # default False, which would read as "measured, and absent".
    assert pp._shares(pcs=[9], beat_pcs=[], chord=_A_MAJOR_TRIAD, tonic_pc=None)[4] is None


def check_the_pooled_line_states_every_share_n_over_n() -> None:
    line = pp._pooled([(2, 5, 1, 2, True), (0, 5, 0, 2, False)])
    assert "out_all    2/10   0.20" in line
    assert "out_beats   1/4   0.25" in line
    assert "leading tone sounds   1/2" in line
    assert pp._pooled([]) == "no half-bar measured"
    # A half-bar with no note on a beat divides by zero unless the share is refused outright.
    assert "null (no note on a beat)" in pp._pooled([(1, 2, 0, 0, True)])
    # Undefined leading tones are named as such rather than counted as absences.
    assert "not defined (no incoming key)" in pp._pooled([(1, 2, 0, 1, None)])


def check_the_threshold_census_counts_what_a_share_rule_would_reject() -> None:
    rows = [(2, 5, 0, 1, True), (3, 5, 0, 1, True), (0, 5, 0, 1, True)]
    assert pp._threshold_census(rows, 0.40) == "out_all >= 0.40: 2/3"
    assert pp._threshold_census(rows, 0.55) == "out_all >= 0.55: 1/3"
    assert pp._threshold_census([], 0.40) == "out_all >= 0.40: 0/0"


def check_consecutive_equal_key_areas_collapse_into_one() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tKeyArea (movement INT, bar_lo INT, bar_hi INT, key TEXT)")
    conn.executemany("INSERT INTO tKeyArea VALUES (?,?,?,?)", [
        (1, 1, 4, "C major"), (1, 5, 6, "C major"), (1, 7, 9, "G major"), (1, 10, 12, "C major")])
    assert pp._corpus_areas(conn, 1) == [
        (1, 6, "C major"), (7, 9, "G major"), (10, 12, "C major")]
    assert pp._corpus_areas(conn, 2) == []        # a movement with no rows yields no seam
