"""The melody band's per-bar ceiling (`register.melody_skeleton.bar_ceiling`): a bar keeps a semitone under the top key
for the chromatic raise exactly where a slot sounding in it raises the top key's pitch class (essercizio Gm/476: F5 = 89,
the harpsichord's top key, spelled F#5 = 90 under a D chord), and leaves the top key in reach everywhere else (F/4: F6
in F major, which no slot raised, withheld, and the restatement fell into a literal_repeat)."""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from register.melody_skeleton import bar_ceiling

_BAR = Fraction(3, 8)
_TOP = 89                                            # the harpsichord's top key, F (pc 5)


def _slot(start: Fraction, end: Fraction, raised: frozenset[int]) -> HarmonicSlot:
    return HarmonicSlot(start=start, end=end, local_key="Gm", function="D", numeral="V", root_pc=2,
                        chord_pcs=frozenset({2, 6, 9}), raised_natural_pcs=raised, is_dominant_prep=False)


def _grid(*raised: frozenset[int]) -> HarmonicGrid:
    half = _BAR / 2
    return HarmonicGrid(slots=tuple(_slot(k * half, (k + 1) * half, r) for k, r in enumerate(raised)))


def check_a_bar_whose_slot_raises_the_top_key_reserves_the_raise() -> None:
    # MUST REJECT the top key as a natural pitch where it will sound a semitone higher
    grid = _grid(frozenset(), frozenset({5}), frozenset(), frozenset())
    assert bar_ceiling(grid=grid, bar_start=Fraction(0), bar_length=_BAR, sounding_high=_TOP) == _TOP - 1


def check_a_bar_that_raises_another_pc_keeps_the_top_key() -> None:
    grid = _grid(frozenset({0}), frozenset(), frozenset({5}), frozenset())   # F raised only in the NEXT bar
    assert bar_ceiling(grid=grid, bar_start=Fraction(0), bar_length=_BAR, sounding_high=_TOP) == _TOP
    assert bar_ceiling(grid=grid, bar_start=_BAR, bar_length=_BAR, sounding_high=_TOP) == _TOP - 1
