"""The library spin's RESTATEMENT operations (counterpoint.spin_restate; subject_quality_first.md P5, addendum A3):
the operation contract over an exhaustive grid, SEQ's step drawn over Bach's renormalised marginal, the MUST-REJECT
fixtures for every exclusion, and the source values a kept restatement reuses. C major and level 0 = C unless
stated."""
import random
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from math import sqrt

import pytest

from common.constants import SEQUENCE_STATEMENTS_MAX, SPIN_RESTATEMENT_OPERATIONS
from counterpoint.gesture_figure import currency
from counterpoint.gesture_source import classify
from counterpoint.spin_lay import lay_restatement
from counterpoint.spin_seam import SpinContext, clean_seam
from counterpoint.spin_table import SpinTable, spin_tables
from counterpoint.spin_restate import (
    FRAG, INV, RESTATE_OPERATIONS, RETRO, SEQ, SEQ_MOD, kept_values, motion_cell, restate, seq_levels, seq_steps)
from counterpoint.subject_heads_library import library_shapes_by_count
from theory.cell_sequence import continues_run, diffs, longest_sequence_statements
from theory.metric_grid import state_after

_UNIT: Fraction = Fraction(1, 16)
_RHYTHM: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 16), Fraction(1, 16), Fraction(1, 8), Fraction(1, 8),
                                 Fraction(1, 4))
# One admitted head per class and length (each checked against the live library below).
_HEADS: tuple[tuple[int, ...], ...] = (
    (0, 1, 2), (0, -1, 0), (0, 2, 4), (0, 0, -1), (0, 3, 2), (0, 7, 7),
    (0, 1, 2, 3), (0, -1, 0, 1), (0, -1, 0, -3), (0, 0, -1, -2), (0, 3, 2, 3), (0, 2, 4, 7),
    (0, 1, 2, 3, 4), (0, 1, 2, 1, 0), (0, -1, 0, -3, 0), (0, 1, 2, 2, 3), (0, 1, -3, -2, -1), (0, 2, 4, 7, 4),
    (0, 1, 2, 3, 4, 5), (0, 1, 0, -1, 0, 1), (0, 1, 2, 1, 0, 4), (0, 1, 2, 2, 3, 4), (0, 3, 2, 1, 0, -1),
    (0, 2, 4, 7, 4, 2),
)
_INCOMING: range = range(-7, 8)
_SEEDS: range = range(200)
_EXPECT_DRAWS: int = 10_000
_SE_BOUND: int = 3


def _ctx(head: tuple[int, ...], *, key: str = "C", opening: int = 1, table: SpinTable | None = None,
         head_class: str | None = None, values: tuple[Fraction, ...] | None = None) -> SpinContext:
    h = len(head)
    return SpinContext(head_levels=head, head_values=values if values is not None else _RHYTHM[:h],
                       head_class=head_class if head_class is not None else classify(head), opening_degree=opening,
                       home_key=key, metre=(4, 4), h=h, table=table if table is not None else spin_tables()[h],
                       unit=_UNIT)


def _table(h: int, *, entry: dict | None = None, params: dict | None = None) -> SpinTable:
    """The committed h table with some sections replaced (a fixture)."""
    base: SpinTable = spin_tables()[h]
    return replace(base, entry={**base.entry, **(entry or {})}, params={**base.params, **(params or {})})


def _seq_only(h: int, steps: dict[int, int]) -> SpinTable:
    return _table(h, params={SEQ: {"step": steps, "restatements": {1: sum(steps.values())}}})


def _stepwise(shape: tuple[int, ...]) -> bool:
    return all(abs(x) == 1 and x == shape[0] for x in shape)


def _signs(shape: tuple[int, ...]) -> tuple[int, ...]:
    return tuple((x > 0) - (x < 0) for x in shape)


