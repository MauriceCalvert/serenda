"""The cell draw PREFERS an interesting cell -- one carrying a leap or a rhythm change -- over the
bland scalar run, and prefers is not requires (operator ruling 2026-08-19, superseding the
density-first ranking planner_authority.md S11.11).

Density-first always preferred the one densest cell, which at 4/4 was the uniform scalar run --
"running scalar 16ths without leaps or rhythm variation are bland by construction". Variety-first
ranks a cell ahead of that run when it has a salient LEAP (an interval a fifth or wider,
`_FIGURE_LEAP_STEPS`; thirds and fourths read as broken-chord figuration, not a leap) OR a rhythm
change (more than one duration). The already-shuffled pool is stable-sorted so the seeded shuffle
still decides the order WITHIN the interesting tier -- so successive seeds draw DIFFERENT
interesting cells, the cross-seed variety density-first lost -- and none of the three draw gates
can be emptied by a mere reorder.

The rejecting fixtures -- each FAILS on a wrong threshold or a non-stable / filtering ranking:

  * `check_a_fourth_is_figuration_not_a_leap` fails on a leap threshold of a third or a fourth
    (|i| >= 2 or 3): the WTC 847 cell skips a fourth yet the ear hears it as scalar.
  * `check_a_leap_lifts_a_uniform_cell` / `check_a_rhythm_change_lifts_a_scalar_cell` fail on a
    predicate that reads only one of the two interest signals.
  * `check_interesting_ranks_before_bland` fails on the unranked pool, which leaves whatever the
    shuffle put first.
  * `check_order_within_the_interesting_tier_is_preserved` fails on an unstable sort, which
    silently re-orders the seed's own decision (A005).
  * `check_an_all_bland_pool_is_unharmed` fails on a filter: the draw must still reach the bland
    cells when nothing else is on offer, never empty the pool.
"""
from fractions import Fraction

from common.domain import GestureCell
from composition_model.device_schedule_cells import (
    _FIGURE_LEAP_STEPS,
    _is_bland,
    _variety_first,
)

_16 = Fraction(1, 16)
# BLAND: uniform sixteenths, no interval wider than a fourth (the WTC 847 shape).
_SCALAR_UNIFORM = GestureCell(intervals=(-3, -1, 1, -2, 2, -1, 1), durations=(_16,) * 8)
# BLAND too: uniform, and its widest skip is a fourth (|3|) -- figuration, not a leap.
_FOURTH_UNIFORM = GestureCell(intervals=(3, -3, 3), durations=(_16,) * 4)
# INTERESTING via a leap: a fifth (|4|), uniform rhythm otherwise.
_LEAPY_UNIFORM = GestureCell(intervals=(4, -4, 4), durations=(_16,) * 4)
# INTERESTING via rhythm: wholly stepwise, but two durations.
_RHYTHM_VARIED = GestureCell(intervals=(1, -1, 1), durations=(_16, _16, Fraction(1, 8), _16))
# INTERESTING via both: the 846 broken chord (a sixth leap + a 3/16).
_ARPEGGIO = GestureCell(intervals=(2, 3, -5, 2, 3), durations=(_16,) * 5 + (Fraction(3, 16),))
# The ranking orders pool ROWS since #0507 -- every cell is carried beside the metre it was mined
# in, because the metre gate downstream cannot judge a cell without it. The source metre plays no
# part in this ranking, so one stands in for all of them here.
_M = (4, 4)


def _rows(*cells: GestureCell) -> list:
    return [(_M, c) for c in cells]


def check_leap_threshold_is_a_fifth() -> None:
    """A salient leap is an interval a fifth or wider (4 diatonic steps); narrower skips are
    figuration, per the operator's ear on the 847 cell."""
    assert _FIGURE_LEAP_STEPS == 4


def check_a_uniform_scalar_run_is_bland() -> None:
    """The 847 shape: uniform rhythm, no leap. This is the cell the ear rejected."""
    assert _is_bland(_SCALAR_UNIFORM)


def check_a_fourth_is_figuration_not_a_leap() -> None:
    """THE REJECT FIXTURE for the threshold. A uniform cell whose WIDEST skip is a fourth is still
    bland -- a leap threshold of a third or a fourth would wrongly rank it as interesting."""
    assert _is_bland(_FOURTH_UNIFORM)


def check_a_leap_lifts_a_uniform_cell() -> None:
    """A fifth-wide leap earns a uniform-rhythm cell its place in the shuffled draw."""
    assert not _is_bland(_LEAPY_UNIFORM)


def check_a_rhythm_change_lifts_a_scalar_cell() -> None:
    """A rhythm change earns a wholly stepwise cell its place -- the other interest signal."""
    assert not _is_bland(_RHYTHM_VARIED)


def check_interesting_ranks_before_bland() -> None:
    """With bland cells around it in the shuffled pool, an interesting cell ranks first -- the
    unranked pool returns whatever the shuffle left in front (`_SCALAR_UNIFORM`)."""
    got = _variety_first(_rows(_SCALAR_UNIFORM, _SCALAR_UNIFORM, _ARPEGGIO, _SCALAR_UNIFORM))
    assert got[0][1] is _ARPEGGIO, "an interesting cell must rank ahead of every bland one"


def check_order_within_the_interesting_tier_is_preserved() -> None:
    """Determinism (A005) and cross-seed variety. The seeded shuffle decides the order inside the
    interesting tier, so the sort must be STABLE: [arpeggio, bland, leapy] -> [arpeggio, leapy,
    bland], never [leapy, arpeggio, bland]."""
    got = _variety_first(_rows(_ARPEGGIO, _SCALAR_UNIFORM, _LEAPY_UNIFORM))
    assert got == _rows(_ARPEGGIO, _LEAPY_UNIFORM, _SCALAR_UNIFORM), (
        f"interesting cells first, in shuffled order; got {[c.intervals for _m, c in got]}")


def check_an_all_bland_pool_is_unharmed() -> None:
    """The reason this is a sort, not a fourth gate. Where every cell is bland a hard rule would
    empty the pool; the ranking returns every cell, order preserved, so the draw still finds one."""
    pool = _rows(_SCALAR_UNIFORM, _FOURTH_UNIFORM)
    assert _variety_first(pool) == pool


def check_an_all_interesting_pool_is_unharmed() -> None:
    """Nothing to demote: the shuffled order passes through untouched, so the seed's choice among
    equally-interesting cells stands."""
    pool = _rows(_ARPEGGIO, _LEAPY_UNIFORM, _RHYTHM_VARIED)
    assert _variety_first(pool) == pool
