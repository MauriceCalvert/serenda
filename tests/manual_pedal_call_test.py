# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""The organ opening's call bars never state one cell three bars running (the checker's `literal_repeat`, D019):
a two-attack head's fragment is its own statement, so the call cycles its four forms instead of restating."""
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import GestureCell
from composition_model.manual_pedal_opening import call_bar

_SLOT = SimpleNamespace(local_key="Cm")
_ANY = SimpleNamespace(in_range=lambda *, pitch: True)
_SIXTEENTH = Fraction(1, 16)


def _bars(cell: GestureCell, count: int) -> list[tuple[tuple[int, ...], tuple[Fraction, ...]]]:
    lines = [call_bar(onset=Fraction(i), index=i, slot=_SLOT, degree=1, cell=cell, instrument=_ANY)
             for i in range(count)]
    return [(tuple(p for _, _, p in line), tuple(d for _, d, _ in line)) for line in lines]


def _longest_run(bars: list) -> int:
    run = best = 1
    for before, after in zip(bars, bars[1:]):
        run = run + 1 if before == after else 1
        best = max(best, run)
    return best


@pytest.mark.parametrize("intervals, durations", [
    ((3,), (_SIXTEENTH, _SIXTEENTH)),
    ((3, -1), (_SIXTEENTH, _SIXTEENTH, Fraction(1, 8))),
], ids=["two_attack_head", "three_attack_head"])
def check_the_call_never_states_one_cell_three_bars_running(intervals: tuple, durations: tuple) -> None:
    """REJECT (the restating call): index 3 and every index past it used to repeat the statement, so a two-attack
    head sounded the same cell in bars 4, 5 and 6."""
    bars = _bars(GestureCell(intervals=intervals, durations=durations), 8)
    assert _longest_run(bars) <= 2, bars


def check_the_call_cycles_its_four_forms() -> None:
    cell = GestureCell(intervals=(3, -1), durations=(_SIXTEENTH, _SIXTEENTH, Fraction(1, 8)))
    bars = _bars(cell, 8)
    assert bars[:4] == bars[4:], "bar 5 starts the cycle again: statement, echo, inversion, fragment"
