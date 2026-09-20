"""The solo line's LINE (S4d, `docs/Tier3_Design/cello_prelude.md` sections 11-12; S4a was sections 8.14-8.15).

After the walk, its applied dominants and the bass anchors, one CELL is drawn per notated beat: an exact
repeat of the cell before it, a re-fit of it onto the new chord, or a NEW SHAPE -- a rhythm and a contour
drawn from the FAMILY's own vocabulary and realised into pitches on this window's chord by the family's
own habits. Under ruling R8 no Bach tile is ever copied, transposed or re-seated: what the output shares
with the corpus is the shape, and 31 of the family's 65 shapes are written by more than one prelude.

The draw is one chain over the piece, by EXACT conditioned sampling as the walk's and the bass's are,
with one level more than S4a had. `solo_line_cell_weights` reduces a cell's thousands of realisations to
a matrix over (first note, last note); `solo_line_cell_chain` runs the backward pass over those, carrying
whether the BAR has yet sounded the anchor it stands on; `solo_line_cell_pick` draws the move, then the
cell, then its notes. Everything here is NATURAL pitch: the grid raises what each chord declares when the
line is spelled.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

from common.domain import BassAnchor, HarmonicGrid, LineNote, ModelPlan, TopAnchor
from common.domain_figure import FIGURE_CONTEXTS, FIGURE_MOVES
from composition_model.solo_line_cell_chain import backward
from composition_model.solo_line_clock import WindowClock, floors, pinned_cells, struck_cells
from composition_model.solo_line_cell_counts import Habit
from composition_model.solo_line_cell_grammar import CellGrammar
from composition_model.solo_line_cell_offer import CellOffer, offer
from composition_model.solo_line_tiles import to_pos
from composition_model.solo_line_cell_pick import (cell_seats, cell_weights, draw_cell, exact_weight,
                                                    mask_of, pool_masses, shape_masses)
from composition_model.solo_line_cell_weights import BOTH, NEITHER
from composition_model.solo_line_draw import pick
from composition_model.solo_line_move import LineTile, exact_repeat
from composition_model.solo_line_seam import SeamWeights
from composition_model.solo_line_shape import Shape
from composition_model.solo_line_tiles import degree
from composition_model.solo_line_windows import LineWindow, apex_seat, windows
from rng import RngSource

REST = "rest"                       # a window the family's vocabulary cannot fill at all
_BAR_LINE, _INSIDE = "bar_line", "inside"
_SAME_ROOT = FIGURE_CONTEXTS[0]
_EXACT, _REFIT, _NEW = FIGURE_MOVES


def draw_line(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
              top: tuple[TopAnchor, ...], bar_length: Fraction, cell: Fraction, seams: SeamWeights,
              grammar: CellGrammar, habit: Habit, drawn: WindowClock, rng: RngSource,
              onto: int) -> tuple[LineTile, ...]:
    """One cell per notated beat of the DRAWN bars, in order, on the one figure habit this piece drew.

    The bars handed in are the piece's own less its last: the final bar is not a figure at all but one
    held chord the model states (S6a, `solo_line_close`), and `onto` is that chord's lowest note, which
    the chain's last cell reaches for."""
    found = windows(plan=plan, grid=grid, bass=bass, top=top, bar_length=bar_length, cell=cell)
    struck = struck_cells(windows=found, drawn=drawn)
    pinned = pinned_cells(windows=found, drawn=drawn)
    offers = tuple(offer(window=window, grammar=grammar, pin_open=pin, floor=floor)
                   for window, pin, floor in zip(found, pinned,
                                                 floors(windows=found, struck=struck, plan=plan)))
    beta = backward(offers=offers, seams=seams, struck=struck, onto=onto)
    out: list[LineTile] = []
    sounded = NEITHER
    for index, one in enumerate(offers):
        # Both anchors run on the FIGURE WINDOW's clock (S19), so the forward draw clears them where the
        # backward pass does; a bar line opens a window, so a bar still starts clear of both.
        sounded = sounded & ~(BOTH if one.window.opens_figure else 0)
        out.append(_tile(offer=one, beta=beta[index], grammar=grammar, habit=habit, seams=seams,
                         sounded=sounded,
                         before=out[-1] if out else None,
                         two_back=out[-2].shape if len(out) > 1 else None, rng=rng))
        sounded = sounded | out[-1].sounded
    return tuple(out)


def line_notes(*, tiles: tuple[LineTile, ...], window: Fraction) -> tuple[LineNote, ...]:
    """The planned line: every cell's notes at their absolute onsets, each lasting to the next onset of
    its own cell and the last of them to the cell's end (the mine's clipped reading, section 2.7)."""
    return tuple(
        LineNote(onset=tile.window.start + onset, duration=end - onset, midi=midi,
                 degree=degree(midi, tile.window.seat.key))
        for tile in tiles
        for onset, end, midi in zip(tile.onsets, tile.onsets[1:] + (window,), tile.pitches))


