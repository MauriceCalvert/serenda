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

from composition_model.solo_line_cell_chain import TOUCHED, UNTOUCHED
from composition_model.solo_line_cell_counts import Habit
from composition_model.solo_line_cell_grammar import CellGrammar
from composition_model.solo_line_cell_offer import CellOffer, shape_mass
from composition_model.solo_line_cell_realise import path_weight, realise
from composition_model.solo_line_draw import pick
from composition_model.solo_line_seam import SeamWeights, weight
from composition_model.solo_line_shape import Shape
from rng import RngSource

_BAR_LINE = "bar_line"
_SOUNDS = (True, False)          # the two masses: cells that sound the bar's anchor, and those that do not


def cell_weights(*, offer: CellOffer, masses: tuple[np.ndarray, np.ndarray], last_midi: int | None,
                 touched: bool, beta: np.ndarray, seams: SeamWeights) -> np.ndarray:
    """`W[mass][first][last]`: what every cell of `masses` is worth here, with both its ends weighed --
    the family's seam onto its first note, and the weight of finishing the piece from its last."""
    opens = offer.window.place == _BAR_LINE
    onto = np.array([1.0 if last_midi is None else weight(seams=seams, seam=seat - last_midi)
                     for seat in offer.seats])
    after = UNTOUCHED if opens or not touched else TOUCHED
    return np.stack([onto[:, None] * masses[0] * beta[:, TOUCHED],
                     onto[:, None] * masses[1] * beta[:, after]])


def pool_masses(*, offer: CellOffer) -> tuple[np.ndarray, np.ndarray]:
    """The whole family pool for this window: what a NEW SHAPE draws from."""
    return offer.touch, offer.above


def shape_masses(*, offer: CellOffer, grammar: CellGrammar,
                 shape: Shape) -> tuple[np.ndarray, np.ndarray]:
    """One shape alone: what a RE-FIT draws from, the cell before it restated on this window's chord."""
    return (shape_mass(offer=offer, shape=shape, grammar=grammar, sounds_anchor=True),
            shape_mass(offer=offer, shape=shape, grammar=grammar, sounds_anchor=False))


def exact_weight(*, offer: CellOffer, pitches: tuple[int, ...], last_midi: int | None,
                 touched: bool, beta: np.ndarray, seams: SeamWeights) -> float:
    """What an EXACT repeat of the cell before is worth, in the same terms."""
    seats = offer.seats
    if any(p not in seats for p in pitches):
        return 0.0
    opens = offer.window.place == _BAR_LINE
    after = TOUCHED if min(pitches) == seats[0] else (UNTOUCHED if opens or not touched else TOUCHED)
    onto = 1.0 if last_midi is None else weight(seams=seams, seam=pitches[0] - last_midi)
    return onto * beta[seats.index(pitches[-1])][after]


def draw_cell(*, offer: CellOffer, grammar: CellGrammar, habit: Habit, weights: np.ndarray,
              pool: tuple[tuple[Shape, int], ...], two_back: Shape | None, barred: tuple[int, ...] | None,
              rng: RngSource) -> tuple[Shape, tuple[int, ...], bool]:
    """A cell drawn from `pool`: where it runs, which shape, its notes, and whether it sounds the anchor.

    `barred` is the cell before it, as positions, where the law forbids a repeat -- across a bar line or
    a root change. Its weight comes off the seat it sits in before the seat is drawn, and the realiser
    then draws around it, so the one realisation the law forbids is removed rather than retried."""
    found = _seats(offer=offer, grammar=grammar, pool=pool, weights=weights, barred=barred)
    assert found, f"bar {offer.window.seat.bar}: no cell of this pool fits the window"
    mass, first, last = pick(options=found, rng=rng)
    sounds = _SOUNDS[mass]
    shape = _shape(offer=offer, grammar=grammar, habit=habit, pool=pool, sounds=sounds,
                   first=first, last=last, two_back=two_back,
                   barred=barred if barred and (barred[0], barred[-1]) == (first, last) else None,
                   rng=rng)
    drawn = realise(tables=grammar.tables, shape=shape, height=offer.height,
                    root_offset=offer.root_offset, first=first, last=last, sounds_anchor=sounds,
                    rng=rng, avoid=barred if barred and barred[-1] == last else None)
    return shape, tuple(offer.seats[p] for p in drawn), sounds


