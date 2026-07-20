"""Falsifiable tests for the spun figure's rhythmic developing-variation (elaboration_rhetoric #4).

An ``elaborate`` spun span BREATHES: every 3rd bar AUGMENTS the cell (its notes twice as long) for a
rhythmic relief bar, so the running figure is not a uniform ribbon. A non-elaborate span keeps the
base rhythm every bar (byte-identical), so the ear-approved wtc_prelude is untouched.
"""
from collections import defaultdict
from fractions import Fraction

from common.domain import GestureCell
from driver import compose
from figuration.spun_elaboration import bar_rhythm_cell

_S: Fraction = Fraction(1, 16)
_CELL: GestureCell = GestureCell(intervals=(2, -3, -3), durations=(_S, _S, _S, _S))


def check_running_bar_keeps_the_base_rhythm():
    """A non-relief bar spins the cell at its base speed. Falsifiable: if every bar augmented, the
    running figure (the genre's whole point) would never sound."""
    assert bar_rhythm_cell(cell=_CELL, bar=2).durations == _CELL.durations   # 2 % 3 != 0


def check_relief_bar_augments_the_rhythm_keeping_the_shape():
    """Every 3rd bar AUGMENTS the cell -- durations doubled, INTERVALS untouched -- so the figure
    breathes while staying recognisably the same shape (developing variation, not a new motif).
    Falsifiable: a no-op gate would leave the relief bar identical to the running bars."""
    c = bar_rhythm_cell(cell=_CELL, bar=3)                                   # 3 % 3 == 0
    assert c.intervals == _CELL.intervals, "developing variation keeps the melodic shape"
    assert c.durations == tuple(d * 2 for d in _CELL.durations), "the relief bar is augmented"


def check_elaborate_piece_breathes_bar_to_bar():
    """An elaborate device_schedule piece varies its per-bar figure density (the relief bars are
    sparser than the running bars), so the surface is not a uniform ribbon. Falsifiable: the old
    tile-one-cell figure held a near-constant density every bar."""
    r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": 1007, "home_key": "C"},
                output_dir=None, total_bars=30, trace=False, humanise_profile=None)
    bl = r.plan.bar_length
    per_bar: dict[int, int] = defaultdict(int)
    for n in r.notes:
        if n.voice == 0:
            per_bar[int(n.onset // bl)] += 1
    counts = [per_bar[b] for b in sorted(per_bar)]
    assert len(set(counts)) >= 3, \
        f"the elaborate figure must vary its density bar-to-bar, got counts {counts}"
