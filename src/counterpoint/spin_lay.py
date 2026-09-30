# Duration convention: whole-note units; laid values are GRID CELLS (the window unit each)

"""LAYING a library spin operation's note values on the metric grid (subject_quality_first.md P5 LAYING/HOLD, amended
by addendum A2, 2026-09-29).

- `lay_values`: an operation draws its n values one at a time from its figure's mined currency RESTRICTED to the values
  the running metric state admits (theory.metric_grid.MetricState: M1-M3 at the running onset), renormalised
  over them -- a restriction of the mined distribution, never a new number. There is NO run cap: a figure's
  notes_per_run is its length in notes, not a cap on equal values, and with its odd caps (V.neighbour 3, F.scale
  5, V.turn 5) the canons' gesture_spin.Currency forces an 8th onto an odd 16th (15% / 26% of today's in-operation
  displaced notes). The weighted draw is ONE core with Currency (gesture_spin.on_grid and weighted_key; A007),
  so the canon draws exactly as before. The values' SUM is checked against the remaining budget, cells against
  cells (L028: laid values are summed, never a count times a value); an overrun returns None and the caller
  redraws (P5's _OPERATION_TRIES).
- `lay_restatement`: a restatement's KEPT rhythm -- its source cell's own values -- is offered only when every
  kept value admits at its running onset and they fit the budget; kept or fresh is then drawn at the census's
  rhythm_kept odds. Otherwise the restatement takes its fresh currency.
- THE HOLD lengthens one laid value to the drawn breath (RhythmDraw.breath_cells); it inserts nothing and moves
  no pitch. `hold_seats` names the notes it may lengthen: each starts ON A BEAT (the spin's own crotchets start on
  a beat), is shorter than the hold, and with it lengthened every note from the first on still admits at its
  onset and the whole fits the budget. `draw_hold` draws its presence at hold[band]'s held:total odds only when
  such a seat exists -- conditioned on feasibility -- and its note only over the seats, by the caller's weights
  (the census's role and operation shares); a hold is never drawn and then dropped (L021). `apply_hold` lengthens it.
"""
import random
from collections.abc import Mapping, Sequence
from fractions import Fraction

from counterpoint.gesture_spin import cells_for, on_grid, weighted_key
from theory.metric_grid import MetricState

_KEPT, _FRESH = "kept", "fresh"
_HELD, _TOTAL = "held", "total"


def _cells(value: Fraction, unit: Fraction) -> int:
    """A whole-note value in grid cells (time over time), refused off the grid."""
    cells: Fraction = value / unit
    assert cells.denominator == 1 and cells > 0, f"value {value} is off the {unit} grid"
    return int(cells)


def _fits(values: Sequence[Fraction], state: MetricState) -> bool:
    """Every value admitted at its running onset from *state* (M1-M3)."""
    for value in values:
        if not state.admits(value):
            return False
        state = state.after(value)
    return True


def lay_values(*, currency: Mapping[int, float], n: int, remaining: int, state: MetricState, unit: Fraction,
               rng: random.Random) -> list[int] | None:
    """*n* values in cells from the figure's *currency* ({denominator: share}), each drawn over the values the
    running *state* admits, renormalised; None when an onset admits no currency value or the values overrun
    *remaining* cells."""
    assert n >= 1 and remaining >= 0, f"lay {n} values in {remaining} cells: an operation lays at least one note"
    weights: dict[int, float] = on_grid(currency, unit)
    laid: list[int] = []
    for _ in range(n):
        dens: list[int] = [den for den in weights if state.admits(Fraction(1, den))]
        if not dens:
            return None
        den: int = weighted_key(weights, dens, rng)
        laid.append(cells_for(den, unit))
        if sum(laid) > remaining:
            return None
        state = state.after(Fraction(1, den))
    return laid


def lay_restatement(*, kept: Sequence[Fraction], odds: Mapping[str, int], currency: Mapping[int, float],
                    remaining: int, state: MetricState, unit: Fraction, rng: random.Random) -> list[int] | None:
    """A restatement's values in cells: its source cell's own values *kept* (whole notes), drawn at the census's
    rhythm_kept *odds* ({kept, fresh}) when they seat from *state* and fit *remaining*; else, or when fresh is
    drawn, fresh values from *currency* for as many notes."""
    assert kept and odds[_KEPT] >= 0 and odds[_FRESH] >= 0, f"kept values {kept}, odds {dict(odds)}"
    kept_cells: list[int] = [_cells(value, unit) for value in kept]
    if sum(kept_cells) <= remaining and _fits(kept, state):
        assert odds[_KEPT] + odds[_FRESH] > 0, (
            f"rhythm_kept odds {dict(odds)} measure no restatement: a restatement operation the census never counted "
            f"is not drawable")
        if weighted_key(odds, (_KEPT, _FRESH), rng) == _KEPT:
            return kept_cells
    return lay_values(currency=currency, n=len(kept), remaining=remaining, state=state, unit=unit, rng=rng)


def hold_seats(*, values: Sequence[int], state: MetricState, unit: Fraction, held: int,
               remaining: int) -> tuple[int, ...]:
    """The indices of the laid *values* (cells, laid from *state*) a hold of *held* cells may lengthen: on a
    beat, shorter than the hold, the lengthened line still seated from *state* and within *remaining* cells."""
    assert values and held > 0, f"a hold of {held} cells over {list(values)}"
    seats: list[int] = []
    onset_state: MetricState = state
    for i, cells in enumerate(values):
        lengthened: list[Fraction] = [(held if j == i else c) * unit for j, c in enumerate(values)]
        if (onset_state.on_beat and cells < held and sum(values) - cells + held <= remaining
                and _fits(lengthened, state)):
            seats.append(i)
        onset_state = onset_state.after(cells * unit)
    return tuple(seats)


def draw_hold(*, seats: Mapping[int, float], odds: Mapping[str, int], rng: random.Random) -> int | None:
    """The laid note the hold lengthens, or None: presence at hold[band]'s held:total *odds* only when a seat
    of positive weight exists (conditioned on feasibility), its note drawn over the *seats* by weight."""
    assert 0 <= odds[_HELD] <= odds[_TOTAL] and odds[_TOTAL] > 0, f"hold odds {dict(odds)} are no held:total count"
    feasible: list[int] = sorted(index for index, weight in seats.items() if weight > 0)
    if not feasible or rng.random() >= odds[_HELD] / odds[_TOTAL]:
        return None
    return weighted_key(seats, feasible, rng)


def apply_hold(*, values: Sequence[int], index: int, held: int) -> list[int]:
    """*values* with the one at *index* lengthened to *held* cells: the same notes, one longer."""
    assert 0 <= index < len(values) and held > values[index], (
        f"a hold of {held} cells at {index} of {list(values)}: a hold lengthens one laid value")
    return [held if i == index else cells for i, cells in enumerate(values)]
