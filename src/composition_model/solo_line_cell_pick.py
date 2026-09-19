"""Drawing ONE window of the line (S4d, `docs/Tier3_Design/cello_prelude.md` section 12).

The move first, then the cell. The MOVE is drawn from the family's own counts for this window's
harmonic context and bar position, among the moves the window can actually take -- exactly S4a's
treatment, so a move keeps the family's share and the seam only chooses between its cells.

The three moves are the MINE's own classes, rebuilt at this grain, and that is what S4a got wrong. The
figure mine calls a pair an EXACT REPEAT when the two cells share an exact id (the same intervals, so
the same pitches here) and a RE-FIT when they share a SHAPE id but not an exact one -- one rhythm and
one contour, realised twice. S4a read the re-fit instead as a transformation in pitch space, moving the
stale notes of the cell before by a scale step, which is a strict subset of what the mine counted: it
offered almost nothing, and the line lost the device by which Bach spins one figure through a changing
chord. Here a re-fit is what the mine says it is -- the cell before it, restated on this window's own
chord -- so it is drawn exactly as a new shape is, with the pool held to that one shape.

The RETURN to the cell two back is the same device at a lag of two, and is drawn as a refinement of the
new shape: at this grain a bar's period-2 alternation is a cell restating the shape TWO back, so it is
drawn where the family draws it (0.29 under one root inside the bar, 0.44 over a held bass across a bar
line) and only when that shape can be realised between the seats the chain has chosen.
"""
from __future__ import annotations

import numpy as np

from composition_model.solo_line_cell_weights import BOTH, MASKS, NEITHER, ROOF, touching
from composition_model.solo_line_cell_counts import Habit
from composition_model.solo_line_cell_grammar import CellGrammar
from composition_model.solo_line_cell_offer import CellOffer, shape_mass
from composition_model.solo_line_cell_realise import realise, surviving
from composition_model.solo_line_draw import pick
from composition_model.solo_line_seam import SeamWeights, weight
from composition_model.solo_line_shape import Shape
from rng import RngSource

_BAR_LINE = "bar_line"


def cell_weights(*, offer: CellOffer, masses: tuple[np.ndarray, ...], last_midi: int | None,
                 sounded: int, beta: np.ndarray, seams: SeamWeights) -> np.ndarray:
    """`W[mask][first][last]`: what every cell of `masses` is worth here, with both its ends weighed --
    the family's seam onto its first note, and the weight of finishing the piece from its last.

    `sounded` is the mask the BAR carries into this window; a cell of mask `m` leaves it at `sounded | m`,
    and a window that opens a bar starts it afresh (S13: a bar must sound its bass and reach its roof)."""
    opens = offer.window.place == _BAR_LINE
    onto = np.array([1.0 if last_midi is None else weight(seams=seams, seam=seat - last_midi)
                     for seat in offer.seats])
    carried = NEITHER if opens else sounded
    return np.stack([onto[:, None] * masses[mask] * beta[:, carried | mask] for mask in MASKS])


def pool_masses(*, offer: CellOffer) -> tuple[np.ndarray, ...]:
    """The whole family pool for this window: what a NEW SHAPE draws from."""
    return offer.masses


def shape_masses(*, offer: CellOffer, grammar: CellGrammar,
                 shape: Shape) -> tuple[np.ndarray, ...]:
    """One shape alone: what a RE-FIT draws from, the cell before it restated on this window's chord."""
    return tuple(shape_mass(offer=offer, shape=shape, grammar=grammar, mask=mask) for mask in MASKS)


def exact_weight(*, offer: CellOffer, pitches: tuple[int, ...], last_midi: int | None,
                 sounded: int, beta: np.ndarray, seams: SeamWeights) -> float:
    """What an EXACT repeat of the cell before is worth, in the same terms."""
    seats = offer.seats
    if any(p not in seats for p in pitches):
        return 0.0
    carried = NEITHER if offer.window.place == _BAR_LINE else sounded
    onto = 1.0 if last_midi is None else weight(seams=seams, seam=pitches[0] - last_midi)
    return onto * beta[seats.index(pitches[-1])][carried | mask_of(offer=offer, pitches=pitches)]


def mask_of(*, offer: CellOffer, pitches: tuple[int, ...]) -> int:
    """Which of the bar's two anchors a cell of these pitches sounds."""
    found = NEITHER
    for pitch in pitches:
        found = touching(offer.seats.index(pitch), found, offer.height)
    return found


def draw_cell(*, offer: CellOffer, grammar: CellGrammar, habit: Habit,
              seats: list[tuple[float, tuple[int, int, int]]],
              pool: tuple[tuple[Shape, int], ...], two_back: Shape | None, barred: tuple[int, ...] | None,
              rng: RngSource) -> tuple[Shape, tuple[int, ...], int]:
    """A cell drawn from `pool`: where it runs, which shape, its notes, and which anchors it sounds.

    `seats` is `cell_seats`' own list, which the MOVE was gated on, so the move that was drawn is one
    this window can really write. `barred` is the cell before it, as positions, where the law forbids a
    repeat -- across a bar line or a root change. Its weight comes off the seat it sits in before the
    seat is drawn, and the realiser then draws around it, so the one realisation the law forbids is
    removed rather than retried."""
    assert seats, f"bar {offer.window.seat.bar}: no cell of this pool fits the window"
    mask, first, last = pick(options=seats, rng=rng)
    avoid = _avoid(offer=offer, barred=barred, mask=mask, first=first, last=last)
    shape = _shape(offer=offer, grammar=grammar, habit=habit, pool=pool, mask=mask,
                   first=first, last=last, two_back=two_back, barred=avoid, rng=rng)
    drawn = realise(tables=grammar.tables, shape=shape, height=offer.height,
                    root_offset=offer.root_offset, first=first, last=last, mask=mask,
                    rng=rng, avoid=avoid)
    return shape, tuple(offer.seats[p] for p in drawn), mask


