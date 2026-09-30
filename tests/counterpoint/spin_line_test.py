"""The LINE operations' contract (counterpoint.spin_line; subject_quality_first.md P5, addendum A3): RUN, LEAP_FILL
and SEQ_NEW enter off the incoming note, hold no zero interval, state no cell three times, draw only what P5 and A3
author, and return None below their minimum. Exhaustive over incoming levels -7..7 x C / Am x openings 1 / 5 x 200
seeds x a fixture set of admitted heads, on the committed spin table; fixture tables pin the worked examples and the
must-reject cases. C major and level 0 = C unless stated."""
import random
from collections.abc import Callable, Iterator
from fractions import Fraction
from functools import lru_cache

import pytest

from common.constants import SEQUENCE_STATEMENTS_MAX, SPIN_OPERATIONS
from counterpoint.gesture_source import classify
from counterpoint.spin_seam import SpinContext, admissible, clean_seam
from counterpoint.spin_table import SpinTable, spin_tables
from counterpoint.spin_line import (
    fresh_sequence_levels, leap_fill_levels, leap_fill_seam_form, run_levels)
from counterpoint.subject_heads_library import HEAD_LENGTHS, library_shapes_by_count
from theory.cell_sequence import chained_statements, continues_run, diffs, longest_sequence_statements

_EIGHTH: Fraction = Fraction(1, 8)
_UNIT: Fraction = Fraction(1, 16)
_INCOMING: range = range(-7, 8)
_KEYS: tuple[str, ...] = ("C", "Am")
_OPENINGS: tuple[int, ...] = (1, 5)
_SEEDS: range = range(200)
_HEADS_PER_H: int = 2
_Operation = Callable[..., list[int] | None]
_OPERATIONS: dict[str, _Operation] = {"run": run_levels, "leap_fill": leap_fill_levels, "seq_new": fresh_sequence_levels}
_Output = tuple[SpinContext, int, list[int] | None]


def _ctx(head: tuple[int, ...] = (0, 2, 4), key: str = "C", opening: int = 1,
         table: SpinTable | None = None) -> SpinContext:
    h = len(head)
    return SpinContext(head_levels=head, head_values=(_EIGHTH,) * h, head_class=classify(head),
                       opening_degree=opening, home_key=key, metre=(4, 4), h=h,
                       table=table if table is not None else spin_tables()[h], unit=_UNIT)


def _heads() -> list[tuple[int, ...]]:
    """The fixture set of ADMITTED heads: the most common drawable shapes of each head length."""
    shapes = library_shapes_by_count()
    return [shape for h in HEAD_LENGTHS for shape, _count in shapes[h][:_HEADS_PER_H]]


@lru_cache(maxsize=len(_OPERATIONS))
def _outputs(operation: str) -> tuple[_Output, ...]:
    """Every output of *operation* over the exhaustive grid, drawn once per operation."""
    contexts = [_ctx(head, key, opening) for head in _heads() for key in _KEYS for opening in _OPENINGS]
    return tuple((ctx, incoming, _OPERATIONS[operation](incoming=incoming, rng=random.Random(seed), ctx=ctx))
                 for ctx in contexts for incoming in _INCOMING for seed in _SEEDS)


def _drawn(operation: str) -> Iterator[tuple[SpinContext, int, list[int]]]:
    return ((ctx, incoming, out) for ctx, incoming, out in _outputs(operation) if out is not None)


def _table(entry: dict[int, int] | None = None, **params: dict[str, dict[object, int]]) -> SpinTable:
    """A fixture h = 3 table: every operation placed and entering by *entry* (a step up by default)."""
    return SpinTable(subjects=1, no_operation=0, roles={operation: {"only": 1} for operation in SPIN_OPERATIONS}, k={},
                     entry={operation: dict(entry or {1: 1}) for operation in SPIN_OPERATIONS}, params=params,
                     rhythm_kept={}, hold={}, hold_role={}, hold_operation={})


def _seq_new(kind: str, length: int, step: int, way: str = "up", entry: int = 1) -> SpinTable:
    """A fixture table whose SEQ_NEW can draw only one kind, length, direction, entry and step."""
    figure = "run" if kind == "run" else "neigh"
    return _table({entry: 1}, seq_new={"kind": {kind: 1}, "length": {length: 1}, "step": {step: 1}},
                  **{figure: {"direction": {way: 1}}})


