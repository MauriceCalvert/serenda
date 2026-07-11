"""Ritornello verb registrations: fill the engine registry with the genre verbs.

Importing this module registers every ritornello verb into `grammar.registry`
(the entry-point pattern). The shared interpreter dispatches by name over that
registry and never imports this genre module; the ritornello model imports this
module so registration happens when the genre is selected (like
`composition_model.__init__` importing each model for its side effect).

The variant verbs (spin/turn/dialogue/lift) take a `variant_offset` script arg,
added to the segment's drawn cell_variant -- the scripts stay free of planner
state. `cascade` spans its `bars` arg; `gate` spans two bars.
"""

from common.domain import Note
from grammar.emit import Frame
from grammar.registry import Verb, bar_verb, register, variant_verb
from grammar.verbs.ritornello.render_epilog import close_bar, p_bar, y_bar
from grammar.verbs.ritornello.render_far import (
    bariolage_bar, dim7_bar, evasion_bar, gate_bars, station_bar,
)
from grammar.verbs.ritornello.verbs_b import b5_close_bar, lament_bar, lift_bar
from grammar.verbs.ritornello.verbs_chain import cascade_bars, motor_bar, tip_bar
from grammar.verbs.ritornello.verbs_episode import (
    axis_bar, chain_cell_bar, crest_close_bar, dialogue_bar,
)
from grammar.verbs.ritornello.verbs_solo import scaffold_bar, spin_bar
from grammar.verbs.ritornello.verbs_tutti import hammer_bar, turn_bar
from grammar.verbs.ritornello.verbs_walkup import walkup_bar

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


# Verb name -> engine adapter (A001: a dict, no if-chain). Registered into the
# engine-owned registry below.
_VERBS: dict[str, Verb] = {
    "hammer": bar_verb(hammer_bar),
    "turn": variant_verb(turn_bar),
    "walkup": bar_verb(walkup_bar),
    "motor": bar_verb(motor_bar),
    "tip": bar_verb(tip_bar),
    "cascade": _cascade,
    "y": bar_verb(y_bar),
    "p": bar_verb(p_bar),
    "close": bar_verb(close_bar),
    "scaffold": bar_verb(scaffold_bar),
    "spin": variant_verb(spin_bar),
    "chain_cell": bar_verb(chain_cell_bar),
    "crest_close": bar_verb(crest_close_bar),
    "dialogue": variant_verb(dialogue_bar),
    "axis": bar_verb(axis_bar),
    "lament": bar_verb(lament_bar),
    "lift": variant_verb(lift_bar),
    "b5_close_bar": bar_verb(b5_close_bar),
    "station": bar_verb(station_bar),
    "bariolage": bar_verb(bariolage_bar),
    "dim7": bar_verb(dim7_bar),
    "gate": _gate,
    "evasion": bar_verb(evasion_bar),
}

for _name, _verb in _VERBS.items():
    register(name=_name, verb=_verb)
