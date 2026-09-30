"""Laying a library operation's values on the metric grid (counterpoint.spin_lay; subject_quality_first.md P5, addendum
A2): the currency restricted by the metric state and never run-capped, the kept rhythm only where it seats, the
hold only on a feasible beat, and ONE weighted draw shared with the canons' gesture_spin.Currency. 4/4, 16th
cells."""
import ast
import inspect
import random
from fractions import Fraction

import pytest

from counterpoint import spin_lay
from counterpoint.gesture_figure import currency, run_band
from counterpoint.gesture_spin import Currency, on_grid, weighted_key
from counterpoint.spin_lay import apply_hold, draw_hold, hold_seats, lay_restatement, lay_values
from theory.metric_grid import MetricState, admits, seats

_FOUR: tuple[int, int] = (4, 4)
_UNIT: Fraction = Fraction(1, 16)
_FIGURES: tuple[str, ...] = ("F.scale", "F.arpeggio", "V.neighbour", "V.turn", "F.osc_axis")
_ODDS: dict[str, int] = {"kept": 1, "fresh": 0}


def _state(cells: int, covered: bool = False) -> MetricState:
    return MetricState(metre=_FOUR, onset=cells * _UNIT, covered=covered)


def _walk(values: list[int], state: MetricState) -> MetricState:
    """Assert every value admits at its running onset; the state after them."""
    for cells in values:
        assert state.admits(cells * _UNIT), (values, state)
        state = state.after(cells * _UNIT)
    return state


def check_defect_demonstration_the_run_cap_forces_an_eighth_onto_an_odd_sixteenth() -> None:
    """DEFECT DEMONSTRATION: gesture_spin.Currency with V.neighbour's run band (3, 3) must break a run of three
    16ths, and the only other on-grid value is the 8th -- laid at 3/16, an odd 16th, which M1 refuses."""
    assert run_band("V.neighbour") == (3, 3)
    forced = 0
    for seed in range(400):
        draw = Currency(currency("V.neighbour"), _UNIT, (3, 3), random.Random(seed))
        cells = [draw.next_cells() for _ in range(4)]
        if cells[:3] == [1, 1, 1]:
            assert cells[3] == 2
            forced += 1
    assert forced > 0
    assert not admits(onset=Fraction(3, 16), value=Fraction(1, 8), metre=_FOUR)


def check_lay_values_admits_every_value_at_its_onset() -> None:
    """Over 200 seeds, every onset of the bar (either covered state), every spin figure and 1-8 notes: each laid
    value admits at its running onset, and the sum never exceeds the remaining budget."""
    for figure in _FIGURES:
        weights = currency(figure)
        for seed in range(200):
            rng = random.Random(seed)
            for start in range(16):
                state = _state(start, covered=bool(seed % 2))
                n, remaining = rng.randint(1, 8), rng.randint(0, 24)
                laid = lay_values(currency=weights, n=n, remaining=remaining, state=state, unit=_UNIT, rng=rng)
                if laid is None:
                    continue
                assert len(laid) == n and sum(laid) <= remaining
                _walk(laid, state)


def check_lay_values_has_no_run_cap() -> None:
    """V.neighbour's band caps a run at three; laying keeps its 16ths going past four when the draw says so."""
    longest = 0
    for seed in range(200):
        laid = lay_values(currency=currency("V.neighbour"), n=8, remaining=64, state=_state(0), unit=_UNIT,
                          rng=random.Random(seed))
        run = 0
        for cells in laid or []:
            run = run + 1 if cells == 1 else 0
            longest = max(longest, run)
    assert longest > run_band("V.neighbour")[1]


def check_the_restriction_is_the_mined_draw_renormalised() -> None:
    """ONE CORE: at the downbeat every value admits, and lay_values' first value is Currency's first value for the
    same seed; on an odd 16th only the 16th admits, so it is drawn every time."""
    for figure in _FIGURES:
        for seed in range(100):
            first = lay_values(currency=currency(figure), n=1, remaining=16, state=_state(0), unit=_UNIT,
                               rng=random.Random(seed))
            canon = Currency(currency(figure), _UNIT, run_band(figure), random.Random(seed)).next_cells()
            assert first == [canon]
            odd = lay_values(currency=currency(figure), n=1, remaining=16, state=_state(3), unit=_UNIT,
                             rng=random.Random(seed))
            assert odd == [1]


def check_weighted_key_is_currencys_draw() -> None:
    """IDENTITY within one run: Currency's draw over its on-grid values equals weighted_key's over on_grid's, on
    twin generators, for every figure and many seeds."""
    for figure in _FIGURES:
        weights = on_grid(currency(figure), _UNIT)
        for seed in range(100):
            draw = Currency(currency(figure), _UNIT, (99, 99), random.Random(seed))
            twin = random.Random(seed)
            for _ in range(12):
                assert draw.next_cells() == int(Fraction(1, weighted_key(weights, list(weights), twin)) / _UNIT)


def check_lay_values_sums_and_never_multiplies() -> None:
    """L028, structural: lay_values sums drawn values; no count is multiplied by a value in its body."""
    tree = ast.parse(inspect.getsource(spin_lay.lay_values))
    assert not any(isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult) for node in ast.walk(tree))


