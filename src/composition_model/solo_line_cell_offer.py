"""What one WINDOW offers a line (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

A window's offer is its register read as diatonic positions above the bar's anchor, plus the two
matrices `solo_line_cell_weights` builds over the family's shapes for that window's phase and bar
position: the mass of realisations that TOUCH the anchor and the mass that stays above it. The chain
(`solo_line_cell_chain`) needs nothing else about the window to weigh it.

The positions stop at the bar's ceiling, so a register bound is a property of the offer rather than a
filter applied afterwards, and the pool is the FAMILY's (ruling R8): no model piece is read here.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from composition_model.solo_line_cell_grammar import CellGrammar
from composition_model.solo_line_cell_weights import shape_matrices
from composition_model.solo_line_shape import Shape
from composition_model.solo_line_tiles import to_midi, to_pos
from composition_model.solo_line_windows import LineWindow

@dataclass(frozen=True)
class CellOffer:
    """One window's offer. `seats[i]` is the pitch of diatonic position `i` above the bar's anchor;
    `touch[j][k]` and `above[j][k]` are the weights of a cell running from position `j` to position `k`
    while sounding the anchor and while staying clear of it."""
    window: LineWindow
    seats:  tuple[int, ...]
    pool:   tuple[tuple[Shape, int], ...]
    touch:  np.ndarray
    above:  np.ndarray

    @property
    def height(self) -> int:
        return len(self.seats) - 1

    @property
    def root_offset(self) -> int:
        return self.window.seat.anchor_class

    def sounds(self) -> bool:
        """Whether any cell at all can be written here."""
        return bool(self.pool) and bool(self.touch.any() or self.above.any())


def offer(*, window: LineWindow, grammar: CellGrammar) -> CellOffer:
    """The window's seats and its two weight matrices, summed over the family's pool for its cell."""
    seats = positions(window=window)
    pool = grammar.pool(phase=window.seat.phase, place=window.place)
    height, root_offset = len(seats) - 1, window.seat.anchor_class
    touch, above = _summed(pool=pool, grammar=grammar, height=height, root_offset=root_offset)
    return CellOffer(window=window, seats=seats, pool=pool, touch=touch, above=above)


def positions(*, window: LineWindow) -> tuple[int, ...]:
    """Every diatonic pitch from the bar's anchor up to its ceiling, the anchor first."""
    seat = window.seat
    start = to_pos(seat.anchor, seat.key)
    found: list[int] = []
    while to_midi(start + len(found), seat.key) <= seat.ceiling:
        found.append(to_midi(start + len(found), seat.key))
    assert found, (f"bar {seat.bar}: the anchor MIDI {seat.anchor} already sits above the ceiling "
                   f"{seat.ceiling}; no line can stand on this bar")
    return tuple(found)


def shape_mass(*, offer: CellOffer, shape: Shape, grammar: CellGrammar,
               sounds_anchor: bool) -> np.ndarray:
    """One shape's own matrix inside this offer -- what the draw picks a shape by, once the chain has
    chosen where the cell starts, where it ends, and whether it sounds the bar's anchor."""
    touch, above = shape_matrices(grammar.tables, shape, offer.height, offer.root_offset)
    return touch if sounds_anchor else above


def _summed(*, pool: tuple[tuple[Shape, int], ...], grammar: CellGrammar, height: int,
            root_offset: int) -> tuple[np.ndarray, np.ndarray]:
    """The pool's shapes, each weighed by how often the family wrote it in this cell."""
    touch = np.zeros((height + 1, height + 1))
    above = np.zeros((height + 1, height + 1))
    for shape, count in pool:
        one, other = shape_matrices(grammar.tables, shape, height, root_offset)
        touch, above = touch + count * one, above + count * other
    return touch, above
