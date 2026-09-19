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
from composition_model.solo_line_cell_counts import Habit
from composition_model.solo_line_cell_grammar import CellGrammar
from composition_model.solo_line_cell_offer import CellOffer, offer
from composition_model.solo_line_tiles import to_pos
from composition_model.solo_line_cell_pick import (cell_weights, draw_cell, exact_weight, mask_of,
                                                    pool_masses, shape_masses)
from composition_model.solo_line_cell_weights import FLOOR, NEITHER, ROOF
from composition_model.solo_line_draw import pick
from composition_model.solo_line_move import LineTile, exact_repeat
from composition_model.solo_line_seam import SeamWeights
from composition_model.solo_line_shape import Shape
from composition_model.solo_line_tiles import degree
from composition_model.solo_line_windows import LineWindow, apex_seat, windows
from rng import RngSource

REST = "rest"                       # a window the family's vocabulary cannot fill at all
_PEDAL = "pedal"                    # the anchor kind whose clock is exact, never drawn (S14)
_BAR_LINE, _INSIDE = "bar_line", "inside"
_SAME_ROOT = FIGURE_CONTEXTS[0]
_EXACT, _REFIT, _NEW = FIGURE_MOVES


def draw_line(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...],
              top: tuple[TopAnchor, ...], bar_length: Fraction, cell: Fraction, seams: SeamWeights,
              grammar: CellGrammar, habit: Habit, rng: RngSource) -> tuple[LineTile, ...]:
    """One cell per notated beat of the piece, in order, on the one figure habit this piece drew."""
    found = windows(plan=plan, grid=grid, bass=bass, top=top, bar_length=bar_length, cell=cell)
    struck, pinned = clock(windows=found, plan=plan, bass=bass, rng=rng)
    offers = tuple(offer(window=window, grammar=grammar, pin_open=pin, floor=floor)
                   for window, pin, floor in zip(found, pinned,
                                                 _floors(windows=found, struck=struck, plan=plan)))
    beta = backward(offers=offers, seams=seams, struck=struck)
    out: list[LineTile] = []
    sounded = NEITHER
    for index, one in enumerate(offers):
        sounded = sounded & ~((ROOF if one.window.place == _BAR_LINE else 0)
                              | (FLOOR if one.window.opens_figure else 0))
        out.append(_tile(offer=one, beta=beta[index], grammar=grammar, habit=habit, seams=seams,
                         sounded=sounded,
                         before=out[-1] if out else None,
                         two_back=out[-2].shape if len(out) > 1 else None, rng=rng))
        sounded = sounded | out[-1].sounded
    return tuple(out)


def clock(*, windows: tuple[LineWindow, ...], plan: ModelPlan, bass: tuple[BassAnchor, ...],
          rng: RngSource) -> tuple[tuple[bool, ...], tuple[bool, ...]]:
    """The bass CLOCK (S14), drawn per FIGURE WINDOW and returned per cell: which windows must sound the
    anchor, and which of those strike it on their very first note.

    HOW MANY of a bar's figure windows carry the anchor is drawn from the model's `restated` rate, which
    is a KNOWN-WRONG derivation kept because it is what the operator's approved audio was drawn with: its
    denominator is the figure windows inside LONGER chord windows, not "every window after the first", so
    it yields 1.79 strikes a bar on 1007 where Bach makes 2.17 and 2.23 on 1009 where he makes 1.86. The
    measured replacement is `census.yaml`'s `bass_anchors.strikes_per_bar`, split free/pedal and promoted
    beside it -- swapping it in refuses every seed in the close, and S14's outcome records why.

    A bar's FIRST figure window always carries it: that is where the chord window's bass strikes. A
    carrying window OPENS on the anchor at `opens_window` (0.524 / 0.437), and that second draw is what
    makes the period audible -- a strike somewhere in an eight-sixteenth window can fall on any of them.
    Over a PEDAL the clock is exact rather than drawn: those runs are measurably periodic (1007's are 8,
    8, 2, 8, 8, 16, 8, 2 onsets), and it is where a listener can hold a second voice at all."""
    held = {a.bar for a in bass if a.kind == _PEDAL}
    carries: dict[tuple[int, int], bool] = {}
    opens: dict[tuple[int, int], bool] = {}
    for one in windows:
        key = (one.seat.bar, one.figure)
        if key in carries:
            continue
        if one.seat.bar in plan.apex.bars:
            # The apex bar is the architecture's, not the clock's: it is already exempt from the gap
            # band (S13.4), so its band can span three octaves and a floor pinned to the first cell
            # would force the whole climb inside one bar, which no seam the family makes can join.
            carries[key], opens[key] = one.figure == 0, False
            continue
        if one.seat.bar in held:
            carries[key], opens[key] = True, True
            continue
        carries[key] = one.figure == 0 or rng.random() < plan.clock.restated
        opens[key] = carries[key] and rng.random() < plan.clock.opens_window
    return (tuple(carries[(one.seat.bar, one.figure)] for one in windows),
            tuple(opens[(one.seat.bar, one.figure)] and one.opens_figure for one in windows))


