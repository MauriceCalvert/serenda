"""tools/nvoice_cells: the nvoice render reporters' shared cell arithmetic (S1.1a's render layer, the S1 delta classifier
and S1.5a's rows layer read it). Hand-built notes throughout.

`changed` counts a moved note once, an added one and a dropped one once each, and an unchanged cell zero; `cells`
files each note by its 1-based bar and its voice. Falsifier (E007): a note before bar 1 is REFUSED.
"""
from __future__ import annotations

import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_cells as cells_layer  # noqa: E402
from common.testing.dto_builders import a_note  # noqa: E402

_Q = Fraction(1, 4)
_CELL = Counter({(Fraction(0), 60, _Q): 1, (_Q, 62, _Q): 1})


@pytest.mark.parametrize("after, count", [
    (Counter({(Fraction(0), 72, _Q): 1, (_Q, 62, _Q): 1}), 1),                          # one note moved an octave
    (Counter({(Fraction(0), 60, _Q): 1, (_Q, 62, _Q): 1, (2 * _Q, 64, _Q): 1}), 1),    # one note added
    (Counter({(Fraction(0), 60, _Q): 1}), 1),                                          # one note dropped
    (Counter({(Fraction(0), 72, _Q): 1}), 2),                                          # one moved and one dropped
    (_CELL, 0),                                                                        # unchanged
])
def check_changed_counts_a_moved_an_added_and_a_dropped_note(after: Counter, count: int) -> None:
    assert cells_layer.changed(before=_CELL, after=after) == count
    assert cells_layer.changed(before=after, after=_CELL) == count, "the count is symmetric"


def check_cells_file_each_note_by_bar_and_voice() -> None:
    notes = [a_note(onset=Fraction(0), voice=0), a_note(onset=Fraction(5, 4), voice=1, pitch=48),
             a_note(onset=Fraction(1, 2), voice=0, pitch=64)]
    assert cells_layer.cells(notes=notes, bar_length=Fraction(1)) == {
        (1, 0): Counter({(Fraction(0), 60, _Q): 1, (Fraction(1, 2), 64, _Q): 1}),
        (2, 1): Counter({(Fraction(5, 4), 48, _Q): 1})}


def check_a_note_before_bar_one_is_refused() -> None:
    with pytest.raises(AssertionError, match="no note before bar 1"):
        cells_layer.cells(notes=[a_note(onset=Fraction(-1, 4))], bar_length=Fraction(1))
