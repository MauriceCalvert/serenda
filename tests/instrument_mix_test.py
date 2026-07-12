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


def check_shipped_flute_mix_is_exact() -> None:
    # The concert-flute mix's ear-tuned values (operator 2026-07-12: more tongue
    # attack, longer notes, legato connects). A regression guard on the shipped
    # articulation -- retune the YAML and this assertion together.
    mix = load_instrument_mix("flute_concert")
    assert mix.fill_for("legato") == Fraction(92, 100)
    assert mix.fill_for("non_legato") == Fraction(72, 100)
    assert mix.fill_for("tenuto") == Fraction(96, 100)
    assert mix.fill_for("staccato") == Fraction(34, 100)
    assert mix.boost_for("non_legato") == 10
    assert mix.boost_for("staccato") == 16
    # the unlabelled note takes the default fill.
    assert mix.fill_for(None) == Fraction(72, 100)
    assert mix.boost_for("legato") == 6
    assert mix.rest_threshold == Fraction(3, 10)


def check_keyswitch_map_builds_and_reads() -> None:
    mix = build_instrument_mix(
        data={**_GOOD, "keyswitch": {"legato": 84, "staccato": 88}}, name="probe")
    assert mix.keyswitch == {"legato": 84, "staccato": 88}


def check_keyswitch_defaults_empty() -> None:
    # No keyswitch block -> empty map (the instrument articulates by fill only).
    mix = build_instrument_mix(data=_GOOD, name="probe")
    assert mix.keyswitch == {}


def check_rejects_keyswitch_unknown_label() -> None:
    with pytest.raises(AssertionError):
        _build({"keyswitch": {"spiccato": 40}})   # not an ARTICULATION_LABEL


def check_rejects_keyswitch_note_out_of_range() -> None:
    with pytest.raises(AssertionError):
        _build({"keyswitch": {"staccato": 200}})   # outside 0..127