def _one(operation: _Operation, table: SpinTable, incoming: int = 0, head: tuple[int, ...] = (0, 2, 4),
         seed: int = 0) -> list[int] | None:
    return operation(incoming=incoming, rng=random.Random(seed), ctx=_ctx(head, table=table))


@pytest.mark.parametrize("operation", sorted(_OPERATIONS))
def check_every_operation_enters_off_the_incoming_note_with_no_zero_interval(operation: str) -> None:
    """P5's contract, exhaustively: the first level is not the incoming one, and no interval is a unison."""
    for _ctx_, incoming, out in _drawn(operation):
        line = [incoming, *out]
        assert out[0] != incoming and 0 not in diffs(line), (operation, incoming, out)


@pytest.mark.parametrize("operation", sorted(_OPERATIONS))
def check_no_operation_states_a_cell_three_times(operation: str) -> None:
    """Q3(a) from one operation: no cell of the operation, its entry included, is stated more than SEQUENCE_STATEMENTS_MAX
    times."""
    for _ctx_, incoming, out in _drawn(operation):
        assert longest_sequence_statements([incoming, *out]) <= SEQUENCE_STATEMENTS_MAX, (operation, incoming, out)


def check_run_is_monotone_steps_of_a_mined_length() -> None:
    """RUN: one direction, by steps, at a length Bach's table holds -- and always drawable on the committed one."""
    assert all(out is not None for _c, _i, out in _outputs("run"))
    for ctx, _incoming, out in _drawn("run"):
        assert len(set(diffs(out))) == 1 and abs(diffs(out)[0]) == 1, out
        assert ctx.table.offered("run", "length")[len(out)] > 0, out


def check_leap_fill_leaps_a_fourth_to_an_octave_and_answers_it_by_two_to_four_steps() -> None:
    """LEAP_FILL: the leap (the entry in the seam form, the first interval inside) is a fourth to an octave, the
    fill 2-4 steps back against it; the seam form never falls a seventh (A3); both forms are drawn."""
    forms: set[bool] = set()
    for _ctx_, incoming, out in _drawn("leap_fill"):
        seam = leap_fill_seam_form(out)
        forms.add(seam)
        line = [incoming, *out] if seam else out
        leap, fill = line[1] - line[0], diffs(line[1:])
        assert 3 <= abs(leap) <= 7 and 2 <= len(fill) <= 4 and all(step == -1 if leap > 0 else step == 1
                                                                     for step in fill), (incoming, out)
        assert not (seam and leap == -6), f"a falling seventh restarts {incoming} -> {out}"
    assert forms == {True, False}
    assert all(out is not None for _c, _i, out in _outputs("leap_fill"))


def _fresh_cell_ok(ctx: SpinContext, cell: list[int]) -> bool:
    """The authored kinds of 2-3 intervals: a run, a neighbour out and back, a turn about its axis -- never the
    head's cell or its mirror."""
    head = diffs(ctx.head_levels)
    d = cell[0]
    shapes = [[d, d], [d, d, d], [d, -d], [d, -d, -d]]
    return abs(d) == 1 and cell in shapes and cell not in (head, [-x for x in head])


def check_seq_new_states_a_fresh_cell_in_exactly_the_bound_of_blocks_at_a_clean_step() -> None:
    """SEQ_NEW: exactly SEQUENCE_STATEMENTS_MAX statements of a fresh authored cell, at a step that is not
    net(cell), not run-continuing, not 0 for a neighbour, entering each restatement by a clean seam (A3)."""
    kinds: set[int] = set()
    for ctx, _incoming, out in _drawn("seq_new"):
        width = len(out) // SEQUENCE_STATEMENTS_MAX
        cell, step = diffs(out[:width]), out[width] - out[0]
        kinds.add(len(cell) * 10 + sum(1 for x in cell if x != cell[0]))
        assert len(out) == SEQUENCE_STATEMENTS_MAX * width and _fresh_cell_ok(ctx, cell), out
        assert chained_statements(out, 0, cell) == SEQUENCE_STATEMENTS_MAX, out
        assert step != sum(cell) and not continues_run(cell, step - sum(cell)), out
        assert not (len(cell) == 2 and cell[0] != cell[1] and step == 0), out
        assert all(clean_seam(levels=out, at=j * width, ctx=ctx, restatement=True, leap_fill_seam=False)
                   for j in range(1, SEQUENCE_STATEMENTS_MAX)), out
    assert kinds == {20, 30, 21, 32}, f"not every authored kind and length was drawn: {sorted(kinds)}"


