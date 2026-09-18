"""The family's CELL GRAMMAR (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

The whole grammar a line draws with, assembled from three promoted files of the slice the genre names
(`solo_line_slice`), all measured at the family's own grain -- the notated beat, the one unit all three
preludes share (section 11):

- `line_cells.yaml` -- per (phase type, bar position), how often the FAMILY wrote each shape there. A
  new shape is drawn from these counts, so it is the family's vocabulary and not one model's tiles
  (ruling R8).
- `line_moves.yaml` -- how one cell moves to the next in each harmonic context and bar position, and
  the RETURN to the cell two back, pooled over the family.
- `line_habits.yaml` -- the same two tables PER PRELUDE, and a piece draws one of them. Pooling is wrong
  here and the measurement says so: at this grain 1007 repeats a cell in 3 of its 123 same-root windows
  inside a bar, 1008 in 7 of 119 and 1009 in 45 of 176, so the family mean describes no prelude at all.
  A piece that drew it would repeat like none of them; a piece that draws ONE habit repeats like one of
  them, and two pieces on the same form differ in texture as Bach's three do.
- `line_realise.yaml` -- how a shape becomes pitches (`solo_line_cell_tables`).

The readers live beside this: `solo_line_cell_tables` for the realisation tables and
`solo_line_cell_counts` for the vocabulary, the moves and the habits (M008).
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction

from composition_model.solo_line_cell_counts import (Habit, parse_currency, parse_habits, parse_moves,
                                                     parse_returns, parse_vocabulary)
from composition_model.solo_line_cell_tables import CellTables, parse_tables
from composition_model.solo_line_shape import Shape
from composition_model.solo_line_slice import read_grammar

_CELLS_FILE, _MOVES_FILE = "line_cells.yaml", "line_moves.yaml"
_HABITS_FILE, _REALISE_FILE = "line_habits.yaml", "line_realise.yaml"
_HABIT_RNG_SALT = 9311            # the habit draw's own stream, so every hook that asks draws one habit


@dataclass(frozen=True)
class CellGrammar:
    """The whole grammar: what to draw, how often, and how to realise it. `currency` is the note value a
    shape's onsets are counted in -- one sixteenth in all three preludes. `family` is the pooled move
    table, which the gate reads; `habits` are the per-prelude ones, which a piece draws from."""
    tables:     CellTables
    currency:   Fraction
    vocabulary: dict[tuple[str, str], tuple[tuple[Shape, int], ...]]
    family:     Habit
    habits:     tuple[Habit, ...]

    def pool(self, *, phase: str, place: str) -> tuple[tuple[Shape, int], ...]:
        """The shapes the family wrote at that phase and bar position, with their counts."""
        return self.vocabulary.get((phase, place), ())


def draw_habit(*, grammar: CellGrammar, seed: int) -> Habit:
    """The ONE figure habit a composition follows, drawn among the preludes' own.

    A pure function of the seed, as the rest of this Form's draws are, so every hook that asks gets the
    same habit and a seed that repeats its piece repeats its texture."""
    found = grammar.habits
    assert found, "the slice promotes no per-prelude figure habit; a piece has none to draw"
    return found[random.Random(seed + _HABIT_RNG_SALT).randrange(len(found))]


def load_cell_grammar(*, slice_name: str) -> CellGrammar:
    """The slice's promoted cell grammar, every table checked as it is read."""
    where = f"{slice_name}/{_CELLS_FILE}"
    cells = read_grammar(slice_name=slice_name, name=_CELLS_FILE)
    moves = read_grammar(slice_name=slice_name, name=_MOVES_FILE)
    realise = read_grammar(slice_name=slice_name, name=_REALISE_FILE)
    habits = read_grammar(slice_name=slice_name, name=_HABITS_FILE)
    return CellGrammar(tables=parse_tables(realise=realise, where=where),
                       currency=parse_currency(cells=cells, where=where),
                       vocabulary=parse_vocabulary(cells=cells, where=where),
                       family=Habit(name="family", moves=parse_moves(moves=moves, where=where),
                                    returns=parse_returns(moves=moves, where=where)),
                       habits=parse_habits(habits=habits, where=f"{slice_name}/{_HABITS_FILE}"))


