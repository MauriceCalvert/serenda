"""Falsifiable checks for the figure INVENTORY (analysis.device.figure_inventory).

The inventory exists to answer #0508's ruled corpus question -- *does Bach's second figure in
a prelude differ from his first in rhythm, in note count, or only in contour?* -- and its
whole authority rests on two claims that must not silently rot:

  * RANK 1 IS THE COMMITTED CELL. The inventory and `extract_cell_vocab.mine_cells` read one
    bucket dict with one ordering key. `check_rank_one_is_the_cell_the_vocabulary_mine_emits`
    runs both over the same rows and requires agreement; the tool re-emits the whole
    `cell_vocabulary.yaml` against the corpus for the same reason.
  * THE JOINT DISTRIBUTION HAS THREE CELLS, NOT FOUR. Two bar-shapes that agree on both
    contour and rhythm are ONE bucket, so `rhythm_only + contour_only + both_axes == n` is an
    identity, not a coincidence. A reader who treated the axes as independent would read
    'neither' as a real case and under-count the rest.

The fixture each check rejects is named in its own docstring.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.device.cell_bar_shapes import NoteRow
from analysis.device.extract_cell_vocab import mine_cells
from analysis.device.figure_inventory import (AXES, FigureRead, axis_tally, compare, inventory,
                                              is_tiling, modal_note_value, ranked_figures,
                                              signs_of)

_S = Fraction(1, 16)
_E = Fraction(1, 8)


def _meta(**over) -> dict:
    """A 4/4 C-major movement of 40 bars, all metadata present."""
    base = {"catalog_number": "846", "ordinal": 1, "title": "Prelude", "tonic_pc": 0,
            "mode": "major", "time_num": 4, "time_den": 4, "metre_changes": False,
            "total_bars": 40}
    base.update(over)
    return base


def _bar(bar: int, midis: list[int], step: Fraction) -> list[NoteRow]:
    """One bar of one actuator: *midis* evenly spaced at *step* from the bar line."""
    return [NoteRow(actuator=1, bar=bar, beat=float(1 + i * step / Fraction(1, 4)),
                    offset=Fraction(bar - 1) + i * step, midi=m)
            for i, m in enumerate(midis)]


def _rising(bar: int) -> list[NoteRow]:
    """A rising four-semiquaver bar: contour (1, 1, 1)."""
    return _bar(bar, [60, 62, 64, 65], _S)


def _falling(bar: int) -> list[NoteRow]:
    """A falling four-semiquaver bar: same rhythm, contour (-1, -1, -1)."""
    return _bar(bar, [72, 71, 69, 67], _S)


def _rising_quavers(bar: int) -> list[NoteRow]:
    """A rising four-QUAVER bar: same contour as `_rising`, a different rhythm."""
    return _bar(bar, [60, 62, 64, 65], _E)


def _run(rows: list[NoteRow], **over) -> tuple:
    """`inventory` over one movement built from *rows*: `(records, exclusions)`."""
    return inventory(rows_by_movement={1: rows}, meta_by_movement={1: _meta(**over)})


def check_rank_one_is_the_cell_the_vocabulary_mine_emits() -> None:
    """LOAD-BEARING: both readers over the same rows agree on the movement's first figure.

    REJECTS a ranking whose ordering key drifts from `mine_cells`'s `max` -- rank 1 would then
    be a different cell from the one the engine draws and every axis count would be about a
    pair nobody composes."""
    rows = [n for bar in range(1, 13) for n in _rising(bar)]
    rows += [n for bar in range(13, 21) for n in _falling(bar)]
    by_movement, metas = {1: rows}, {1: _meta()}
    records, _excluded = inventory(rows_by_movement=by_movement, meta_by_movement=metas)
    cells = mine_cells(rows_by_movement=by_movement, meta_by_movement=metas).cells
    assert len(records) == 1 and len(cells) == 1, "one movement, one cell, one record"
    assert records[0].figures[0].intervals == cells[0].intervals, (
        f"rank 1 {records[0].figures[0].intervals} is not the mined cell {cells[0].intervals}")
    assert records[0].figures[0].durations == cells[0].durations
    assert records[0].figures[0].bars == cells[0].bars == 12


def check_a_movement_without_a_first_figure_contributes_no_pair() -> None:
    """REJECTS an inventory that compared a runner-up to a head the vocabulary never admitted:
    below the bar floor the movement is excluded by REASON, not admitted with a weak first."""
    rows = [n for bar in range(1, 5) for n in _rising(bar)]
    rows += [n for bar in range(5, 8) for n in _falling(bar)]
    records, excluded = _run(rows)
    assert records == (), f"a 4-bar head cleared the 8-bar floor: {records}"
    assert excluded == {"no invariant cell (through-composed)": 1}, excluded


def check_the_second_figure_is_the_second_most_stated_shape() -> None:
    """REJECTS a ranking that read the second figure off bar ORDER rather than bar COUNT: the
    falling shape is stated later and more often than the quaver shape, so it is rank 2."""
    rows = [n for bar in range(1, 13) for n in _rising(bar)]
    rows += [n for bar in range(13, 16) for n in _rising_quavers(bar)]
    rows += [n for bar in range(16, 23) for n in _falling(bar)]
    records, _excluded = _run(rows)
    ranks = [(f.rank, f.bars) for f in records[0].figures]
    assert ranks == [(1, 12), (2, 7), (3, 3)], ranks


def check_contour_only_and_rhythm_only_are_told_apart() -> None:
    """The two single-axis cases, each on a fixture built to be exactly one of them.

    REJECTS a `compare` that folded the rhythm axis into the contour one (or the reverse):
    falling-at-the-same-speed must be contour_only, and rising-in-quavers must be
    rhythm_only."""
    same_rhythm = [n for bar in range(1, 13) for n in _rising(bar)]
    same_rhythm += [n for bar in range(13, 21) for n in _falling(bar)]
    records, _ = _run(same_rhythm)
    tally = axis_tally(records, floor=1)
    assert (tally["contour_only"], tally["rhythm_only"]) == (1, 0), tally

    same_contour = [n for bar in range(1, 13) for n in _rising(bar)]
    same_contour += [n for bar in range(13, 21) for n in _rising_quavers(bar)]
    records, _ = _run(same_contour)
    tally = axis_tally(records, floor=1)
    assert (tally["contour_only"], tally["rhythm_only"]) == (0, 1), tally


def check_the_joint_distribution_partitions_n() -> None:
    """The identity the report rests on: three cells, never four.

    REJECTS a tally where a pair fell through every joint cell -- which is what a reader sees
    if the bucket key and the comparison ever stop asking the same question."""
    rows = [n for bar in range(1, 13) for n in _rising(bar)]
    rows += [n for bar in range(13, 21) for n in _falling(bar)]
    rows += [n for bar in range(21, 25) for n in _rising_quavers(bar)]
    records, _ = _run(rows)
    for floor in (1, 4):
        tally = axis_tally(records, floor=floor)
        assert tally["contour_only"] + tally["rhythm_only"] + tally["both_axes"] == tally["n"], (
            f"floor {floor}: the joint cells {tally} do not partition n")
        assert set(AXES) <= set(tally), f"floor {floor} lost an axis key: {sorted(tally)}"


def check_an_empty_floor_still_states_every_axis_as_zero() -> None:
    """REJECTS a tally that reported an ABSENT key where the answer is zero: a reader cannot
    tell 'no pair cleared this floor' from 'this axis was not measured'."""
    rows = [n for bar in range(1, 13) for n in _rising(bar)]
    rows += [n for bar in range(13, 15) for n in _falling(bar)]
    records, _ = _run(rows)
    tally = axis_tally(records, floor=8)
    assert tally["n"] == 0, tally
    assert all(tally[axis] == 0 for axis in AXES), tally


def check_a_tiling_is_not_counted_as_a_second_rhythm() -> None:
    """REJECTS reading a statement-PERIOD change as a note-value change. Four semiquavers and
    the twelve that are three of them are one unbroken stream of one note value."""
    quarter = (_S, _S, _S, _S)
    assert is_tiling(quarter, quarter * 3), "a whole-bar tiling of the cell is a tiling"
    assert not is_tiling(quarter, quarter), "equal lengths are the same period, not a tiling"
    assert not is_tiling(quarter, (_E, _E, _E, _E)), "a real note-value change is not a tiling"
    short = FigureRead(rank=1, bars=9, intervals=(1, 1, 1), durations=quarter)
    long = FigureRead(rank=2, bars=5, intervals=(1, 1, 1, 1, 1, -5, 1, 1, 1, 1, 1),
                      durations=quarter * 3)
    axes = compare(short, long)
    assert axes["rhythm_differs"] and axes["rhythm_is_a_tiling"], axes
    assert not axes["rhythm_differs_beyond_period"], (
        "a tiling was counted as a note-value change, which overstates the rhythm axis")


def check_the_overlap_contour_test_is_the_live_companion_gate() -> None:
    """The corpus number must answer the gate the engine actually runs: a PREFIX comparison.

    REJECTS a whole-tuple contour test here -- `device_schedule_seat.companion_admits` compares
    `_contour(cell)[:n] != _contour(head)[:n]`, and #0508 records that the whole-tuple form
    admits the head SUBDIVIDED. A corpus count taken on the wrong form measures nothing about
    the gate it is cited against."""
    head = FigureRead(rank=1, bars=9, intervals=(-7, 7, -7), durations=(_S, _S * 3, _S, _S * 3))
    subdivided = FigureRead(rank=2, bars=5, intervals=(-7, 7, -7, 1),
                            durations=(_S, _S * 3, _S, _S, _S))
    axes = compare(head, subdivided)
    assert axes["contour_differs"], "different lengths make the whole tuples unequal"
    assert not axes["contour_differs_over_overlap"], (
        "the head SUBDIVIDED must read as the SAME contour over the overlap -- that is the "
        "identity that makes the live gate reject every subdivision")


def check_modal_note_value_is_the_value_currency_bins() -> None:
    """REJECTS a modal read taken over the intervals or over a sorted copy: it is the most
    common DURATION, which is what `cell_currency` bins into 8th / 16th / 32nd."""
    mixed = FigureRead(rank=1, bars=8, intervals=(1, 1, 1),
                       durations=(_E, _S, _S, _S))
    assert modal_note_value(mixed) == _S, modal_note_value(mixed)
    assert signs_of(mixed) == (1, 1, 1), signs_of(mixed)


def check_an_inventory_depth_of_zero_throws() -> None:
    """REJECTS a silent empty ranking: a depth of zero is a caller's bug, not a request for
    nothing (L021)."""
    with pytest.raises(AssertionError, match="at least one figure"):
        ranked_figures({}, depth=0)