@pytest.mark.parametrize("operation", sorted(_OPERATIONS))
def check_a_operation_is_deterministic_in_its_stream(operation: str) -> None:
    """The same stream draws the same levels (no hidden randomness)."""
    for seed in range(20):
        ctx = _ctx((0, 2, 4), "Am", 5)
        assert _OPERATIONS[operation](incoming=3, rng=random.Random(seed), ctx=ctx) == _OPERATIONS[operation](
            incoming=3, rng=random.Random(seed), ctx=ctx)


def check_the_worked_examples() -> None:
    """P5's predictions, C major: RUN (incoming G, 4 notes, down, entry -1) F E D C; LEAP_FILL (incoming D, up a
    fourth, 2 steps, seam form) G F E; SEQ_NEW ([1, -1], step -1, 2 blocks) D E D, C D C."""
    run = _table({-1: 1}, run={"length": {4: 1}, "direction": {"down": 1}})
    assert _one(run_levels, run, incoming=4) == [3, 2, 1, 0]
    seam = _table(leap_fill={"at": {"seam": 1}, "leap": {3: 1}, "direction": {"up": 1}, "fill": {2: 1}})
    assert _one(leap_fill_levels, seam, incoming=1) == [4, 3, 2]
    assert _one(fresh_sequence_levels, _seq_new("neighbour", 2, -1)) == [1, 2, 1, 0, 1, 0]


def check_the_seq_new_worked_example_is_itself_an_oscillation() -> None:
    """A DOCUMENTED FACT for the chain: P5's own SEQ_NEW example D E D C D C holds D C D C, an x, -x, x (D006),
    so the caller's seam predicate refuses it after any line (here the head C E G); a neighbour cell stated a
    step away always oscillates, and a third away it does not."""
    ctx = _ctx()
    assert not admissible(line_levels=[0, 2, 4], cand_levels=[1, 2, 1, 0, 1, 0], ctx=ctx, restatement=False,
                          leap_fill_seam=False)
    assert admissible(line_levels=[0, 2, 4], cand_levels=[1, 2, 1, 3, 4, 3], ctx=ctx, restatement=False,
                      leap_fill_seam=False)


def check_leap_fill_inside_form_enters_by_a_drawn_entry_then_leaps() -> None:
    """The inside form: entry (+1 here), then the leap (a fifth down), then two steps back up."""
    inside = _table({1: 1}, leap_fill={"at": {"inside": 1}, "leap": {4: 1}, "direction": {"down": 1},
                                       "fill": {2: 1}})
    out = _one(leap_fill_levels, inside, incoming=0)
    assert out == [1, -3, -2, -1] and not leap_fill_seam_form(out)


def check_leap_fill_seam_form_admits_a_rising_seventh_and_never_draws_a_falling_one() -> None:
    """A3: the seam form may rise a seventh; a table offering the seam form only a seventh down leaves nothing
    (MUST-REJECT: None), while the inside form may still fall a seventh inside its figure."""
    rising = _table(leap_fill={"at": {"seam": 1}, "leap": {6: 1}, "direction": {"up": 1}, "fill": {2: 1}})
    assert _one(leap_fill_levels, rising) == [6, 5, 4]
    falling = _table(leap_fill={"at": {"seam": 1}, "leap": {6: 1}, "direction": {"down": 1}, "fill": {2: 1}})
    assert _one(leap_fill_levels, falling) is None
    inside = _table(leap_fill={"at": {"inside": 1}, "leap": {6: 1}, "direction": {"down": 1}, "fill": {2: 1}})
    assert _one(leap_fill_levels, inside) == [1, -5, -4, -3]