def _floors(*, windows: tuple[LineWindow, ...], struck: tuple[bool, ...],
            plan: ModelPlan) -> tuple[bool | None, ...]:
    """Per cell, whether it may sound the bar's bass anchor at all -- the clock, made EXCLUSIVE (S14).

    Exactly the cell that OPENS a carrying figure window sounds it; every other cell of the bar stays
    above it. Letting any cell touch the anchor is what kept the gaps ragged after the grid was pinned:
    the strikes landed on the grid AND between it, so there was still no period to hear.

    A bar the clock does not drive -- the apex bars, whose band is the architecture's and can span three
    octaves -- is left UNCONSTRAINED rather than forbidden, so the bar can still sound its anchor
    somewhere; forbidding it outright leaves the piece's last cell unable to hold both bits at once."""
    free = set(plan.apex.bars)
    return tuple(None if one.seat.bar in free else (one.opens_figure and carries)
                 for one, carries in zip(windows, struck))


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
    copied = exact_repeat(window=offer.window, before=before)
    kept = 0.0 if copied is None else exact_weight(offer=offer, pitches=copied[0], last_midi=last,
                                                   sounded=sounded, beta=beta, seams=seams)
    counts = habit.moves[(offer.window.context, offer.window.place)]
    options = [(float(counts[move]), move) for move in FIGURE_MOVES if counts[move] > 0
               and (kept > 0 if move == _EXACT else move in weights and weights[move].sum() > 0)]
    if not options:
        return LineTile(window=offer.window, move=REST, offered=(), pitches=(), onsets=())
    return _filled(offer=offer, move=pick(options=options, rng=rng), weights=weights, pools=pools,
                   copied=copied, before=before, grammar=grammar, habit=habit,
                   two_back=two_back, offered=tuple(m for _w, m in options), rng=rng)


def _filled(*, offer: CellOffer, move: str, weights: dict, pools: dict, copied, before: LineTile | None,
            grammar: CellGrammar, habit: Habit, two_back: Shape | None, offered: tuple[str, ...],
            rng: RngSource) -> LineTile:
    """The window filled by the move drawn: the cell before it note for note, or a cell drawn afresh."""
    if move == _EXACT:
        assert copied is not None and before is not None, "an exact repeat where the window offers none"
        return LineTile(window=offer.window, move=move, offered=offered, pitches=copied[0],
                        onsets=copied[1], shape=before.shape,
                        sounded=mask_of(offer=offer, pitches=copied[0]))
    _masses, pool = pools[move]
    shape, pitches, sounded = draw_cell(offer=offer, grammar=grammar, habit=habit,
                                        weights=weights[move], pool=pool,
                                        two_back=two_back if move == _NEW else None,
                                        barred=_barred(offer=offer, before=before), rng=rng)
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
