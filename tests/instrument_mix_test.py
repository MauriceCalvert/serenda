"""Checks for the instrument-mix loader (render_mix spec section 1 / test matrix
row 1). Every rejection ships a fixture it must throw on (a validator that never
fails proves nothing); the acceptance pins that the shipped BFO flute mix loads
and that fills are EXACT fractions (the byte-identity the move out of the
writer's Fraction(60, 100) constants turns on)."""
from fractions import Fraction
from pathlib import Path

import pytest

from mix.instrument_mix import (
    ArticFill,
    build_instrument_mix,
    load_instrument_mix,
)

_MIX_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "humanisation" / "mix"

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


def check_rejects_a_label_or_default_fill_above_two() -> None:
    # FALSIFIABLE: above MAX_FILL (2) a fill is an authoring slip, on every fill the loader reads.
    with pytest.raises(AssertionError, match="authoring slip"):
        _build({"articulation": {"legato": {"fill": 2.01}}})
    with pytest.raises(AssertionError, match="authoring slip"):
        _build({"default_fill": 2.01})


def check_accepts_a_connection_fill_above_one() -> None:
    # The hold (cap lifted 2026-09-17, #0469): 1.02 and 1.15 connect into the next note,
    # as the sustained consorts and the harp did before #0382; 2 is the ceiling itself.
    mix = build_instrument_mix(
        data={**_GOOD, "articulation": {"legato": {"fill": 1.15}}, "default_fill": 1.02},
        name="probe")
    assert mix.fill_for("legato") == Fraction(23, 20) and mix.fill_for(None) == Fraction(51, 50)
    assert build_instrument_mix(data={**_GOOD, "default_fill": 2}, name="probe").fill_for(None) == 2


def check_every_shipped_mix_loads() -> None:
    # Every data/humanisation/mix descriptor passes the loader -- the fill ceiling
    # included. Falsifiable: set data/humanisation/mix/harp.yaml legato back to 1.15.
    stems: list[str] = sorted(p.stem for p in _MIX_DIR.glob("*.yaml"))
    assert stems, f"no instrument mixes found under {_MIX_DIR}"
    for stem in stems:
        load_instrument_mix(stem)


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
    with pytest.raises(AssertionError, match="authoring slip"):
        ArticFill(fill=Fraction(201, 100))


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


# ---------------------------------------------------------------------------
# The ring of the string the bow leaves (`string_ring`, spec section 1).
# ---------------------------------------------------------------------------


def check_rejects_a_string_ring_that_rings_nothing() -> None:
    # FALSIFIABLE: a ring sounds INTO the next note by definition. At or below 1 the note
    # stops at the next onset, so the key is a mis-authored fill, not a ring.
    with pytest.raises(AssertionError, match="rings nothing"):
        build_instrument_mix(data={**_GOOD, "string_ring": 0.9}, name="cello")
    with pytest.raises(AssertionError, match="rings nothing"):
        build_instrument_mix(data={**_GOOD, "string_ring": 1}, name="cello")


def check_rejects_a_string_ring_on_an_instrument_with_no_strings() -> None:
    # FALSIFIABLE: the pairs that cross are read from the instrument's own string set, so a
    # ring on a stem that names no such instrument would silently ring nothing -- whether the
    # stem has no instrument file at all, or its instrument declares no string set.
    with pytest.raises(AssertionError, match="no instrument file"):
        build_instrument_mix(data={**_GOOD, "string_ring": 1.5}, name="probe")
    with pytest.raises(AssertionError, match="declares 0 actuator"):
        build_instrument_mix(data={**_GOOD, "string_ring": 1.5}, name="flute_concert")


def check_a_bowed_mix_rings_only_across_a_crossing() -> None:
    mix = build_instrument_mix(data={**_GOOD, "string_ring": 1.5}, name="cello")
    assert mix.string_ring is not None and mix.string_ring.fill == Fraction(3, 2)
    label: Fraction = mix.fill_for("legato")
    # F3 -> C4 crosses UP (the D string rings under the A string); the step F3 -> G3 stays on
    # one string, and C4 -> F3 crosses DOWN -- neither rings.
    assert mix.string_ring.fill_into(first=53, second=60, otherwise=label) == Fraction(3, 2)
    assert mix.string_ring.fill_into(first=53, second=55, otherwise=label) == label
    assert mix.string_ring.fill_into(first=60, second=53, otherwise=label) == label
    assert build_instrument_mix(data=_GOOD, name="probe").string_ring is None