def check_a_kept_rhythm_that_seats_is_kept() -> None:
    """The head's own 8th-16th-16th, restated from the downbeat, is kept at odds that always keep."""
    kept = (Fraction(1, 8), Fraction(1, 16), Fraction(1, 16))
    laid = lay_restatement(kept=kept, odds=_ODDS, currency=currency("F.scale"), remaining=16, state=_state(0),
                           unit=_UNIT, rng=random.Random(1))
    assert laid == [2, 1, 1]


def check_a_kept_rhythm_that_would_break_the_grid_is_never_kept() -> None:
    """MUST-REJECT: from an odd 16th the kept 8th would sit off the 8th grid, so the restatement lays fresh values
    -- as many notes, each admitted -- even at odds that always keep."""
    kept = (Fraction(1, 8), Fraction(1, 16), Fraction(1, 16))
    for seed in range(200):
        laid = lay_restatement(kept=kept, odds=_ODDS, currency=currency("F.scale"), remaining=16, state=_state(1),
                               unit=_UNIT, rng=random.Random(seed))
        assert laid is not None and len(laid) == 3 and laid[0] == 1
        _walk(laid, _state(1))


def check_kept_odds_that_measure_nothing_are_refused() -> None:
    """MUST-REJECT: a restatement the census never counted (kept 0, fresh 0) is not drawable."""
    with pytest.raises(AssertionError, match="rhythm_kept"):
        lay_restatement(kept=(Fraction(1, 8),), odds={"kept": 0, "fresh": 0}, currency=currency("F.scale"),
                        remaining=16, state=_state(0), unit=_UNIT, rng=random.Random(0))


def check_hold_seats_are_beats_whose_lengthening_still_seats() -> None:
    """8th 8th 16th 16th 8th from the downbeat, a crotchet hold: only the downbeat 8th may take it. The 16th on
    beat 2 is refused (MUST-REJECT) because lengthening it pushes the last 8th onto an odd 16th; the others do not
    start on a beat. With no room in the budget, nothing is a seat."""
    values = [2, 2, 1, 1, 2]
    assert hold_seats(values=values, state=_state(0), unit=_UNIT, held=4, remaining=32) == (0,)
    assert hold_seats(values=values, state=_state(0), unit=_UNIT, held=4, remaining=sum(values)) == ()


def check_a_hold_lands_on_a_beat_or_not_at_all() -> None:
    """Over laid lines of every figure: every seat starts on a beat, and the line with the hold applied keeps
    its note count, changes one value only, and still seats from its start."""
    held = 4
    for figure in _FIGURES:
        for seed in range(150):
            rng = random.Random(seed)
            laid = lay_values(currency=currency(figure), n=rng.randint(2, 10), remaining=64, state=_state(0),
                              unit=_UNIT, rng=rng)
            assert laid is not None
            for index in hold_seats(values=laid, state=_state(0), unit=_UNIT, held=held, remaining=64):
                assert MetricState(metre=_FOUR, onset=sum(laid[:index]) * _UNIT).on_beat
                lengthened = apply_hold(values=laid, index=index, held=held)
                assert len(lengthened) == len(laid)
                assert [i for i, (a, b) in enumerate(zip(laid, lengthened)) if a != b] == [index]
                assert seats(values=[cells * _UNIT for cells in lengthened], metre=_FOUR)


def check_draw_hold_is_conditioned_on_feasibility() -> None:
    """No seat, no hold (and no draw); a held share of all places a hold on a positive-weight seat every time,
    of none never; a zero-weight seat is never drawn."""
    rng = random.Random(3)
    assert draw_hold(seats={}, odds={"held": 5, "total": 5}, rng=rng) is None
    assert draw_hold(seats={2: 0.0}, odds={"held": 5, "total": 5}, rng=rng) is None
    state = rng.getstate()
    draw_hold(seats={}, odds={"held": 5, "total": 5}, rng=rng)
    assert rng.getstate() == state
    for _ in range(200):
        assert draw_hold(seats={0: 1.0, 3: 2.0, 5: 0.0}, odds={"held": 7, "total": 7}, rng=rng) in (0, 3)
        assert draw_hold(seats={0: 1.0, 3: 2.0}, odds={"held": 0, "total": 7}, rng=rng) is None


def check_draw_hold_refuses_odds_that_are_no_count() -> None:
    """MUST-REJECT: more held than total, or no total."""
    for odds in ({"held": 3, "total": 2}, {"held": 0, "total": 0}):
        with pytest.raises(AssertionError, match="held:total"):
            draw_hold(seats={0: 1.0}, odds=odds, rng=random.Random(0))


def check_apply_hold_only_lengthens() -> None:
    """MUST-REJECT: a 'hold' that shortens or keeps the value, or points past the line."""
    assert apply_hold(values=[1, 1, 2], index=1, held=4) == [1, 4, 2]
    for index, held in ((2, 2), (2, 1), (3, 4)):
        with pytest.raises(AssertionError, match="lengthens"):
            apply_hold(values=[1, 1, 2], index=index, held=held)
