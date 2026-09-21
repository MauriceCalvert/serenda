"""The METRE GATE on a mined figure cell (#0507, operator ruling 2026-09-21: A REPEAT MUST FIT
THE BEATS).

The gate admits a cell into a composing metre only where its statement divides the bar AND its
repeat agrees with where that bar's beats fall. Each rule below ships with the fixture it MUST
reject, because the whole finding is a gate that was not refusing anything: `_fits_metre` asked
only that the span divide the bar, so a 3/8 figure tiled a 3/4 bar twice and put its boundary at
the half bar, where a triple metre has no beat.
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from composition_model.device_schedule_cell_metre import (
    cell_fits_metre,
    cell_span,
    tiles_the_bar,
)
from composition_model.device_schedule_cells import _interesting, _load_vocab
from composition_model.device_schedule_geometry import GRAMMARS_DIR

_16 = Fraction(1, 16)
_8 = Fraction(1, 8)

# BWV 823's mined 3/8 figure: three eighths, one statement per 3/8 bar.
_THREE_EIGHT = GestureCell(intervals=(7, -1), durations=(_8, _8, _8))
# BWV 884's mined 3/4 figure: twelve sixteenths, one statement per 3/4 bar. This is the cell the
# 3/4 preludes draw once the gate is on, and it is Bach's own, in Bach's own bar.
_THREE_FOUR = GestureCell(
    intervals=(2, -3, 3, -2, 2, -4, 4, -3, 3, -2, 2), durations=(_16,) * 12)
# BWV 846's mined 4/4 figure: a half-bar statement that tiles the 4/4 bar TWICE, on its beats.
_HALF_OF_FOUR_FOUR = GestureCell(
    intervals=(2, 3, -5, 2, 3), durations=(_16,) * 5 + (Fraction(3, 16),))
# BWV 807's mined 3/4 figure: a QUARTER-long statement, which tiles a 3/4 bar three times -- once
# per beat. The repeat agrees with the beats, so the ruling admits it.
_BEAT_OF_THREE_FOUR = GestureCell(intervals=(-1, 1, 2), durations=(_16,) * 4)


def check_a_statement_that_does_not_divide_the_bar_is_refused() -> None:
    """The older half of the gate, unchanged in meaning: a statement that cannot tile is truncated
    at every bar line and contradicts the metre."""
    seven_sixteenths = GestureCell(intervals=(1, 1, 1, 1, 1, 1), durations=(_16,) * 7)
    assert not tiles_the_bar(cell=seven_sixteenths, bar=Fraction(1))
    assert not cell_fits_metre(source_metre=(4, 4), cell=seven_sixteenths, metre=(4, 4))


def check_a_whole_bar_cell_is_admitted_in_its_own_metre() -> None:
    """The ordinary case, and the one the gate must never break: a figure written for a 3/4 bar,
    composed in 3/4."""
    assert cell_fits_metre(source_metre=(3, 4), cell=_THREE_FOUR, metre=(3, 4))
    assert cell_span(_THREE_FOUR) == Fraction(3, 4)


def check_a_three_eight_cell_is_refused_in_three_four() -> None:
    """THE REJECT FIXTURE the finding was raised on. A 3/8 statement laid twice into a 3/4 bar has
    a period of three quavers against a crotchet beat: neither divides the other, so the boundary
    falls at the half bar -- Bob's 6+6, and the barline doing no work. The old gate admitted it,
    because 3/8 divides 3/4."""
    assert tiles_the_bar(cell=_THREE_EIGHT, bar=Fraction(3, 4)), (
        "the old tiling test admitted it, which is why the finding exists")
    assert not cell_fits_metre(source_metre=(3, 8), cell=_THREE_EIGHT, metre=(3, 4))


def check_a_three_eight_cell_is_admitted_in_six_eight() -> None:
    """The same cell, the metre it BELONGS in. A 3/8 statement laid twice IS a 6/8 bar -- its
    boundary is the second dotted beat -- so the ruling admits it and 6/8 keeps its supply. This is
    the fixture that falsifies same-metre-only, which the operator REFUSED."""
    assert cell_fits_metre(source_metre=(3, 8), cell=_THREE_EIGHT, metre=(6, 8))


def check_a_six_eight_bar_cell_is_refused_in_three_four() -> None:
    """The second clause, which catches a WHOLE-BAR cell -- it has no tiling boundary to test at
    all. 6/8 and 3/4 share a bar length and nothing else: a dotted-crotchet beat against a crotchet
    one is a hemiola in every bar. The old gate admitted every one of these."""
    whole_bar = GestureCell(intervals=(2, -3, 3), durations=(_8,) * 3 + (Fraction(3, 8),))
    assert tiles_the_bar(cell=whole_bar, bar=Fraction(3, 4))
    assert not cell_fits_metre(source_metre=(6, 8), cell=whole_bar, metre=(3, 4))
    assert cell_fits_metre(source_metre=(6, 8), cell=whole_bar, metre=(6, 8))


def check_a_repeat_on_the_beats_is_admitted() -> None:
    """The ruling ALLOWS a short figure to repeat within a bar where the repeat agrees with the
    beats: a quarter-long statement states each of a 3/4 bar's three crotchets."""
    assert cell_fits_metre(source_metre=(3, 4), cell=_BEAT_OF_THREE_FOUR, metre=(3, 4))
    assert cell_fits_metre(source_metre=(4, 4), cell=_HALF_OF_FOUR_FOUR, metre=(4, 4))


