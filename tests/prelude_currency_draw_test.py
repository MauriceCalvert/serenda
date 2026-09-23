"""Per-piece governing-currency draw (finding 0330 Stage 2, Lever 1).

Every device-schedule prelude used to hold ONE currency -- always sixteenths. A piece now draws a
governing currency per seed and prefers a cell of that grain, so seeds inhabit different rhythmic
worlds. Checked here: the cell-currency classifier (`cell_currency`), the `currency_first` ranking (a
stable preference), the per-seed target draw (`piece_currency`: deterministic, drawn from the FEASIBLE
set so it never falls back), and `feasible_currencies`. The compose grid is 1/16, so the axis is
{8th, 16th} only -- a quarter (or a dotted eighth) is "other", never a target.
"""
from fractions import Fraction

import pytest
from types import SimpleNamespace

from common.domain import GestureCell
from common.figure_currency import cell_currency
from composition_model.device_schedule_currency import (
    currency_first,
    feasible_currencies,
    piece_currency,
)

_BOTH = frozenset({"8th", "16th"})
# The rankings order pool ROWS since #0507 (cell + the metre it was mined in); the source metre
# plays no part in a currency ranking, so one stands in for all of them here.
_M = (4, 4)


def _rows(*cells) -> list:
    return [(_M, c) for c in cells]

_16 = Fraction(1, 16)
_8 = Fraction(1, 8)
_EIGHTH = GestureCell(intervals=(2, -1, 2), durations=(_8, _8, _8, _8))
_SIXTEENTH = GestureCell(intervals=(2, 3, -5, 2, 3), durations=(_16,) * 5 + (Fraction(3, 16),))
_QUARTER = GestureCell(intervals=(2, -1, 2), durations=(Fraction(1, 4),) * 4)


def check_cell_currency_bins() -> None:
    """Modal note-value binned by magnitude: a pure eighth cell is '8th', the 846 sixteenth arpeggio
    is '16th', a quarter cell is 'other' (a real figure, but not a targeted currency)."""
    assert cell_currency(_EIGHTH) == "8th"
    assert cell_currency(_SIXTEENTH) == "16th"
    assert cell_currency(_QUARTER) == "other"


def check_currency_first_ranks_the_target() -> None:
    """The target currency sorts first, stably -- an eighth cell ahead of sixteenths when the piece
    wants eighths."""
    got = currency_first(_rows(_SIXTEENTH, _SIXTEENTH, _EIGHTH, _SIXTEENTH), "8th")
    assert got[0][1] is _EIGHTH, "the target-currency cell must rank first"


def check_currency_first_is_not_a_filter() -> None:
    """Prefer, never filter: with no cell at the target currency the pool passes through untouched, so
    the draw still finds a (fallback) cell -- exactly the contour/variety-rank contract."""
    pool = _rows(_SIXTEENTH, _QUARTER)
    assert currency_first(pool, "8th") == pool


def check_currency_first_is_stable_within_the_target() -> None:
    """Determinism (A005): two target-currency cells keep the caller's (shuffled) order."""
    a = GestureCell(intervals=(1, -1, 1), durations=(_8, _8, _8, _8))
    b = GestureCell(intervals=(2, -2, 2), durations=(_8, _8, _8, _8))
    assert currency_first(_rows(a, _SIXTEENTH, b), "8th") == _rows(a, b, _SIXTEENTH)


def check_piece_currency_is_deterministic() -> None:
    """A pure function of the seed (A005): the same seed always yields the same target."""
    for seed in (1, 7, 42, 1000):
        assert (piece_currency(brief=SimpleNamespace(seed=seed), feasible=_BOTH)
                == piece_currency(brief=SimpleNamespace(seed=seed), feasible=_BOTH))


def check_piece_currency_never_falls_back() -> None:
    """FALLBACK IS ILLEGAL: the target is drawn from the FEASIBLE set only. With just 16th feasible
    every seed is 16th; with just 8th feasible every seed is 8th -- never a currency the piece cannot
    seat, and never a silent 16th when 8th was wanted but unseatable."""
    only16 = frozenset({"16th"})
    only8 = frozenset({"8th"})
    assert all(piece_currency(brief=SimpleNamespace(seed=s), feasible=only16) == "16th"
               for s in range(500))
    assert all(piece_currency(brief=SimpleNamespace(seed=s), feasible=only8) == "8th"
               for s in range(500))


def check_piece_currency_rate_matches_bach_when_both_feasible() -> None:
    """When both currencies have a seatable cell the eighth share is ~24% (finding 0330), the
    sixteenth the remainder -- so most seeds are 16th and roughly one in four flows in eighths."""
    n = 5000
    eighths = sum(1 for s in range(n)
                  if piece_currency(brief=SimpleNamespace(seed=s), feasible=_BOTH) == "8th")
    share = eighths / n
    assert 0.21 < share < 0.27, f"eighth share {share:.3f} is not ~0.24"


def check_feasible_currencies_reads_the_pool() -> None:
    """The motion_preludes pool carries both 8th and 16th figures, so with a permissive seat both are
    feasible for a 4/4 bar -- the domain the per-piece currency is drawn from."""
    brief = SimpleNamespace(schedule_type="motion_preludes")
    got = feasible_currencies(brief=brief, seats=lambda c: True, metre=(4, 4))
    assert got == _BOTH, f"expected both grid currencies feasible, got {got}"
    # A seat that rejects everything leaves nothing feasible -> the empty set (piece_currency then
    # nominal-16ths, and draw_cell throws on the empty pool rather than degrading).
    assert feasible_currencies(brief=brief, seats=lambda c: False, metre=(4, 4)) == frozenset()


def check_piece_currency_refuses_an_empty_feasible_set() -> None:
    """REJECT: no grid currency has an admissible cell. The throw is here, naming every gate a cell
    passes -- the peer refusal among them -- not two draws later as a disagreement between gates."""
    with pytest.raises(AssertionError, match="no operator ruling refuses"):
        piece_currency(brief=SimpleNamespace(seed=7), feasible=frozenset())
