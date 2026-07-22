"""Ritornello figure registrations: fill the engine registry with the genre figures.

Importing this module registers every ritornello figure into `grammar.registry`
(the entry-point pattern). The shared interpreter dispatches by name over that
registry and never imports this genre module; the ritornello model imports this
module so registration happens when the genre is selected (like
`composition_model.__init__` importing each model for its side effect).

The variant figures (spin/turn/dialogue/lift) take a `variant_offset` script arg,
added to the segment's drawn cell_variant -- the scripts stay free of planner
state. `cascade` spans its `bars` arg; `gate` spans two bars.
"""

from common.domain import Note
from grammar.emit import Frame
from grammar.registry import Figure, bar_figure, register, variant_figure
from grammar.figures.ritornello.render_epilog import close_bar, p_bar, y_bar
from grammar.figures.ritornello.render_far import (
    bariolage_bar, dim7_bar, evasion_bar, gate_bars, station_bar,
)
from grammar.figures.ritornello.figures_b import b5_close_bar, lament_bar, lift_bar
from grammar.figures.ritornello.figures_chain import cascade_bars, motor_bar, tip_bar
from grammar.figures.ritornello.figures_episode import (
    axis_bar, chain_cell_bar, crest_close_bar, dialogue_bar,
)
from grammar.figures.ritornello.figures_solo import scaffold_bar, spin_bar
from grammar.figures.ritornello.figures_tutti import hammer_bar, turn_bar
from grammar.figures.ritornello.figures_walkup import walkup_bar

_GATE_SPAN_BARS: int = 2


def _cascade(notes: list[Note], *, frame: Frame, cursor: int,
             args: dict) -> int:
    bars: object = args.get("bars")
    assert isinstance(bars, int) and bars >= 1, (
        f"cascade needs an int `bars` arg (its span), got {bars!r}"
    )
    cascade_bars(notes, frame=frame, first_bar_index=cursor, **args)
    return bars


def _gate(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
    assert not args, f"gate takes no args, got {sorted(args)}"
    gate_bars(notes, frame=frame, first_bar_index=cursor)
    return _GATE_SPAN_BARS


# Figure name -> engine adapter (A001: a dict, no if-chain). Registered into the
# engine-owned registry below.
_FIGURES: dict[str, Figure] = {
    "hammer": bar_figure(hammer_bar),
    "turn": variant_figure(turn_bar),
    "walkup": bar_figure(walkup_bar),
    "motor": bar_figure(motor_bar),
    "tip": bar_figure(tip_bar),
    "cascade": _cascade,
    "y": bar_figure(y_bar),
    "p": bar_figure(p_bar),
    "close": bar_figure(close_bar),
    "scaffold": bar_figure(scaffold_bar),
    "spin": variant_figure(spin_bar),
    "chain_cell": bar_figure(chain_cell_bar),
    "crest_close": bar_figure(crest_close_bar),
    "dialogue": variant_figure(dialogue_bar),
    "axis": bar_figure(axis_bar),
    "lament": bar_figure(lament_bar),
    "lift": variant_figure(lift_bar),
    "b5_close_bar": bar_figure(b5_close_bar),
    "station": bar_figure(station_bar),
    "bariolage": bar_figure(bariolage_bar),
    "dim7": bar_figure(dim7_bar),
    "gate": _gate,
    "evasion": bar_figure(evasion_bar),
}

for _name, _figure in _FIGURES.items():
    register(name=_name, figure=_figure)
