"""The per-cell TRANSFER PASS (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

A cell admits thousands of realisations -- a shape says a note leaps up, and the family's histogram says
a leap up is 2 to 6 diatonic steps -- so a line cannot enumerate its fillings the way S4a did. What the
chain around it actually needs is much smaller: for every pair of (first note, last note), the TOTAL
weight of every realisation of every shape joining them. That is a matrix, and it is what this module
builds.

Everything is counted in DIATONIC POSITIONS relative to the bar's own anchor, 0 at the anchor and
`height` at its ceiling, so the matrix depends on nothing but `(shape, height, root_offset)` -- never on
the key, the octave or the bar. Two bars whose register has the same shape share a cache entry, which is
what makes 200 draws of a piece affordable.

Each realisation weighs as the product of: the family's share of the diatonic step its first note takes
above the chord root; for every other note, how often the family's interval of THAT PROFILE TOKEN landed
on a chord tone, taken for a triad tone and its complement for anything else; and the family's share of
the diatonic size each leap takes. A step token has no freedom at all -- one diatonic step, in its own
direction -- so it contributes one term and no choice, and only a leap is really drawn.

THE ANCHOR is a bar-level fact: the bar stands on its planned bass, and the family sounds that bass in
the bar's first cell in 129 of 193 bars and in a later one in the other 64. So the pass carries one bit
of state beside the position -- whether the anchor is STILL UNTOUCHED -- and splits its result in two:
the mass of realisations that sound the anchor somewhere, and the mass that never does. Carrying the bit
rather than restricting the register is what lets `solo_line_cell_realise` draw from either mass exactly;
a floor on the positions would have said which cells MAY touch the anchor, not which ones DO.
"""
from __future__ import annotations

import functools

import numpy as np

from composition_model.solo_line_cell_tables import CellTables
from composition_model.solo_line_shape import Shape

_TRIAD = frozenset({0, 2, 4})        # diatonic steps above the root that are chord tones
_STEPS = 7
_ANCHOR = 0                          # the diatonic position of the bar's own bass
TOUCHED, UNTOUCHED = 0, 1            # the state bit: has the anchor been sounded yet


def is_chord_tone(position: int, root_offset: int) -> bool:
    """A position counted from the bar's anchor is a triad tone of the bar's own chord."""
    return (position + root_offset) % _STEPS in _TRIAD  # lawcheck: L028 diatonic-degree wrap


def touching(position: int, before: int) -> int:
    """The anchor bit after a note at `position`: once sounded it stays sounded."""
    return TOUCHED if before == TOUCHED or position == _ANCHOR else UNTOUCHED


def state(position: int, bit: int, height: int) -> int:
    """One (position, anchor bit) pair as a flat index into the transfer's square."""
    return bit * (height + 1) + position


@functools.lru_cache(maxsize=None)
def shape_rows(tables: CellTables, shape: Shape, height: int, root_offset: int) -> np.ndarray:
    """The cell's UNNORMALISED weights, `[first][(last, anchor bit)]`. `shape_matrices` normalises these
    and `shape_total` sums them, so a single realisation can be priced in the same units and removed."""
    found = np.diag(_opening(tables=tables, height=height, root_offset=root_offset))
    for token in shape.profile:
        found = found @ _transfer(tables=tables, token=token, height=height, root_offset=root_offset)
    width = height + 1
    return found[:width] + found[width:]            # the first note's own bit is fixed by the note


def shape_total(tables: CellTables, shape: Shape, height: int, root_offset: int) -> float:
    """What `shape_matrices` divides by: the shape's whole mass in this register."""
    return float(shape_rows(tables, shape, height, root_offset).sum())


def shape_matrices(tables: CellTables, shape: Shape, height: int,
                   root_offset: int) -> tuple[np.ndarray, np.ndarray]:
    """`(touch, above)[first][last]`: the share of `shape`'s realisations running between those two
    positions that does, and does not, sound the bar's anchor along the way.

    NORMALISED to the shape's own total, and that is load-bearing. A shape of one note is a product of
    two factors and a shape of four is a product of seven, all of them below one, so a raw mass would
    make the short shape hundreds of times likelier and the line would spin one note where Bach spins
    four. What the family's count says is how often it wrote THAT SHAPE in that cell; what the matrix
    says is which realisations the register leaves. Normalising keeps the two apart, exactly as a move's
    fillings are normalised within the move so the move keeps the family's own share."""
    rows = shape_rows(tables, shape, height, root_offset)
    width, total = height + 1, shape_total(tables, shape, height, root_offset)
    if total <= 0:
        return rows[:, :width], rows[:, width:]
    return rows[:, :width] / total, rows[:, width:] / total


def _opening(*, tables: CellTables, height: int, root_offset: int) -> np.ndarray:
    """The weight of a cell's FIRST note at each state: where above the chord root the family opens.

    Slot 0's chord-tone share is NOT applied on top of this, and that is not an omission. The opening
    table is a distribution over the seven diatonic steps, so the three that are triad tones already sum
    to slot 0's own share -- 0.271 + 0.311 + 0.164 = 0.746, which is exactly what the slot table reports.
    Multiplying the two counts the same measurement twice and lifts the realised share to 0.90."""
    found = np.zeros(2 * (height + 1))
    for position in range(height + 1):
        bit = touching(position, UNTOUCHED)
        found[state(position, bit, height)] = tables.opening[
            (position + root_offset) % _STEPS]                 # lawcheck: L028 diatonic-degree wrap
    return found


def _transfer(*, tables: CellTables, token: int, height: int, root_offset: int) -> np.ndarray:
    """`T[p][q]`: the weight of one profile token moving a note between two states."""
    found = np.zeros((2 * (height + 1), 2 * (height + 1)))
    for size, share in tables.size_table(token):
        for position in range(height + 1):
            landing = position + size
            if 0 <= landing <= height:
                gain = share * tone_weight(tables=tables, token=token, position=landing,
                                           root_offset=root_offset)
                for bit in (TOUCHED, UNTOUCHED):
                    found[state(position, bit, height)][
                        state(landing, touching(landing, bit), height)] = gain
    return found


def tone_weight(*, tables: CellTables, token: int, position: int, root_offset: int) -> float:
    """How often the family's interval of that token landed on a chord tone, or its complement where the
    note reached is not one. This is what makes a leap state a broken chord rather than wander."""
    share = tables.arrival(token)
    return share if is_chord_tone(position, root_offset) else 1.0 - share