def check_a_half_bar_statement_is_refused_in_a_triple_bar_even_in_its_own_metre() -> None:
    """THE REJECT FIXTURE for provenance. The rule is about where a REPEAT falls, not about where
    the cell came from: a 3/4 cell whose statement spans 3/8 tiles its OWN bar twice and lands its
    boundary at the half bar, which is the figure this finding was raised about. A
    `source_metre == metre` escape hatch would have re-admitted it."""
    half = GestureCell(intervals=(5, -2), durations=(Fraction(1, 4), _16, _16))
    assert cell_span(half) == Fraction(3, 8)
    assert tiles_the_bar(cell=half, bar=Fraction(3, 4))
    assert not cell_fits_metre(source_metre=(3, 4), cell=half, metre=(3, 4))


def check_a_zero_length_statement_throws() -> None:
    """Defensive: a cell with no length cannot be judged and must not be silently refused."""
    with pytest.raises(AssertionError, match="positive length"):
        cell_span(GestureCell(intervals=(), durations=()))


def check_no_metre_the_live_pools_attest_is_emptied() -> None:
    """The gate is a FILTER, and a filter that can empty a legal metre is a bug rather than a
    tuning. Every metre the two live pools attest keeps at least one drawable cell, which is why
    the metre palette is unchanged by this change."""
    for slice_name in ("motion_preludes", "preludes"):
        pool = _load_vocab(GRAMMARS_DIR / f"{slice_name}_cells.yaml")
        for metre in sorted({m for m, _c in pool}):
            drawable = [c for sm, c in pool
                        if cell_fits_metre(source_metre=sm, cell=c, metre=metre) and _interesting(c)]
            assert drawable, f"{slice_name}: the gate empties {metre[0]}/{metre[1]}"


def check_the_gate_removes_the_foreign_material_it_was_written_for() -> None:
    """The counted effect, so a later change that quietly re-admits the 6+6 material fails here.
    3/4 drops from 17 reachable cells to 9 -- all nine its OWN -- and 6/8 from 17 to 8, keeping the
    3/8 cells whose double statement IS a 6/8 bar. 4/4, 2/2, 2/4, 3/8 and 9/8 are untouched."""
    pool = _load_vocab(GRAMMARS_DIR / "motion_preludes_cells.yaml")

    def reach(metre: tuple[int, int]) -> int:
        return sum(1 for sm, c in pool
                   if cell_fits_metre(source_metre=sm, cell=c, metre=metre) and _interesting(c))

    assert reach((3, 4)) == 9 and reach((6, 8)) == 8
    assert all(sm == (3, 4) for sm, c in pool
               if cell_fits_metre(source_metre=sm, cell=c, metre=(3, 4)) and _interesting(c))
    assert (reach((4, 4)), reach((2, 2)), reach((2, 4)), reach((3, 8)), reach((9, 8))) == (
        15, 15, 5, 6, 7)
