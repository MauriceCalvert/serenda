"""The cell grammar's COUNTS, read and checked (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

What the line draws WITH rather than what it realises with: the family's shape vocabulary per (phase,
bar position) from `line_cells.yaml`, its pooled move table and return rates from `line_moves.yaml`, and
each prelude's own figure habit from `line_habits.yaml`. Split from `solo_line_cell_grammar` at M008.

Everything is checked as it is read -- a context that counts no move, a return of more than it saw, a
shape whose token will not parse -- so a mis-promoted table fails here, naming the entry, rather than as
a line that leaps where Bach never did.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain_figure import FIGURE_CONTEXTS, FIGURE_PLACES
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_shape import Shape, parse_shape

_RETURN = "shape"                 # the return strength a line draws: the same shape, realised afresh
MOVE_COUNTS = ("exact_repeat", "refit", "new_shape")


@dataclass(frozen=True)
class Habit:
    """One prelude's own figure habit: how ITS cells moved, and how often one restated the shape two
    back. A composition draws one and keeps it (`solo_line_cell_grammar.draw_habit`)."""
    name:    str
    moves:   dict[tuple[str, str], dict[str, int]]
    returns: dict[tuple[str, str], float]


def parse_habits(*, habits: dict, where: str) -> tuple[Habit, ...]:
    """One `Habit` per prelude, in name order so the draw is stable."""
    block = part.need(habits, "habits", dict, where)
    found = tuple(
        Habit(name=str(name),
              moves={_cell(key): dict(part.need(rows, key, dict, where)["value"])
                     for key in rows if key.startswith("moves.")},
              returns={_cell(key): _rate(part.need(rows, key, dict, where)["value"], where=where)
                       for key in rows if key.startswith("returns.")})
        for name, rows in sorted((k, v) for k, v in block.items() if k != "note"))
    assert found, f"{where}: no prelude names a figure habit"
    for habit in found:
        _check(habit=habit, where=where)
    return found


def _cell(key: str) -> tuple[str, str]:
    context, _, place = key.split(".", 1)[1].partition("/")
    return context, place


def _rate(counts: dict, *, where: str) -> float:
    total, seen = counts["n"], counts[_RETURN]
    assert type(total) is int and type(seen) is int and 0 <= seen <= total, f"{where}: {seen} of {total}"
    return (seen / total) if total else 0.0


def _check(*, habit: Habit, where: str) -> None:
    for context in FIGURE_CONTEXTS:
        for place in FIGURE_PLACES:
            cell = (context, place)
            assert cell in habit.moves and cell in habit.returns, (
                f"{where}: the habit {habit.name!r} names no {context}/{place}")
            counts = habit.moves[cell]
            assert set(counts) == set(MOVE_COUNTS) and all(
                type(n) is int and n >= 0 for n in counts.values()), (
                f"{where}: the habit {habit.name!r} {context}/{place} {counts} must count each of {MOVE_COUNTS}")


def parse_currency(*, cells: dict, where: str) -> Fraction:
    """The note value a shape's onsets count in, read off the promoted grain."""
    found = part.need(part.need(part.need(part.need(
        cells, "grain", dict, where), "family", dict, where),
        "currency_whole_notes", dict, where), "value", str, where)
    assert all(c.isdigit() or c == "/" for c in found), f"{where}: a currency {found!r} is not a fraction"
    return Fraction(found)


def parse_vocabulary(*, cells: dict, where: str) -> dict[tuple[str, str], tuple[tuple[Shape, int], ...]]:
    """`(phase, place) -> the shapes written there, with the family's counts`."""
    block = part.need(cells, "vocabulary", dict, where)
    out: dict[tuple[str, str], tuple[tuple[Shape, int], ...]] = {}
    for name in (k for k in block if k != "note"):
        phase, _, place = str(name).partition("/")
        assert place in FIGURE_PLACES, f"{where}: vocabulary cell {name!r} does not end in one of {FIGURE_PLACES}"
        counts = part.need(part.need(block, name, dict, where), "counts", dict, where)
        found = part.need(counts, "value", dict, where)
        assert found, f"{where}: vocabulary cell {name!r} counts no shape"
        out[(phase, place)] = tuple(
            (parse_shape(str(token), f"{where} {name}"), _count(n, where=where, name=name))
            for token, n in sorted(found.items()))
    assert out, f"{where}: the vocabulary is empty"
    return out


def parse_moves(*, moves: dict, where: str) -> dict[tuple[str, str], dict[str, int]]:
    """`(context, place) -> the family's count of each move there`."""
    found = part.need(moves, "moves", dict, where)
    out: dict[tuple[str, str], dict[str, int]] = {}
    for context in FIGURE_CONTEXTS:
        for place in FIGURE_PLACES:
            name = f"{context}/{place}"
            counts = part.need(part.need(found, name, dict, where), "value", dict, where)
            assert set(counts) == set(MOVE_COUNTS) and all(
                type(n) is int and n >= 0 for n in counts.values()), (
                f"{where}: moves.{name} {counts} must count each of {MOVE_COUNTS}")
            out[(context, place)] = dict(counts)
    return out


def parse_returns(*, moves: dict, where: str) -> dict[tuple[str, str], float]:
    """`(context, place) -> the share of windows restating the SHAPE of the cell two back`."""
    found = part.need(moves, "returns", dict, where)
    out: dict[tuple[str, str], float] = {}
    for context in FIGURE_CONTEXTS:
        for place in FIGURE_PLACES:
            name = f"{context}/{place}"
            counts = part.need(part.need(found, name, dict, where), "value", dict, where)
            total = part.need(counts, "n", int, f"{where} returns.{name}")
            seen = part.need(counts, _RETURN, int, f"{where} returns.{name}")
            assert 0 <= seen <= total, f"{where}: returns.{name} has {seen} of {total}"
            out[(context, place)] = (seen / total) if total else 0.0
    return out


def _count(n: object, *, where: str, name: str) -> int:
    assert type(n) is int and n > 0, f"{where}: vocabulary cell {name!r} has a non-positive count {n!r}"
    return n