def _tile(*, offer: CellOffer, beta: np.ndarray, grammar: CellGrammar, habit: Habit,
          seams: SeamWeights, sounded: int, before: LineTile | None, two_back: Shape | None,
          rng: RngSource) -> LineTile:
    """One window: the move drawn from the family's counts, then the cell that move offers."""
    last = before.pitches[-1] if before is not None and before.pitches else None
    pools = _pools(offer=offer, grammar=grammar, before=before)
    weights = {move: cell_weights(offer=offer, masses=masses, last_midi=last, sounded=sounded,
                                  beta=beta, seams=seams) for move, (masses, _pool) in pools.items()}
    barred = _barred(offer=offer, before=before)
    seats = {move: cell_seats(offer=offer, grammar=grammar, pool=pool, weights=weights[move],
                              barred=barred) for move, (_masses, pool) in pools.items()}
    copied = exact_repeat(window=offer.window, before=before)
    kept = 0.0 if copied is None else exact_weight(offer=offer, pitches=copied[0], last_midi=last,
                                                   sounded=sounded, beta=beta, seams=seams)
    counts = habit.moves[(offer.window.context, offer.window.place)]
    options = [(float(counts[move]), move) for move in FIGURE_MOVES if counts[move] > 0
               and (kept > 0 if move == _EXACT else bool(seats.get(move)))]
    if not options:
        # A window the family's vocabulary cannot fill AT ALL is a rest; a window it can fill, which this
        # particular forward draw has left no move into, is a REFUSAL (S19.6). The backward pass sums over
        # every seat the window before could end on and the draw then commits to one of them, so the two
        # can disagree -- and writing silence there puts a hole where the plan named two anchors, which
        # the gates then read as a bar that never sounds its bass. Refusing says so instead.
        assert not offer.sounds(), (
            f"bar {offer.window.seat.bar} window {offer.window.figure}: the family can fill this window, "
            f"but nothing it plays joins the cell before it to one that sounds this window's anchors "
            f"-- no line runs through here")
        return LineTile(window=offer.window, move=REST, offered=(), pitches=(), onsets=())
    return _filled(offer=offer, move=pick(options=options, rng=rng), seats=seats, pools=pools,
                   copied=copied, before=before, grammar=grammar, habit=habit, barred=barred,
                   two_back=two_back, offered=tuple(m for _w, m in options), rng=rng)


def _filled(*, offer: CellOffer, move: str, seats: dict, pools: dict, copied, before: LineTile | None,
            grammar: CellGrammar, habit: Habit, barred: tuple[int, ...] | None, two_back: Shape | None,
            offered: tuple[str, ...], rng: RngSource) -> LineTile:
    """The window filled by the move drawn: the cell before it note for note, or a cell drawn afresh."""
    if move == _EXACT:
        assert copied is not None and before is not None, "an exact repeat where the window offers none"
        return LineTile(window=offer.window, move=move, offered=offered, pitches=copied[0],
                        onsets=copied[1], shape=before.shape,
                        sounded=mask_of(offer=offer, pitches=copied[0]))
    _masses, pool = pools[move]
    shape, pitches, sounded = draw_cell(offer=offer, grammar=grammar, habit=habit,
                                        seats=seats[move], pool=pool,
                                        two_back=two_back if move == _NEW else None,
                                        barred=barred, rng=rng)
    return LineTile(window=offer.window, move=move, offered=offered, pitches=pitches,
                    onsets=tuple(o * grammar.currency for o in shape.onsets), shape=shape,
                    sounded=sounded)


def _barred(*, offer: CellOffer, before: LineTile | None) -> tuple[int, ...] | None:
    """The cell before this one, as positions above the bar's anchor, where the law forbids repeating it.

    An exact repeat never crosses a bar line or a root change -- 0 of 32 and 0 of 25 in the family
    (section 11.3) -- and the figure mine classes a pair by its OUTPUT, so a re-fit or a new shape that
    realises the cell before it note for note breaks that law whatever it was drawn as. Measured before
    this was built: 44 of 25,800 pairs. Inside a bar under one root the repeat is legal and offered as
    its own move, so nothing is barred there."""
    if before is None or not before.pitches:
        return None
    if offer.window.place == _INSIDE and offer.window.context == _SAME_ROOT:
        return None
    if any(pitch not in offer.seats for pitch in before.pitches):
        return None
    return tuple(offer.seats.index(pitch) for pitch in before.pitches)


def _pools(*, offer: CellOffer, grammar: CellGrammar, before: LineTile | None) -> dict:
    """Per drawn move, the masses it draws from and the shapes those masses cover. A RE-FIT restates the
    cell before it, so its pool is that one shape -- the mine's own class, one shape id realised twice --
    while a NEW SHAPE takes the family's whole pool for this window."""
    found = {_NEW: (pool_masses(offer=offer), offer.pool)} if offer.pool else {}
    kept = None if before is None else before.shape
    if kept is not None and offer.window.seat.key == before.window.seat.key:
        found[_REFIT] = (shape_masses(offer=offer, grammar=grammar, shape=kept), ((kept, 1),))
    return found
