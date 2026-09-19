"""Must-reject fixtures for the exhibition's invariants (fingerprints W2).

"Every certified combination, each offset, exactly once, in build order" is made falsifiable on
the PLAN here: nothing repeats, nothing is left owing, nothing sits off its station. Fixtures are
hand-authored against those three sentences (E008).
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

import pytest

from common.domain import Combination, ExhibitionLedger
from common.testing.dto_builders import a_entry_spec, a_episode_spec
from planner.plan_invariants_exhibition import validate_exhibition


def _ledger() -> ExhibitionLedger:
    return ExhibitionLedger(combinations=(
        Combination(kind="exchange", offset=None, interval=8, station="panel", ordinal=0),
        Combination(kind="inversion", offset=None, interval=None,
                    station="first_arrival", ordinal=1),
        Combination(kind="mirror_stretto", offset=Fraction(1, 4), interval=None,
                    station="far_point_pile", ordinal=2),
        Combination(kind="stretto", offset=Fraction(3, 16), interval=None,
                    station="peroration", ordinal=3),
    ))


def _entry(*, bar: int, cause: str, treatment: str = "statement",
           combination: int | None = None, delay: Fraction | None = None):
    return dataclasses.replace(
        a_entry_spec(), bar=bar, cause=cause, treatment=treatment,
        combination=combination, delay=delay)


def _episode(*, start: int, interval: int | None = None):
    return dataclasses.replace(
        a_episode_spec(), start_bar=start, exchange_interval=interval,
        device="D.sequence.up")


def _placed() -> dict:
    """Every combination placed, each on its own station."""
    ledger = _ledger()
    for ordinal in (0, 1, 2, 3):
        ledger = ledger.mark(ordinal=ordinal)
    return dict(
        entries=[
            _entry(bar=5, cause="arrival", treatment="inversion", combination=1),
            _entry(bar=9, cause="pile", treatment="mirror_stretto", combination=2,
                   delay=Fraction(1, 4)),
            _entry(bar=15, cause="peroration", treatment="stretto", combination=3,
                   delay=Fraction(3, 16)),
        ],
        episodes=[_episode(start=3, interval=8)],
        ledger=ledger,
    )


def check_a_fully_placed_exhibition_passes() -> None:
    validate_exhibition(**_placed())


def check_no_ledger_is_vacuous() -> None:
    """Every non-imitative plan, and every bare test DTO, builds no exhibition."""
    validate_exhibition(entries=[], episodes=[], ledger=None)


def check_a_repeated_combination_is_refused() -> None:
    """MUST REJECT: the same (treatment, delay) twice -- the retired tension plateau's signature."""
    args = _placed()
    args["entries"] = [
        *args["entries"],
        _entry(bar=19, cause="trade", treatment="stretto", delay=Fraction(3, 16)),
    ]
    with pytest.raises(ValueError, match="repeats stretto"):
        validate_exhibition(**args)


def check_a_repeated_exchange_interval_is_refused() -> None:
    """MUST REJECT: one interval on two panels -- the retired cyclic index's signature."""
    args = _placed()
    args["episodes"] = [*args["episodes"], _episode(start=11, interval=8)]
    with pytest.raises(ValueError, match="appears twice"):
        validate_exhibition(**args)


def check_an_unplaced_combination_is_refused() -> None:
    """MUST REJECT: a certified combination the plan never exhibited."""
    args = _placed()
    args["ledger"] = _ledger().mark(ordinal=0).mark(ordinal=1)
    with pytest.raises(ValueError, match="still owes"):
        validate_exhibition(**args)


def check_the_inversion_off_an_arrival_is_refused() -> None:
    """MUST REJECT: the inversion stands on the first non-home ARRIVAL, whose constructed
    counter-line can plant the new key's root (#0368)."""
    args = _placed()
    args["entries"] = [
        _entry(bar=5, cause="trade", treatment="inversion", combination=1),
        *args["entries"][1:],
    ]
    with pytest.raises(ValueError, match="first non-home ARRIVAL"):
        validate_exhibition(**args)


def check_a_pile_combination_off_a_pile_entry_is_refused() -> None:
    """MUST REJECT: the pile's combinations sit on the pile's own entries."""
    args = _placed()
    args["entries"] = [
        args["entries"][0],
        _entry(bar=9, cause="trade", treatment="mirror_stretto", combination=2,
               delay=Fraction(1, 4)),
        args["entries"][2],
    ]
    with pytest.raises(ValueError, match="far-point pile"):
        validate_exhibition(**args)


def check_an_exchange_on_an_entry_is_refused() -> None:
    """MUST REJECT: a voice exchange rides a PANEL, never an entry."""
    args = _placed()
    args["entries"] = [*args["entries"], _entry(bar=19, cause="trade", combination=0)]
    with pytest.raises(ValueError, match="EPISODE station"):
        validate_exhibition(**args)


def check_the_first_arrival_may_also_be_the_far_point() -> None:
    """A journey without V/v (I-vi-ii-IV-I) makes the first arrival the far point. The inversion
    carries an independent counter-line, so it may open the pile and the pile's combinations fill
    entries 2..n -- the plan is lawful and must NOT be refused."""
    ledger = _ledger().mark(ordinal=0).mark(ordinal=1).mark(ordinal=2).mark(ordinal=3)
    validate_exhibition(
        entries=[
            _entry(bar=5, cause="arrival", treatment="inversion", combination=1),
            _entry(bar=6, cause="pile", treatment="mirror_stretto", combination=2,
                   delay=Fraction(1, 4)),
            _entry(bar=15, cause="peroration", treatment="stretto", combination=3,
                   delay=Fraction(3, 16)),
        ],
        episodes=[_episode(start=3, interval=8)],
        ledger=ledger,
    )