def _seats(*, offer: CellOffer, grammar: CellGrammar, pool: tuple[tuple[Shape, int], ...],
           weights: np.ndarray, barred: tuple[int, ...] | None) -> list:
    """Every (mass, first, last) the window offers, with the barred realisation taken off its own seat.

    The seat's weight is its mass times one positive factor -- the seam onto the cell, and the weight of
    finishing the piece from it -- so removing a realisation from the MASS scales the seat's weight by
    the share that survives. A seat whose whole mass is the barred realisation is dropped: there is
    nothing else to draw there."""
    found = [(float(weights[m][j][k]), (m, j, k))
             for m in range(len(_SOUNDS)) for j in range(len(offer.seats)) for k in range(len(offer.seats))
             if weights[m][j][k] > 0]
    if not barred:
        return found
    seat = (_SOUNDS.index(min(barred) == 0), barred[0], barred[-1])
    kept = _surviving(offer=offer, grammar=grammar, pool=pool, barred=barred, sounds=_SOUNDS[seat[0]])
    return [(w * kept, at) if at == seat else (w, at) for w, at in found if at != seat or kept > 0]


def _surviving(*, offer: CellOffer, grammar: CellGrammar, pool: tuple[tuple[Shape, int], ...],
               barred: tuple[int, ...], sounds: bool) -> float:
    """The share of that seat's mass left once the barred realisation is removed, 0 when it is all of it."""
    mass = sum(count * shape_mass(offer=offer, shape=shape, grammar=grammar,
                                  sounds_anchor=sounds)[barred[0]][barred[-1]] for shape, count in pool)
    off = sum(count * path_weight(tables=grammar.tables, shape=shape, height=offer.height,
                                  root_offset=offer.root_offset, path=barred) for shape, count in pool)
    return max(0.0, (mass - off) / mass) if mass > 0 else 0.0


def _shape(*, offer: CellOffer, grammar: CellGrammar, habit: Habit,
           pool: tuple[tuple[Shape, int], ...], sounds: bool, first: int, last: int,
           two_back: Shape | None, barred: tuple[int, ...] | None, rng: RngSource) -> Shape:
    """Which shape fills this cell: the family's counts, with the cell two back drawn at its own rate.

    `barred` is the realisation the law forbids here, and it is taken off EACH shape's own weight: a
    shape whose only cell between these two seats is the barred one weighs nothing and is not drawn,
    which is what leaves the realiser something to write."""
    context, place = offer.window.context, offer.window.place
    if two_back is not None and rng.random() < habit.returns[(context, place)] and (
            _weight(offer=offer, grammar=grammar, shape=two_back, sounds=sounds, first=first,
                    last=last, barred=barred) > 0):
        return two_back
    live = [(count * _weight(offer=offer, grammar=grammar, shape=shape, sounds=sounds, first=first,
                             last=last, barred=barred), shape) for shape, count in pool]
    found = [(w, shape) for w, shape in live if w > 0]
    assert found, f"bar {offer.window.seat.bar}: the chain chose seats {first}-{last} that no shape reaches"
    return pick(options=found, rng=rng)


def _weight(*, offer: CellOffer, grammar: CellGrammar, shape: Shape, sounds: bool, first: int,
            last: int, barred: tuple[int, ...] | None) -> float:
    """One shape's mass between two seats, less the barred realisation where that is one of its own."""
    mass = float(shape_mass(offer=offer, shape=shape, grammar=grammar,
                            sounds_anchor=sounds)[first][last])
    if barred is None:
        return mass
    return max(0.0, mass - path_weight(tables=grammar.tables, shape=shape, height=offer.height,
                                       root_offset=offer.root_offset, path=barred))
