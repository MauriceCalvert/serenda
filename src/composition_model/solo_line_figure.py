"""The solo line's FIGURE VOCABULARY: the model file's own tiles, read into `PlanFigure` (cello_prelude.md S8.14).

A model file's `figure` block (contract in its directory's `_readme.md`) carries the tile's length in whole
notes, the currency its onsets count in, how its tiles moved (by harmonic context and bar position) and every
tile as a template -- onsets from the tile's start, each note a diatonic step above the tile's chord root. It
is external data: every value is checked here, and a malformed one throws naming the model and the field.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PlanFigure, PlanTemplate
from common.domain_figure import FIGURE_CONTEXTS, FIGURE_MOVES, FIGURE_PLACES
from composition_model import solo_line_plan_parts as part


def model_figure(*, model: dict, where: str) -> PlanFigure:
    """The model's figure: its tile length, currency, move counts and templates."""
    block = part.need(model, "figure", dict, where)
    moves = part.need(block, "moves", dict, where)
    table = tuple((context, place, move, _count(moves, context, place, move, where))
                  for context in FIGURE_CONTEXTS for place in FIGURE_PLACES for move in FIGURE_MOVES)
    return PlanFigure(window=_fraction(part.need(block, "tile_whole_notes", str, where), where),
                      currency=_fraction(part.need(block, "note_value", str, where), where),
                      moves=table, templates=tuple(_template(row, where) for row in part.rows(model["figure"], "templates", where)))


def _count(moves: dict, context: str, place: str, move: str, where: str) -> int:
    return part.need(part.need(part.need(moves, context, dict, where), place, dict, where), move, int, where)


def _template(row: dict, where: str) -> PlanTemplate:
    onsets = part.need(row, "onsets", list, where)
    offsets = part.need(row, "offsets", list, where)
    assert all(type(o) is int for o in offsets), f"{where}: template offsets {offsets} must be whole steps"
    return PlanTemplate(phase=part.need(row, "phase", str, where), opens_bar=part.need(row, "opens_bar", bool, where),
                        onsets=tuple(_fraction(o, where) for o in onsets), offsets=tuple(offsets))


def _fraction(text: object, where: str) -> Fraction:
    assert isinstance(text, str) and text, f"{where}: {text!r} is not a fraction like '1/16'"
    return Fraction(text)
