"""Develop-rosalia musical tests (device_schedule_executor.md S12).

Positive musical: spin_bar_ascend restates the cell a step HIGHER each statement (the anchor
rises), spin_bar_descend a step LOWER. Negative musical: ascend must NOT be flat/rotating (its
statement openings strictly rise) and must NOT equal descend -- the falsifier for "seq.up folds
onto seq.down". The compass wrap keeps a marching rosalia born-in-compass (L003).
"""
from fractions import Fraction

from common.domain import GestureCell
from figuration.figuration_spun_rosalia import spin_bar_ascend, spin_bar_descend

_CELL = GestureCell(intervals=(1,), durations=(Fraction(1, 8), Fraction(1, 8)))
_CS = Fraction(1, 4)                                   # articulated cell span (two 8ths)


def _pm(p: int) -> int:
    return 60 + p                                       # a simple monotonic position->midi


def _openings(notes) -> list[int]:
    """The midi of each statement's opening note (onset an integer multiple of the cell span)."""
    return [m for (o, _d, m, _g) in notes if (o / _CS).denominator == 1]


def _rosalia(builder):
    return builder(cell=_CELL, start_anchor=10, bar_start=Fraction(0), bar_end=Fraction(1),
                   pos_midi=_pm, up_reach=1, down_reach=0, inst_low=0, inst_high=127)


def check_ascend_rises_per_statement():
    opens = _openings(_rosalia(spin_bar_ascend))
    assert len(opens) >= 3
    assert all(b > a for a, b in zip(opens, opens[1:])), f"ascend must rise, got {opens}"


def check_descend_falls_per_statement():
    opens = _openings(_rosalia(spin_bar_descend))
    assert len(opens) >= 3
    assert all(b < a for a, b in zip(opens, opens[1:])), f"descend must fall, got {opens}"


def check_ascend_is_not_flat_and_differs_from_descend():
    up = _openings(_rosalia(spin_bar_ascend))
    dn = _openings(_rosalia(spin_bar_descend))
    assert up != dn, "ascend must not fold onto descend"
    assert up == sorted(up) and up != sorted(up, reverse=True), "ascend must genuinely climb, not sit flat"


def check_compass_wrap_keeps_notes_in_range():
    # a long ascending march (3 bars, ~12 statements) would climb far past the ceiling; the octave
    # wrap must keep every note born-in-compass (L003), never an out-of-range note.
    lo, hi = 55, 77
    notes = spin_bar_ascend(cell=_CELL, start_anchor=10, bar_start=Fraction(0), bar_end=Fraction(3),
                            pos_midi=_pm, up_reach=1, down_reach=0, inst_low=lo, inst_high=hi)
    assert len(notes) >= 12, "the long march must produce many statements (so a wrap is forced)"
    assert all(lo <= m <= hi for (_o, _d, m, _g) in notes), \
        f"a marching rosalia must stay in [{lo},{hi}], got {sorted({m for _o,_d,m,_g in notes})}"