def _mirror(shape: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(-x for x in shape)


def _subcells(cell: tuple[int, ...]) -> set[tuple[int, ...]]:
    return {cell[at:at + n] for n in range(2, len(cell)) for at in range(len(cell) - n + 1)}


def _forms(cell: tuple[int, ...], ctx: SpinContext) -> set[tuple[int, ...]]:
    """The retro forms the table offers that are neither the cell nor its mirror."""
    shapes = {"retrograde": _mirror(cell[::-1]), "retro_inversion": cell[::-1]}
    return {shapes[f] for f, n in ctx.table.offered(RETRO, "form").items()
            if n > 0 and shapes[f] not in (cell, _mirror(cell))}


def _mods(cell: tuple[int, ...]) -> set[tuple[int, ...]]:
    one = {cell[:i] + (x + m,) + cell[i + 1:] for i, x in enumerate(cell) for m in (1, -1) if (x + m) * x > 0}
    return one | {tuple(2 * x for x in cell)}


def _shapes(operation: str, cell: tuple[int, ...], ctx: SpinContext) -> set[tuple[int, ...]]:
    """The shapes an entry-drawn operation may state (an independent oracle)."""
    return {INV: {_mirror(cell)}, RETRO: _forms(cell, ctx), SEQ_MOD: _mods(cell), FRAG: _subcells(cell)}[operation]


def _may_refuse(operation: str, cell: tuple[int, ...], steps: dict[int, int], ctx: SpinContext) -> bool:
    """Whether *operation* may return None here (SEQ's admissible *steps* given): below its minimum, or (entry-drawn)
    a stepwise shape it could enter as a run."""
    if operation == SEQ:
        return not steps
    if len(cell) < 2:
        return True
    shapes = _shapes(operation, cell, ctx)
    return not shapes or any(_stepwise(s) and s[0] in ctx.table.entries(operation) for s in shapes)


def _states_its_shape(operation: str, out: list[int], cell: tuple[int, ...], incoming: int, steps: dict[int, int],
                      ctx: SpinContext) -> bool:
    """The operation's output is its authored shape, entered as its contract says (SEQ's admissible *steps* given)."""
    shape: tuple[int, ...] = tuple(diffs(out))
    if operation == SEQ:
        return shape == cell and out[0] in steps
    entered: bool = out[0] - incoming in ctx.table.entries(operation) and not continues_run(shape, out[0] - incoming)
    if operation == SEQ_MOD:
        moved = [abs(a - b) for a, b in zip(shape, cell)]
        return entered and _signs(shape) == _signs(cell) and (
            shape == tuple(2 * x for x in cell) or sorted(moved)[-2:] in ([0, 1], [1]))
    return entered and shape in _shapes(operation, cell, ctx)


def check_the_fixture_heads_are_admitted_library_heads() -> None:
    admitted = {shape for rows in library_shapes_by_count().values() for shape, _ in rows}
    assert set(_HEADS) <= admitted
    assert set(RESTATE_OPERATIONS) == set(SPIN_RESTATEMENT_OPERATIONS)


def check_motion_cell_drops_the_heads_zeros() -> None:
    assert motion_cell((0, 0, 2)) == [2]
    assert motion_cell((0, 1, 1, 3)) == [1, 2]
    assert motion_cell((0, 2, 4)) == [2, 2]


def check_motion_cell_refuses_a_head_over_r2s_cap() -> None:
    """MUST-REJECT: an all-zero head, and a head repeating twice, are no library heads."""
    with pytest.raises(AssertionError, match="R2's head cap"):
        motion_cell((0, 0, 0))
    with pytest.raises(AssertionError, match="R2's head cap"):
        motion_cell((0, 0, 0, 2))


@pytest.mark.parametrize("operation", SPIN_RESTATEMENT_OPERATIONS)
def check_every_operation_keeps_the_contract(operation: str) -> None:
    """Exhaustively: None only where the operation may refuse (for SEQ exactly when no step is left), else its first
    note off the incoming note, no zero interval, never a cell stated three times, and its own shape."""
    for head in _HEADS:
        cell = tuple(motion_cell(head))
        for key in ("C", "Am"):
            for opening in (1, 5):
                ctx = _ctx(head, key=key, opening=opening)
                for incoming in _INCOMING:
                    steps = seq_steps(incoming=incoming, ctx=ctx)
                    may_refuse = _may_refuse(operation, cell, steps, ctx)
                    for seed in _SEEDS:
                        out = RESTATE_OPERATIONS[operation](incoming=incoming, rng=random.Random(seed), ctx=ctx)
                        if out is None:
                            assert may_refuse, (operation, head, key, opening, incoming, seed)
                            continue
                        assert len(cell) >= 2 and out[0] != incoming and 0 not in diffs(out), (operation, head, out)
                        assert longest_sequence_statements(out) <= SEQUENCE_STATEMENTS_MAX, (operation, head, out)
                        assert _states_its_shape(operation, out, cell, incoming, steps, ctx), (operation, head, incoming, out)


def check_a_head_with_one_motion_interval_has_no_restatement() -> None:
    """MUST-REJECT: C C D and C G' G' restate nothing (the motion cell is one interval)."""
    for head in ((0, 0, -1), (0, 7, 7), (0, 0, 2)):
        ctx = _ctx(head)
        assert all(fn(incoming=i, rng=random.Random(s), ctx=ctx) is None
                   for fn in RESTATE_OPERATIONS.values() for i in _INCOMING for s in range(20))


def check_frag_needs_a_sub_cell_shorter_than_the_cell() -> None:
    """MUST-REJECT: a 3-note head, and a 4-note head with a repeat (motion cell of 2), have no fragment -- and at
    h = 3, where the table cannot draw frag, it never reaches the entry draw."""
    for head in ((0, 1, 2), (0, 2, 4), (0, 0, -1, -2)):
        ctx = _ctx(head)
        assert all(RESTATE_OPERATIONS[FRAG](incoming=i, rng=random.Random(s), ctx=ctx) is None
                   for i in _INCOMING for s in range(20))


def check_seq_the_designs_worked_case() -> None:
    """P5: head C D E, motion cell [1, 1]: s = -2 gives A B C, s = +2 (restart on E) is never drawn, nor s = +3
    (F G A: the scale going on); it states exactly one restatement."""
    ctx = _ctx((0, 1, 2))
    steps = seq_steps(incoming=2, ctx=ctx)
    assert -2 in steps and 2 not in steps and 3 not in steps
    assert restate(start=-2, cell=[1, 1]) == [-2, -1, 0]
    assert all(len(seq_levels(incoming=2, rng=random.Random(s), ctx=ctx)) == 3 for s in range(50))


def check_seq_steps_are_the_hand_derived_admissible_set() -> None:
    """Head C D E off E (h = 3 table steps -10 -5 -4 -3 -2 -1 0 1 2 3 4 5 7). C major: -10 (compound), -5 (octave
    at a restatement), -4 (seventh), 2 (net) and 3 (run) are refused. A minor (A B C off C): the block's raised
    leading note makes s = -2 (F-sharp G-sharp A: a diminished fifth down) and s = 5 (F-sharp: an augmented
    fourth up) and s = -1 (G-sharp: a diminished fourth down) unclean too."""
    table = spin_tables()[3].offered(SEQ, "step")
    major = seq_steps(incoming=2, ctx=_ctx((0, 1, 2)))
    assert major == {s: table[s] for s in (-3, -2, -1, 0, 1, 4, 5, 7)}
    minor = seq_steps(incoming=2, ctx=_ctx((0, 1, 2), key="Am"))
    assert minor == {s: table[s] for s in (-3, 0, 1, 4, 7)}


def check_seq_refuses_the_net_step_off_any_incoming_note() -> None:
    """MUST-REJECT (J5, as written): s == net(cell) is never offered, even off a note other than the head's last,
    where its seam is clean (C D E, then G, then E F G would enter by a third); off the head's last note it is
    the restart on the incoming note."""
    ctx = _ctx((0, 1, 2))
    assert clean_seam(levels=[4, *restate(start=2, cell=[1, 1])], at=1, ctx=ctx, restatement=True,
                      leap_fill_seam=False)
    assert 2 not in seq_steps(incoming=4, ctx=ctx)
    assert 1 in seq_steps(incoming=4, ctx=ctx)


def check_seq_refuses_step_zero_for_a_neighbour_head_only() -> None:
    """MUST-REJECT: the neighbour head C E D restated at its own pitch "refuses to travel"; the same shape read as
    another class may."""
    head = (0, 2, 1)
    assert classify(head) == "neighbour"
    assert 0 not in seq_steps(incoming=1, ctx=_ctx(head))
    assert 0 in seq_steps(incoming=1, ctx=_ctx(head, head_class="scale"))


@pytest.mark.parametrize(("steps", "incoming", "why"), [
    ({2: 5}, 2, "s == net(cell): a restart on the incoming note"),
    ({3: 5}, 2, "run continuation: F G A after C D E"),
    ({-4: 5}, 2, "a seventh down into the block"),
    ({-5: 5}, 2, "an octave at a restatement entry"),
    ({-10: 5}, 2, "wider than an octave"),
    ({-1: 5}, 3, "a tritone: F down to B"),
])
def check_seq_is_unavailable_when_every_step_is_excluded(steps: dict[int, int], incoming: int, why: str) -> None:
    """MUST-REJECT, one exclusion at a time, on head C D E; the control step -2 (A B C) is drawn."""
    ctx = _ctx((0, 1, 2), table=_seq_only(3, steps))
    assert seq_levels(incoming=incoming, rng=random.Random(0), ctx=ctx) is None, why
    control = _ctx((0, 1, 2), table=_seq_only(3, {**steps, -2: 5}))
    assert all(seq_levels(incoming=incoming, rng=random.Random(s), ctx=control) == [-2, -1, 0] for s in range(20))


@pytest.mark.parametrize("head", [(0, 1, 2), (0, -1, 0, 1), (0, 1, 2, 1, 0), (0, 1, 2, 1, 0, 4)])
def check_seq_draws_bachs_renormalised_marginal(head: tuple[int, ...]) -> None:
    """A11: 10,000 SEQ draws for a fixed head off its last note land within 3 SE of spin[h].seq.step
    renormalised over the admissible steps, each step and each direction (up, same, down)."""
    ctx = _ctx(head)
    steps = seq_steps(incoming=head[-1], ctx=ctx)
    total = sum(steps.values())
    rng = random.Random(20260929)
    drawn = Counter(seq_levels(incoming=head[-1], rng=rng, ctx=ctx)[0] for _ in range(_EXPECT_DRAWS))
    assert set(drawn) <= set(steps)
    groups = [(s,) for s in steps] + [tuple(s for s in steps if (s > 0) - (s < 0) == d) for d in (1, 0, -1)]
    for group in (g for g in groups if g):
        p = sum(steps[s] for s in group) / total
        share = sum(drawn[s] for s in group) / _EXPECT_DRAWS
        assert abs(share - p) <= _SE_BOUND * sqrt(p * (1 - p) / _EXPECT_DRAWS), (head, group, share, p)


def check_the_seam_is_judged_as_on_the_whole_line() -> None:
    """Within one run: the seam SEQ's step is drawn under, judged on the incoming note and the block, agrees with
    clean_seam on the whole line (head, an operation, then the block) for every table step, key and opening."""
    for head in _HEADS:
        cell = motion_cell(head)
        if len(cell) < 2:
            continue
        for key in ("C", "Am"):
            for opening in (1, 5):
                ctx = _ctx(head, key=key, opening=opening)
                for prefix in ([*head], [*head, head[-1] - 1, head[-1] + 1]):
                    for s in ctx.table.offered(SEQ, "step"):
                        block = restate(start=s, cell=cell)
                        if block[0] == prefix[-1]:
                            continue
                        alone = clean_seam(levels=[prefix[-1], *block], at=1, ctx=ctx, restatement=True,
                                           leap_fill_seam=False)
                        whole = clean_seam(levels=[*prefix, *block], at=len(prefix), ctx=ctx, restatement=True,
                                           leap_fill_seam=False)
                        assert alone == whole, (head, key, opening, prefix, s)


def check_an_entry_that_continues_the_run_is_no_restatement() -> None:
    """MUST-REJECT: C D E F inverted and entered a step down (G F E D ...), or its fragment entered a step up, is
    a run going on: None. The control entry of a third is stated."""
    head = (0, 1, 2, 3)
    run_down = _ctx(head, table=_table(4, entry={INV: {-1: 3}}))
    assert all(RESTATE_OPERATIONS[INV](incoming=3, rng=random.Random(s), ctx=run_down) is None for s in range(30))
    third = _ctx(head, table=_table(4, entry={INV: {-2: 3}}))
    assert RESTATE_OPERATIONS[INV](incoming=3, rng=random.Random(0), ctx=third) == [1, 0, -1, -2]
    run_up = _ctx(head, table=_table(4, entry={FRAG: {1: 3}}))
    assert all(RESTATE_OPERATIONS[FRAG](incoming=3, rng=random.Random(s), ctx=run_up) is None for s in range(30))
    assert RESTATE_OPERATIONS[FRAG](incoming=3, rng=random.Random(0), ctx=_ctx(head, table=_table(
        4, entry={FRAG: {2: 3}}))) == [5, 6, 7]


def check_retro_has_no_form_for_a_cell_that_is_its_own_retrograde() -> None:
    """MUST-REJECT: a scale (C D E), a neighbour (C D C) and a palindrome (C D F G) have no retro form distinct
    from the cell and its mirror."""
    for head in ((0, 1, 2), (0, 1, 0), (0, 1, 3, 4)):
        ctx = _ctx(head)
        assert all(RESTATE_OPERATIONS[RETRO](incoming=i, rng=random.Random(s), ctx=ctx) is None
                   for i in _INCOMING for s in range(20))


def check_seq_mod_never_makes_a_zero() -> None:
    """C D C's cell [1, -1]: a step moved keeping its sign is [2, -1] or [1, -2] (never [0, -1] or [1, 0]); scaled
    it is [2, -2]."""
    ctx = _ctx((0, 1, 0))
    shapes = {tuple(diffs(out)) for s in range(300) for i in (3, 5)
              if (out := RESTATE_OPERATIONS[SEQ_MOD](incoming=i, rng=random.Random(s), ctx=ctx)) is not None}
    assert shapes == {(2, -1), (1, -2), (2, -2)}


def check_kept_values_are_the_heads_own() -> None:
    """P5: a kept SEQ of C D E (8th 16th 16th) takes the head's own 8th-16th-16th, and spin_lay lays exactly
    those values when the kept rhythm is drawn."""
    ctx = _ctx((0, 1, 2))
    out = seq_levels(incoming=2, rng=random.Random(1), ctx=ctx)
    kept = kept_values(operation=SEQ, levels=out, ctx=ctx)
    assert kept == (Fraction(1, 8), Fraction(1, 16), Fraction(1, 16))
    cells = lay_restatement(kept=kept, odds={"kept": 1, "fresh": 0}, currency=currency("F.scale"), remaining=64,
                            state=state_after(values=ctx.head_values, metre=ctx.metre), unit=_UNIT,
                            rng=random.Random(0))
    assert [c * _UNIT for c in cells] == list(kept)


def check_kept_values_hold_the_heads_repeat_and_place_a_fragment() -> None:
    """A hammer head's repeated note is held (C C D E as 8ths restates C D E as crotchet 8th 8th); a fragment
    reuses the values of its first place in the cell; RETRO keeps the head's values in order."""
    eighth = Fraction(1, 8)
    hammer = _ctx((0, 0, 1, 2), values=(eighth,) * 4)
    assert kept_values(operation=INV, levels=[5, 4, 3], ctx=hammer) == (Fraction(1, 4), eighth, eighth)
    head = (0, 1, 2, 1, 0)
    values = (Fraction(1, 8), Fraction(1, 16), Fraction(3, 16), Fraction(1, 4), Fraction(1, 2))
    ctx = _ctx(head, values=values)
    assert kept_values(operation=FRAG, levels=[4, 5, 6], ctx=ctx) == values[0:3]
    assert kept_values(operation=FRAG, levels=[4, 5, 4], ctx=ctx) == values[1:4]
    assert kept_values(operation=FRAG, levels=[4, 3, 2], ctx=ctx) == values[2:5]
    assert kept_values(operation=FRAG, levels=[4, 5, 4, 3], ctx=ctx) == values[1:5]
    assert kept_values(operation=RETRO, levels=[3, 2, 1, 2, 3], ctx=_ctx((0, 2, 1, 2, 4), values=values)) == values


def check_kept_values_refuses_an_output_it_did_not_restate() -> None:
    """MUST-REJECT: a fragment no sub-cell of the head's, a SEQ of the wrong length, an operation that restates
    nothing."""
    ctx = _ctx((0, 1, 2, 1, 0))
    with pytest.raises(AssertionError, match="names its source"):
        kept_values(operation=FRAG, levels=[4, 6, 8], ctx=ctx)
    with pytest.raises(AssertionError, match="names its source"):
        kept_values(operation=SEQ, levels=[4, 5, 6], ctx=ctx)
    with pytest.raises(AssertionError, match="names its source"):
        kept_values(operation="run", levels=[4, 5, 6, 7, 8], ctx=ctx)


def check_a_operation_is_a_function_of_its_seed() -> None:
    ctx = _ctx((0, 2, 4, 7, 4), key="Am", opening=5)
    for fn in RESTATE_OPERATIONS.values():
        assert [fn(incoming=3, rng=random.Random(s), ctx=ctx) for s in range(30)] == [
            fn(incoming=3, rng=random.Random(s), ctx=ctx) for s in range(30)]
