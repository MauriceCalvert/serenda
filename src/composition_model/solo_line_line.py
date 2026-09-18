"""The solo line's LINE (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14, S8.15): one tile per figure window.

The line is PLANNED with the grid, not laid at render time, so S4c can make the grid carry the seventh the
line sounds; `solo_line` hands it to `FormalPlan.line` and the render only emits it. Each window takes one of
three moves against the window before it (`solo_line_move`) -- an exact repeat of its tile, a re-fit of it onto
the new chord, or a new shape from the model's own templates (`solo_line_new_shape`).

The draw is one chain over the piece, by EXACT conditioned sampling as the walk's and the bass's are: a
backward pass (`solo_line_reach`) weighs every way of FINISHING the line from each tile, and the forward draw
takes each tile in proportion to the family's seam onto it times that. The MOVE is the model's own count of it
in the window's harmonic context and bar position, among the moves the window offers -- each move's fillings
normalised, so a move with many seatings is not thereby made likelier -- and an exact repeat is offered only
inside a bar under one root, a re-fit only across a root change in one key, so a cell's other counts are never
spent. Everything here is NATURAL pitch: the grid raises what each chord declares when the line is spelled.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, LineNote, ModelPlan, PlanFigure
from common.domain_figure import FIGURE_MOVES
from composition_model.solo_line_draw import pick
from composition_model.solo_line_move import Filling, LineTile, fillings
from composition_model.solo_line_new_shape import offers, pool
from composition_model.solo_line_reach import onward, tails
from composition_model.solo_line_seam import SeamWeights, weight
from composition_model.solo_line_tiles import degree, seat
from composition_model.solo_line_windows import LineWindow, apex_seat, windows
from rng import RngSource

REST = "rest"                       # a window whose phase and bar position the model never sounds
_INSIDE = "inside"


def draw_line(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...], bar_length: Fraction,
              seams: SeamWeights, compass: tuple[int, int], rng: RngSource) -> tuple[LineTile, ...]:
    """One tile per figure window of the piece, in order."""
    found = windows(plan=plan, grid=grid, bass=bass, bar_length=bar_length,
                    apex_midi=apex_seat(apex=plan.apex, compass=compass))
    shapes = [new_shapes(window=window, figure=plan.figure) for window in found]
    live = [index for index, offered in enumerate(shapes) if offered]
    firsts = [tuple(f[0][0] for f in shapes[index]) for index in live]
    tail = tails(firsts=firsts, ends=[tuple(f[0][-1] for f in shapes[index]) for index in live], seams=seams)
    out: list[LineTile] = []
    for index, window in enumerate(found):
        ahead = (live.index(index) + 1) if index in live else len(live)
        out.append(_tile(window=window, figure=plan.figure, shapes=shapes[index], seams=seams, rng=rng,
                         before=out[-1] if out and out[-1].pitches else None,
                         firsts=firsts[ahead] if ahead < len(live) else (),
                         tail=tail[ahead] if ahead < len(live) else []))
    return tuple(out)


def new_shapes(*, window: LineWindow, figure: PlanFigure) -> tuple[Filling, ...]:
    """The model's own templates for this window, seated. None at all where the model's whole pool for that
    phase and bar position is silent -- and that window is a rest (S8.15)."""
    found = offers(figure=figure, seat=window.seat, place=window.place)
    assert found or not pool(figure=figure, phase=window.seat.phase, opens_bar=window.place != _INSIDE), (
        f"bar {window.seat.bar} at {window.start}: no template of phase {window.seat.phase!r} fits between the "
        f"anchor MIDI {window.seat.anchor} and the ceiling {window.seat.ceiling}; the model's figures are too "
        f"wide for the register this bar leaves them")
    return tuple((seat(template.offsets, base, window.seat.key),
                  tuple(onset * figure.currency for onset in template.onsets)) for template, base in found)


def line_notes(*, tiles: tuple[LineTile, ...], window: Fraction) -> tuple[LineNote, ...]:
    """The planned line: every tile's notes at their absolute onsets, each lasting to the next onset of its
    own window and the last of them to the window's end (the mine's clipped reading, S2.7)."""
    return tuple(
        LineNote(onset=tile.window.start + onset, duration=end - onset, midi=midi,
                 degree=degree(midi, tile.window.seat.key))
        for tile in tiles
        for onset, end, midi in zip(tile.onsets, tile.onsets[1:] + (window,), tile.pitches))


def _tile(*, window: LineWindow, figure: PlanFigure, shapes: tuple[Filling, ...], before: LineTile | None,
          seams: SeamWeights, firsts: tuple[int, ...], tail: list[float], rng: RngSource) -> LineTile:
    if not shapes:
        return LineTile(window=window, move=REST, offered=(), pitches=(), onsets=())
    found = fillings(window=window, before=before, shapes=shapes)
    offered = tuple(move for move in FIGURE_MOVES if found[move])
    counts = figure.counts(context=window.context, place=window.place)
    options = [option for move in offered if counts[move] > 0
               for option in _weighed(found=found[move], move=move, count=counts[move], seams=seams,
                                      before=before, firsts=firsts, tail=tail)]
    assert options, (
        f"bar {window.seat.bar} at {window.start}: nothing fills this window -- of {offered} the model made "
        f"{[counts[move] for move in offered]} in the {window.context} context at a {window.place}, and no "
        f"filling is both seamed onto and left by a seam the family makes (from MIDI "
        f"{None if before is None else before.pitches[-1]})")
    move, filling = pick(options=options, rng=rng)
    return LineTile(window=window, move=move, offered=offered, pitches=filling[0], onsets=filling[1])


def _weighed(*, found: tuple[Filling, ...], move: str, count: int, seams: SeamWeights, before: LineTile | None,
             firsts: tuple[int, ...], tail: list[float]) -> list[tuple[float, tuple[str, Filling]]]:
    """This move's fillings, each weighed by both its seams and normalised within the move, so the move takes
    the model's own share of the draw and the seam only chooses between its seatings."""
    last = None if before is None else before.pitches[-1]
    weighed = [(weight(seams=seams, seam=None if last is None else pitches[0] - last)
                * (1.0 if not firsts else onward(seams=seams, last=pitches[-1], firsts=firsts, tail=tail)),
                (pitches, onsets)) for pitches, onsets in found]
    total = sum(found for found, _filling in weighed)
    return [(count * found / total, (move, filling)) for found, filling in weighed if found > 0] if total else []