def _avoid(*, offer: CellOffer, barred: tuple[int, ...] | None, mask: int, first: int,
           last: int) -> tuple[int, ...] | None:
    """The barred realisation, but only where it is one of THIS draw's own: it must run between the seats
    drawn and sound the same anchors.

    A realisation lies in exactly one of the four masses, so subtracting its weight from any other mass
    takes off weight that was never there -- and over-subtracting is what makes the forward draw find
    nothing where the backward pass promised something. With one bit the two always agreed, because the
    seat the mass sat in was itself read off the barred path."""
    if barred is None or (barred[0], barred[-1]) != (first, last):
        return None
    return barred if _mask_of_path(barred=barred, height=offer.height) == mask else None


def cell_seats(*, offer: CellOffer, grammar: CellGrammar, pool: tuple[tuple[Shape, int], ...],
               weights: np.ndarray, barred: tuple[int, ...] | None) -> list:
    """Every (mass, first, last) the window offers, with the barred realisation taken off its own seat.

    The seat's weight is its mass times one positive factor -- the seam onto the cell, and the weight of
    finishing the piece from it -- so removing a realisation from the MASS scales the seat's weight by
    the share that survives. A seat whose whole mass is the barred realisation is dropped: there is
    nothing else to draw there.

    This is what a MOVE is gated on, not the raw mass of its weights: a move whose every cell here is
    the one the law forbids has nothing to write, and gating on the mass instead offered it and then
    refused it inside the draw ("no cell of this pool fits the window")."""
    found = [(float(weights[m][j][k]), (m, j, k))
             for m in MASKS for j in range(len(offer.seats)) for k in range(len(offer.seats))
             if weights[m][j][k] > 0]
    if not barred:
        return found
    seat = (_mask_of_path(barred=barred, height=offer.height), barred[0], barred[-1])
    kept = _surviving(offer=offer, grammar=grammar, pool=pool, barred=barred, mask=seat[0])
    return [(w * kept, at) if at == seat else (w, at) for w, at in found if at != seat or kept > 0]


def _mask_of_path(*, barred: tuple[int, ...], height: int) -> int:
    """Which of the bar's two anchors a realisation at these positions sounds."""
    found = NEITHER
    for position in barred:
        found = touching(position, found, height)
    return found


def _surviving(*, offer: CellOffer, grammar: CellGrammar, pool: tuple[tuple[Shape, int], ...],
               barred: tuple[int, ...], mask: int) -> float:
    """The share of that seat's mass left once the barred realisation is removed, 0 when it is all of it.

    The numerator is summed from each shape's OWN surviving weight rather than from the seat's mass less
    the barred path: the pool's shapes and the realiser then agree exactly, so a seat whose every shape
    has nothing left is dropped here instead of being drawn and refused two calls later."""
    mass = sum(count * shape_mass(offer=offer, shape=shape, grammar=grammar,
                                  mask=mask)[barred[0]][barred[-1]] for shape, count in pool)
    kept = sum(count * _weight(offer=offer, grammar=grammar, shape=shape, mask=mask,
                               first=barred[0], last=barred[-1], barred=barred)
               for shape, count in pool)
    return kept / mass if mass > 0 else 0.0


def _shape(*, offer: CellOffer, grammar: CellGrammar, habit: Habit,
           pool: tuple[tuple[Shape, int], ...], mask: int, first: int, last: int,
           two_back: Shape | None, barred: tuple[int, ...] | None, rng: RngSource) -> Shape:
    """Which shape fills this cell: the family's counts, with the cell two back drawn at its own rate.

    `barred` is the realisation the law forbids here, and it is taken off EACH shape's own weight: a
    shape whose only cell between these two seats is the barred one weighs nothing and is not drawn,
    which is what leaves the realiser something to write."""
    context, place = offer.window.context, offer.window.place
    if two_back is not None and rng.random() < habit.returns[(context, place)] and (
            _weight(offer=offer, grammar=grammar, shape=two_back, mask=mask, first=first,
                    last=last, barred=barred) > 0):
        return two_back
    live = [(count * _weight(offer=offer, grammar=grammar, shape=shape, mask=mask, first=first,
                             last=last, barred=barred), shape) for shape, count in pool]
    found = [(w, shape) for w, shape in live if w > 0]
    assert found, f"bar {offer.window.seat.bar}: the chain chose seats {first}-{last} that no shape reaches"
    return pick(options=found, rng=rng)


def _weight(*, offer: CellOffer, grammar: CellGrammar, shape: Shape, mask: int, first: int,
            last: int, barred: tuple[int, ...] | None) -> float:
    """One shape's mass between two seats, less the barred realisation where that is one of its own.

    Read from the realiser (`surviving`) so the weight a shape is drawn by and the weight the realiser
    gates on are the same number, never two roundings of it."""
    if barred is None:
        return float(shape_mass(offer=offer, shape=shape, grammar=grammar, mask=mask)[first][last])
    return surviving(tables=grammar.tables, shape=shape, height=offer.height,
                     root_offset=offer.root_offset, first=first, last=last, mask=mask, avoid=barred)
