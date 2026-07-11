"""The verb table for the bar-program interpreter (A001: a dict registry).

Each adapter runs one verb at the interpreter's bar cursor and returns the
bars it consumed (most 1; cascade its `bars` arg; gate 2). The variant verbs
(spin/turn/dialogue/lift) take a `variant_offset` script arg, added to the
segment's drawn cell_variant -- the scripts stay free of planner state.
"""

from typing import Callable

from common.domain import Note
from grammar.verbs.ritornello.render_epilog import close_bar, p_bar, y_bar
from grammar.verbs.ritornello.render_far import (
    bariolage_bar, dim7_bar, evasion_bar, gate_bars, station_bar,
)
from grammar.emit import Frame
from grammar.verbs.ritornello.verbs_b import b5_close_bar, lament_bar, lift_bar
from grammar.verbs.ritornello.verbs_chain import cascade_bars, motor_bar, tip_bar
from grammar.verbs.ritornello.verbs_solo import (
    axis_bar, chain_cell_bar, crest_close_bar, dialogue_bar, scaffold_bar,
    spin_bar,
)
from grammar.verbs.ritornello.verbs_tutti import hammer_bar, turn_bar
from grammar.verbs.ritornello.verbs_walkup import walkup_bar

_GATE_SPAN_BARS: int = 2
Verb = Callable[..., int]


def _bar_verb(fn: Callable[..., None]) -> Verb:
    """A plain one-bar verb: script args pass through as keywords."""
    def run(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
        fn(notes, frame=frame, bar_index=cursor, **args)
        return 1
    return run


def _variant_verb(fn: Callable[..., None]) -> Verb:
    """A one-bar verb whose `variant` = drawn cell_variant + variant_offset."""
    def run(notes: list[Note], *, frame: Frame, cursor: int, args: dict) -> int:
        rest: dict = {k: v for k, v in args.items() if k != "variant_offset"}
        fn(notes, frame=frame, bar_index=cursor,
           variant=frame.seg.params.cell_variant + args.get("variant_offset", 0),
           **rest)
        return 1
    return run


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


VERBS: dict[str, Verb] = {
    "hammer": _bar_verb(hammer_bar),
    "turn": _variant_verb(turn_bar),
    "walkup": _bar_verb(walkup_bar),
    "motor": _bar_verb(motor_bar),
    "tip": _bar_verb(tip_bar),
    "cascade": _cascade,
    "y": _bar_verb(y_bar),
    "p": _bar_verb(p_bar),
    "close": _bar_verb(close_bar),
    "scaffold": _bar_verb(scaffold_bar),
    "spin": _variant_verb(spin_bar),
    "chain_cell": _bar_verb(chain_cell_bar),
    "crest_close": _bar_verb(crest_close_bar),
    "dialogue": _variant_verb(dialogue_bar),
    "axis": _bar_verb(axis_bar),
    "lament": _bar_verb(lament_bar),
    "lift": _variant_verb(lift_bar),
    "b5_close_bar": _bar_verb(b5_close_bar),
    "station": _bar_verb(station_bar),
    "bariolage": _bar_verb(bariolage_bar),
    "dim7": _bar_verb(dim7_bar),
    "gate": _gate,
    "evasion": _bar_verb(evasion_bar),
}
