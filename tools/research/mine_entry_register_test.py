"""tools/research/mine_entry_register: the statement window (#0414).

No corpus is read. The window reads only what the lower voice STRIKES inside it: a note held in
from before the entry is the previous material's, not the statement's -- the must-reject case.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_entry_register as mer  # noqa: E402

_ROWS: list[tuple[Fraction, Fraction, int]] = [
    (Fraction(0), Fraction(2), 30),          # struck before the window, held through it
    (Fraction(1), Fraction(1, 4), 48),
    (Fraction(5, 4), Fraction(1, 4), 43),
    (Fraction(2), Fraction(1, 4), 36),       # struck at the window's end -- outside [1, 2)
]


def check_a_held_note_is_not_the_statement() -> None:
    """MUST REJECT: the held 30 would be the floor if sounding counted."""
    assert mer._statement_floor(_ROWS, Fraction(1), Fraction(2)) == 43


def check_the_window_is_half_open() -> None:
    assert mer._statement_floor(_ROWS, Fraction(1), Fraction(9, 4)) == 36


def check_a_silent_window_has_no_floor() -> None:
    assert mer._statement_floor(_ROWS, Fraction(3), Fraction(4)) is None
