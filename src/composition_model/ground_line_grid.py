"""The HARMONIC GRID of a ground line: one slot per planned window, contiguous over the whole piece
(`docs/Tier3_Design/chaconne/_readme.md` S8.1).

A window's chord is already planned; this names it for the grid -- its root (the member the most others stand a
third, a fifth or a seventh above, the bass on a tie), its function by the root's degree, its numeral -- and states
the naturals it raises, the one alteration channel the speller reads. The beats before the first statement hold its
first chord, and the beats after the last its final chord.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from composition_model.ground_line_plan import Statement, Window
from theory.grid_harmony import alterations_from_chord, degree_of_pc

_PITCH_CLASSES = 12
_ABOVE_ROOT = frozenset({3, 4, 6, 7, 10})
_MAJOR_THIRD = 4
_DIMINISHED_FIFTH = 6
_FUNCTIONS = {1: "T", 3: "T", 6: "T", 2: "PD", 4: "PD", 5: "D", 7: "D"}
_NUMERALS = ("i", "ii", "iii", "iv", "v", "vi", "vii")


def ground_grid(*, statements: tuple[Statement, ...], piece_end: Fraction) -> HarmonicGrid:
    """The grid over [0, piece_end): every window's slot, the first and last stretched to the piece's edges."""
    slots = [_slot(window=w, key=s.key, start=w.start, end=w.end) for s in statements for w in s.windows]
    first, last = statements[0], statements[-1]
    slots[0] = _slot(window=first.windows[0], key=first.key, start=Fraction(0), end=first.windows[0].end)
    slots[-1] = _slot(window=last.windows[-1], key=last.key, start=last.windows[-1].start, end=piece_end)
    return HarmonicGrid(slots=tuple(slots))


def _root(*, window: Window) -> int:
    def stands_on(root: int) -> int:
        return sum(1 for pc in window.chord_pcs if (pc - root) % _PITCH_CLASSES in _ABOVE_ROOT)  # lawcheck: L028 pitch-class fold

    return max(sorted(window.chord_pcs), key=lambda r: (stands_on(r), r == window.bass_pc))


def _slot(*, window: Window, key: str, start: Fraction, end: Fraction) -> HarmonicSlot:
    root = _root(window=window)
    degree = degree_of_pc(pc=root, key=key)
    intervals = {(pc - root) % _PITCH_CLASSES for pc in window.chord_pcs}  # lawcheck: L028 pitch-class fold
    numeral = _NUMERALS[degree - 1].upper() if _MAJOR_THIRD in intervals else _NUMERALS[degree - 1]
    numeral += "o" if _DIMINISHED_FIFTH in intervals and _MAJOR_THIRD not in intervals else ""
    return HarmonicSlot(start=start, end=end, local_key=key, function=_FUNCTIONS[degree], numeral=numeral,
                        root_pc=root, chord_pcs=window.chord_pcs,
                        raised_natural_pcs=alterations_from_chord(chord_pcs=window.chord_pcs, local_key=key),
                        is_dominant_prep=False)