def check_leap_fill_refuses_below_its_minimum() -> None:
    """MUST-REJECT (None): no leap from a fourth to an octave (a tenth only, a third only), no fill of 2-4
    steps, no form."""
    base = {"at": {"seam": 1}, "leap": {3: 1}, "direction": {"up": 1}, "fill": {2: 1}}
    for section, counts in (("leap", {9: 5}), ("leap", {2: 5}), ("fill", {1: 3, 5: 2}), ("at", {"seam": 0})):
        assert _one(leap_fill_levels, _table(leap_fill={**base, section: counts})) is None, (section, counts)


def check_leap_fill_seam_form_reads_the_second_interval() -> None:
    """MUST-REJECT: an inside form (its second note the leap) is not the seam form; a line too short to be a
    leap-fill is refused."""
    assert leap_fill_seam_form([4, 3, 2]) and not leap_fill_seam_form([1, 5, 4, 3])
    with pytest.raises(AssertionError, match="leap-fill"):
        leap_fill_seam_form([4, 3])


def check_run_refuses_below_its_minimum() -> None:
    """MUST-REJECT (None): a table offering no run length or no direction; a malformed length is refused."""
    assert _one(run_levels, _table(run={"length": {}, "direction": {"up": 1}})) is None
    assert _one(run_levels, _table(run={"length": {3: 1}, "direction": {"up": 0}})) is None
    with pytest.raises(AssertionError, match="run.length"):
        _one(run_levels, _table(run={"length": {1: 1}, "direction": {"up": 1}}))


def check_seq_new_never_takes_the_cells_net_or_a_run_continuing_step() -> None:
    """MUST-REJECT (None): D E F restated at +2 re-strikes F; at +3 it is D E F G A B, a run going on; and a
    neighbour at step 0 (the same notes again). Controls: +4 (a third's seam) is drawn."""
    assert _one(fresh_sequence_levels, _seq_new("run", 2, 2)) is None
    assert _one(fresh_sequence_levels, _seq_new("run", 2, 3)) is None
    assert _one(fresh_sequence_levels, _seq_new("neighbour", 2, 0)) is None
    assert _one(fresh_sequence_levels, _seq_new("run", 2, 4)) == [1, 2, 3, 5, 6, 7]


def check_seq_new_restates_only_across_a_clean_seam() -> None:
    """MUST-REJECT (None), A3 at the restatement entry: D E F then B C D enters by an augmented fourth; D E F
    then F' G' A' enters by an octave, refused at a restatement though clean at any other seam."""
    assert _one(fresh_sequence_levels, _seq_new("run", 2, 5)) is None
    assert _one(fresh_sequence_levels, _seq_new("run", 2, 9)) is None
    ctx = _ctx()
    assert clean_seam(levels=[1, 2, 3, 10, 11, 12], at=3, ctx=ctx, restatement=False, leap_fill_seam=False)


def check_seq_new_never_restates_the_heads_cell() -> None:
    """MUST-REJECT (None): after the scale head C D E, a two-step run up or down is the head's cell or its
    mirror (seq, not seq_new); after the arpeggio head C E G it is fresh."""
    for way in ("up", "down"):
        assert _one(fresh_sequence_levels, _seq_new("run", 2, 4, way), head=(0, 1, 2)) is None, way
    assert _one(fresh_sequence_levels, _seq_new("run", 2, 4), head=(0, 2, 4)) is not None


def check_seq_new_turn_is_about_its_entered_axis() -> None:
    """The turn cell is NEIGH's turn4 about the note it enters on: D E D C, then at step -2 B C B A."""
    assert _one(fresh_sequence_levels, _seq_new("turn", 3, -2)) == [1, 2, 1, 0, -1, 0, -1, -2]


def check_seq_new_refuses_an_unauthored_kind() -> None:
    """MUST-REJECT: a kind the composer cannot author (anything but run, neighbour and turn) is refused."""
    table = _table(seq_new={"kind": {"leap": 1}, "length": {2: 1}, "step": {2: 1}}, run={"direction": {"up": 1}})
    with pytest.raises(AssertionError, match="authored kinds"):
        _one(fresh_sequence_levels, table)
