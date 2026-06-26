"""Checks for the instrument-mix loader (render_mix spec section 1 / test matrix
row 1). Every rejection ships a fixture it must throw on (a validator that never
fails proves nothing); the acceptance pins that the shipped BFO flute mix loads
and that fills are EXACT fractions (the byte-identity the move out of the
writer's Fraction(60, 100) constants turns on)."""
from fractions import Fraction

import pytest

from mix.instrument_mix import (
    ArticFill,
    build_instrument_mix,
    load_instrument_mix,
)

_GOOD: dict = {
    "articulation": {
        "legato": {"fill": 0.60},
        "staccato": {"fill": 0.20, "velocity_boost": 20},
    },
    "default_fill": 0.40,
    "rest_threshold": 0.30,
}


def _build(overrides: dict) -> None:
    data: dict = {**_GOOD, **overrides}
    build_instrument_mix(data=data, name="probe")


def check_good_descriptor_builds() -> None:
    mix = build_instrument_mix(data=_GOOD, name="probe")
    assert mix.fill_for("legato") == Fraction(3, 5)
    assert mix.boost_for("staccato") == 20


def check_rejects_zero_fill() -> None:
    with pytest.raises(AssertionError):
        _build({"articulation": {"legato": {"fill": 0}}})


def check_rejects_fill_above_max() -> None:
    with pytest.raises(AssertionError):
        _build({"articulation": {"legato": {"fill": 2.5}}})


def check_rejects_boost_above_midi_max() -> None:
    with pytest.raises(AssertionError):
        _build({"articulation": {"staccato": {"fill": 0.2, "velocity_boost": 200}}})


def check_rejects_unknown_label() -> None:
    with pytest.raises(AssertionError):
        _build({"articulation": {"sforzando": {"fill": 0.5}}})


def check_rejects_rest_threshold_zero() -> None:
    with pytest.raises(AssertionError):
        _build({"rest_threshold": 0})


def check_rejects_rest_threshold_one() -> None:
    with pytest.raises(AssertionError):
        _build({"rest_threshold": 1})


def check_artic_fill_invariants_on_every_path() -> None:
    # The dataclass itself rejects, not only the loader (L017).
    with pytest.raises(AssertionError):
        ArticFill(fill=Fraction(0))
    with pytest.raises(AssertionError):
        ArticFill(fill=Fraction(1, 2), velocity_boost=-1)


def check_shipped_bfo_flute_mix_is_exact() -> None:
    # The BFO flute mix reproduces the writer's old _KS_* LEAD constants EXACTLY
    # (Fraction(60, 100) == 3/5, etc.) -- the byte-identity anchor for M1.
    mix = load_instrument_mix("bfo_solo_flute")
    assert mix.fill_for("legato") == Fraction(60, 100)
    assert mix.fill_for("staccato") == Fraction(20, 100)
    assert mix.boost_for("staccato") == 20
    # tenuto / non_legato take the 0.40 detach default (no separate entry today).
    assert mix.fill_for("tenuto") == Fraction(40, 100)
    assert mix.fill_for("non_legato") == Fraction(40, 100)
    assert mix.fill_for(None) == Fraction(40, 100)
    assert mix.boost_for("legato") == 0
    assert mix.rest_threshold == Fraction(3, 10)
