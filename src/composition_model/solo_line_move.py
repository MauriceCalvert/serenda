"""The line's three MOVES (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14): what a window does to the tile before it.

An EXACT repeat copies it, and is offered only inside a bar under one root -- 0 of 47 bar-line pairs in 1007
and 1 of 87 in 1009 cross a bar line, so it is a law and not a tendency. A RE-FIT moves each note that is no
longer a chord tone onto the new chord by the smallest scale step, keeping the rhythm and the step/leap profile
(`solo_line_tiles.refits`); it is offered only across a root change in one key, because under one root nothing
is stale and the rule yields nothing (S8.15: Bach's same-root re-fits keep the shape id while each slot's
chord-tone status changes, and that rule is not measured yet). A NEW SHAPE is one of the model's own templates,
seated (`solo_line_new_shape`), and is what every sounding window offers.

Either way the tile stays inside its bar's band and takes the new anchor where it stood on the old one: a
re-fit that leaves the bar's bass behind is not a re-fit of this bar.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain_figure import FIGURE_MOVES
from composition_model.solo_line_shape import Shape
from composition_model.solo_line_tiles import refits
from composition_model.solo_line_windows import LineWindow

_EXACT, _REFIT, _NEW = FIGURE_MOVES
_HELD = "root_change_bass_held"
_SAME_ROOT = "same_root"
_INSIDE = "inside"

# One filling of a window: its pitches and their onsets from the window's start, in whole notes.
Filling = tuple[tuple[int, ...], tuple[Fraction, ...]]


@dataclass(frozen=True)
class LineTile:
    """One window as the line filled it: the move drawn, the moves it could have drawn, and the filling.

    `shape` is the cell's rhythm and contour, which the window two on reads to draw a RETURN; `sounded`
    is which of the bar's two ANCHORS this cell touched -- its bass, its roof, both or neither
    (`solo_line_cell_weights.MASKS`) -- which the chain carries to the bar's end (S13)."""
    window:  LineWindow
    move:    str
    offered: tuple[str, ...]
    pitches: tuple[int, ...]
    onsets:  tuple[Fraction, ...]
    shape:   "Shape | None" = None
    sounded: int = 0


def exact_repeat(*, window: LineWindow, before: LineTile | None) -> "Filling | None":
    """The one CONCRETE filling a window offers: the cell before it, note for note. Offered only inside
    a bar under one root -- 0 of 32 bar-line pairs and 0 of 25 over a held bass cross into one (section
    11.3). Every other move is DRAWN and realised (`solo_line_cell_pick`), never copied."""
    if before is None or not before.pitches or window.place != _INSIDE or window.context != _SAME_ROOT:
        return None
    return (before.pitches, before.onsets)


def _refit(*, window: LineWindow, before: LineTile | None) -> tuple[Filling, ...]:
    if before is None or before.window.seat.key != window.seat.key:
        return ()
    found = refits(tile=before.pitches, key=window.seat.key, old_root=before.window.seat.root_class,
                   new_root=window.seat.root_class,
                   held=window.seat.anchor if window.context == _HELD else None)
    return tuple((moved, before.onsets) for moved in found if _stands(moved=moved, window=window, before=before))


def _stands(*, moved: tuple[int, ...], window: LineWindow, before: LineTile) -> bool:
    """A re-fit stays inside the bar's band, and takes the new anchor where it stood on the old one."""
    here, there = window.seat, before.window.seat
    return (here.anchor <= min(moved) and max(moved) <= here.ceiling
            and (min(moved) == here.anchor or min(before.pitches) != there.anchor))
