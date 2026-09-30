# Degree convention: 1-based (tonic=1, leading tone=7)

"""The library's final-degree weights (counterpoint.subject_endings; operator ruling 2026-09-29: "draw the final
degree from Bach's measured subject endings, still among the final chord's tones") over FIXTURE grids: the
restriction to the arrival degrees and its renormalisation, the conditioning on the opening degree, the refusal
of a set with no Bach mass, and every malformed table the loader must refuse. The committed checks are facts
about the committed table the library relies on, never past output (E008)."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from counterpoint.gesture_close import triad_degrees
from counterpoint.subject_endings import ending_weights, read_endings, weights_over

_DEGREES: range = range(1, 8)


def _grid() -> dict[int, dict[int, int]]:
    """Openings on 1 end on 1, 2 and 5 (6 : 3 : 3) and never on 7; openings on 5 end on 7 and 2 only; no
    subject opens on 4."""
    grid = {d0: dict.fromkeys(_DEGREES, 0) for d0 in _DEGREES}
    grid[1].update({1: 6, 2: 3, 5: 3})
    grid[5].update({7: 2, 2: 2})
    grid[3].update({4: 1})
    return grid


def _write(path: Path, endings: object) -> Path:
    path.write_text(yaml.safe_dump({"meta": {}, "spin": {}, "endings": endings}), encoding="utf-8")
    return path


def _endings(grid: dict[int, dict[int, int]]) -> dict[str, object]:
    return {"subjects": sum(sum(row.values()) for row in grid.values()), "skipped": {}, "by_opening": grid}


# ---- the weights ----

def check_the_weights_are_bachs_shares_restricted_and_renormalised() -> None:
    grid = _grid()
    assert weights_over(grid, triad_degrees(1), 1) == {1: Fraction(2, 3), 3: Fraction(0), 5: Fraction(1, 3)}
    assert weights_over(grid, frozenset({1, 2, 5}), 1) == {1: Fraction(1, 2), 2: Fraction(1, 4), 5: Fraction(1, 4)}
    for arrival in (triad_degrees(1), triad_degrees(5), frozenset({2, 7})):
        weights = weights_over(grid, arrival, 1 if 1 in arrival or 2 in arrival else 5)
        assert sum(weights.values()) == 1 and set(weights) == arrival and list(weights) == sorted(weights)


def check_the_opening_degree_chooses_the_row() -> None:
    grid = _grid()
    assert weights_over(grid, triad_degrees(5), 1) == {2: Fraction(1, 2), 5: Fraction(1, 2), 7: Fraction(0)}
    assert weights_over(grid, triad_degrees(5), 5) == {2: Fraction(1, 2), 5: Fraction(0), 7: Fraction(1, 2)}


# ---- MUST-REJECT: no Bach mass, or no such degree, is refused, never defaulted to uniform ----

def check_a_set_with_no_bach_mass_is_refused_naming_the_fix() -> None:
    grid = _grid()
    with pytest.raises(AssertionError, match="never end on any of \\[3, 6\\].*the library admits all seven"):
        weights_over(grid, frozenset({3, 6}), 1)
    with pytest.raises(AssertionError, match="opening on degree 4"):
        weights_over(grid, triad_degrees(1), 4)


def check_an_empty_or_foreign_arrival_set_or_opening_is_refused() -> None:
    for arrival, opening in ((frozenset(), 1), (frozenset({0, 1}), 1), (frozenset({8}), 1), (triad_degrees(1), 8)):
        with pytest.raises(AssertionError, match="degrees 1..7"):
            weights_over(_grid(), arrival, opening)


# ---- MUST-REJECT: a malformed table ----

def check_a_table_without_the_section_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "subject_spin.yaml"
    path.write_text(yaml.safe_dump({"meta": {}, "spin": {}}), encoding="utf-8")
    with pytest.raises(AssertionError, match="mine_subject_openings"):
        read_endings(path)
    with pytest.raises(AssertionError, match="missing"):
        read_endings(tmp_path / "absent.yaml")


def check_a_missing_cell_a_bad_count_or_a_wrong_total_is_refused(tmp_path: Path) -> None:
    missing_row = _grid()
    del missing_row[6]
    missing_cell = _grid()
    del missing_cell[1][7]
    for grid in (missing_row, missing_cell):
        with pytest.raises(AssertionError, match="every opening degree"):
            read_endings(_write(tmp_path / "t.yaml", _endings(grid)))
    for bad in (-1, 1.5, True, "3"):
        grid = _grid()
        grid[2][2] = bad
        with pytest.raises(AssertionError, match="non-negative count"):
            read_endings(_write(tmp_path / "t.yaml", dict(_endings(_grid()), by_opening=grid)))
    wrong = dict(_endings(_grid()), subjects=99)
    with pytest.raises(AssertionError, match="sum of by_opening"):
        read_endings(_write(tmp_path / "t.yaml", wrong))


def check_a_well_formed_table_reads_back_exactly(tmp_path: Path) -> None:
    assert read_endings(_write(tmp_path / "t.yaml", _endings(_grid()))) == _grid()


# ---- the committed table: what the library relies on ----

def check_the_librarys_final_chords_carry_bach_mass_for_both_its_openings() -> None:
    """The library opens on 1 or 5 and closes on the tonic or the dominant triad: every such draw is defined."""
    for opening in (1, 5):
        for root in (1, 5):
            weights = ending_weights(triad_degrees(root), opening)
            assert sum(weights.values()) == 1 and all(w > 0 for w in weights.values())
