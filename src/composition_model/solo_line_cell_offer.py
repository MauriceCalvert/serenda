"""What one WINDOW offers a line (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

A window's offer is its register read as diatonic positions from the bar's bass anchor to its ROOF, plus
the four matrices `solo_line_cell_weights` builds over the family's shapes for that window's phase and bar
position: one mass per MASK, the two anchors a cell may sound on its way through (S13). The chain
(`solo_line_cell_chain`) needs nothing else about the window to weigh it.

The positions stop at the bar's roof -- the top anchor `solo_line_top` drew, not a constant apex -- so both
ends of the register are properties of the offer rather than filters applied afterwards, and the pool is
the FAMILY's (ruling R8): no model piece is read here.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from composition_model.solo_line_cell_grammar import CellGrammar
from composition_model.solo_line_cell_weights import FLOOR, MASKS, shape_matrices
from composition_model.solo_line_shape import Shape
from composition_model.solo_line_tiles import to_midi, to_pos
from composition_model.solo_line_windows import LineWindow

@dataclass(frozen=True)
class CellOffer:
    """One window's offer. `seats[i]` is the pitch of diatonic position `i` above the bar's anchor;
    `masses[mask][j][k]` is the weight of a cell running from position `j` to position `k` and leaving the
    bar having sounded exactly the anchors that `mask` names (`solo_line_cell_weights.MASKS`)."""
    window: LineWindow
    seats:  tuple[int, ...]
    pool:   tuple[tuple[Shape, int], ...]
    masses: tuple[np.ndarray, ...]

    @property
    def height(self) -> int:
        return len(self.seats) - 1

    @property
    def root_offset(self) -> int:
        return self.window.seat.anchor_class

    def sounds(self) -> bool:
        """Whether any cell at all can be written here."""
        return bool(self.pool) and any(bool(mass.any()) for mass in self.masses)


def offer(*, window: LineWindow, grammar: CellGrammar, pin_open: bool = False,
          floor: bool | None = None) -> CellOffer:
    """The window's seats and its four weight matrices, summed over the family's pool for its cell.

    `pin_open` is the bass CLOCK (S14): this cell opens a figure window that strikes the anchor ON its
    first note, so every realisation that starts anywhere else weighs nothing. The pin is applied HERE,
    to the offer, because the backward pass and the forward draw both read it -- pinning in one of them
    only would let the passes disagree. Bach opens a figure window on the bass 0.524 of the time in 1007
    and 0.437 in 1009, and it is that regularity, not the strike count, that makes the bass a voice: at
    S3e the gaps between strikes inside a bar took fourteen different values.

    `floor` makes the clock EXCLUSIVE: True keeps only the realisations that sound the bar's anchor, False
    only those that stay clear of it. The bass belongs to its own clock and the rest of the line stays
    above it -- which is what separates two strands, and what Bach does: his 1007 pedal strikes 0.113 of
    the onsets against the 0.125 a strict period of 8 would give, so he sounds his bass slightly LESS often
    than the grid allows and never off it. Pinning the grid while leaving the pitch free elsewhere left the
    gaps as ragged as before, because the stray strikes fell between the pinned ones."""
    seats = positions(window=window)
    pool = grammar.pool(phase=window.seat.phase, place=window.place)
    height, root_offset = len(seats) - 1, window.seat.anchor_class
    masses = _summed(pool=pool, grammar=grammar, height=height, root_offset=root_offset)
    masses = masses if floor is None else _floored(masses, floor)
    return CellOffer(window=window, seats=seats, pool=pool,
                     masses=_pinned(masses) if pin_open else masses)


def _floored(masses: tuple[np.ndarray, ...], sounds: bool) -> tuple[np.ndarray, ...]:
    """The same masses with every realisation whose floor bit disagrees removed."""
    return tuple(mass if bool(mask & FLOOR) == sounds else np.zeros_like(mass)
                 for mask, mass in enumerate(masses))


def _pinned(masses: tuple[np.ndarray, ...]) -> tuple[np.ndarray, ...]:
    """The same masses with every realisation that does not OPEN on the anchor removed."""
    out = []
    for mass in masses:
        kept = np.zeros_like(mass)
        kept[0] = mass[0]
        out.append(kept)
    return tuple(out)


def positions(*, window: LineWindow) -> tuple[int, ...]:
    """Every diatonic pitch from the bar's anchor up to this window's roof, the anchor first and the roof
    last.

    ONE seat is legal (S19): a window whose roof IS its floor is a window of a single pitch, which is what
    a one-note cell writes -- and the family's close opens its bars with one, 12 of the 14 cells it wrote
    at a close bar line. The mine finds exactly such a window once in BWV 1009's 254 and never in BWV
    1007's 84, and each model's own gap histogram carries that share, so a window collapses to one seat
    only where the model measured it. `solo_line_cell_weights.touching` already reads the single seat as
    both anchors at once, because position 0 is the floor and position `height` the roof."""
    seat = window.seat
    start = to_pos(seat.anchor, seat.key)
    found: list[int] = []
    while to_midi(start + len(found), seat.key) <= seat.ceiling:
        found.append(to_midi(start + len(found), seat.key))
    assert found, (
        f"bar {seat.bar}: the anchor MIDI {seat.anchor} and the roof {seat.ceiling} leave no diatonic "
        f"seat at all; a roof below its own floor is not a window")
    return tuple(found)


def shape_mass(*, offer: CellOffer, shape: Shape, grammar: CellGrammar, mask: int) -> np.ndarray:
    """One shape's own matrix inside this offer -- what the draw picks a shape by, once the chain has
    chosen where the cell starts, where it ends, and which of the bar's two anchors it sounds."""
    return shape_matrices(grammar.tables, shape, offer.height, offer.root_offset)[mask]


def _summed(*, pool: tuple[tuple[Shape, int], ...], grammar: CellGrammar, height: int,
            root_offset: int) -> tuple[np.ndarray, ...]:
    """The pool's shapes, each weighed by how often the family wrote it in this cell, mask by mask."""
    found = [np.zeros((height + 1, height + 1)) for _mask in MASKS]
    for shape, count in pool:
        for mask, one in enumerate(shape_matrices(grammar.tables, shape, height, root_offset)):
            found[mask] = found[mask] + count * one
    return tuple(found)
