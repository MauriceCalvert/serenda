"""Checks for the instrument-mix loader (render_mix spec section 1 / test matrix
row 1). Every rejection ships a fixture it must throw on (a validator that never
fails proves nothing); the acceptance pins that the shipped BFO flute mix loads
and that fills are EXACT fractions (the byte-identity the move out of the
writer's Fraction(60, 100) constants turns on).

Since 2026-09-29 (the Philharmonia cello landing, phase B) a mix also declares the MIDI dialect
its patch speaks: a required `target:`, and a `keyswitch:` map present exactly when that target
selects articulation by keyswitch, naming every label. And since phase A (the same day) it carries
no `rest_threshold`: whether a written rest follows is the performance's fact (`NoteArticulation`), and
a key the schema does not name is refused, the retired one included."""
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
    "target": "vcsl",
    "articulation": {
        "legato": {"fill": 0.60},
        "staccato": {"fill": 0.20, "velocity_boost": 20},
    },
    "default_fill": 0.40,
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
    assert mix.fill_for("legato") == Fraction(23, 20) and mix.fill_for("tenuto") == Fraction(51, 50)
    assert build_instrument_mix(data={**_GOOD, "default_fill": 2}, name="probe").fill_for("tenuto") == 2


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


def check_rejects_a_retired_rest_threshold_key() -> None:
    """MUST-REJECT: the key retired 2026-09-29, refused by name with the fix -- the old loader accepted any
    value in (0, 1) and the render inferred a written rest from the performed gap (the ported #0487)."""
    with pytest.raises(AssertionError, match="rest_threshold` was RETIRED"):
        _build({"rest_threshold": 0.3})


def check_rejects_any_unknown_key() -> None:
    """MUST-REJECT: a key the schema does not name (a typo, a stale field) is refused, naming it; the
    loader used to ignore it silently."""
    with pytest.raises(AssertionError, match="unknown key"):
        _build({"defualt_fill": 0.5})


def check_fill_for_refuses_a_label_outside_the_set() -> None:
    """MUST-REJECT: every note carries a real label now (its record), so there is no `None` to fall back
    on; a label outside the legal set is a drift, refused."""
    mix = build_instrument_mix(data=_GOOD, name="probe")
    with pytest.raises(AssertionError, match="portato"):
        mix.fill_for("portato")
    with pytest.raises(AssertionError, match="portato"):
        mix.boost_for("portato")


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
    assert mix.boost_for("legato") == 6
    assert mix.default_fill == Fraction(72, 100)


_FULL_MAP: dict = {"legato": 84, "tenuto": 84, "non_legato": 84, "staccato": 88}


def check_keyswitch_map_builds_and_reads() -> None:
    mix = build_instrument_mix(
        data={**_GOOD, "target": "vpo_ks", "keyswitch": _FULL_MAP}, name="probe")
    assert mix.keyswitch == _FULL_MAP
    assert mix.target.name == "vpo_ks" and mix.target.artic_mode == "keyswitch"


def check_keyswitch_defaults_empty() -> None:
    # No keyswitch block -> empty map (the instrument articulates by fill only).
    mix = build_instrument_mix(data=_GOOD, name="probe")
    assert mix.keyswitch == {}


def check_rejects_keyswitch_unknown_label() -> None:
    with pytest.raises(AssertionError, match="unknown label"):
        _build({"target": "vpo_ks", "keyswitch": {**_FULL_MAP, "spiccato": 40}})   # not an ARTICULATION_LABEL


def check_rejects_keyswitch_note_out_of_range() -> None:
    with pytest.raises(AssertionError, match="a MIDI switch key"):
        _build({"target": "vpo_ks", "keyswitch": {**_FULL_MAP, "staccato": 200}})   # outside 0..127


# ---------------------------------------------------------------------------
# The dialect its patch speaks (`target:`, phase B of the Philharmonia cello landing).
# ---------------------------------------------------------------------------


def check_a_mix_without_target_is_refused() -> None:
    """MUST-REJECT: a patch always speaks a dialect, and a render that guessed it rendered a sustained
    string dead-flat (#0486, ported). The refusal names the key and the targets directory."""
    data: dict = {k: v for k, v in _GOOD.items() if k != "target"}
    with pytest.raises(AssertionError, match="`target:` is required.*data/humanisation/targets/"):
        build_instrument_mix(data=data, name="probe")
    with pytest.raises(AssertionError, match="`target:` is required"):
        _build({"target": ""})


def check_an_unknown_target_is_refused() -> None:
    with pytest.raises(AssertionError, match="not found"):
        _build({"target": "nosuch"})


def check_a_keyswitch_map_on_a_duration_target_is_refused() -> None:
    """MUST-REJECT: a patch with no switch range would SOUND the switch keys as notes."""
    with pytest.raises(AssertionError, match="selects articulation by duration"):
        _build({"target": "vcsl", "keyswitch": _FULL_MAP})


def check_a_keyswitch_target_without_a_map_is_refused() -> None:
    """MUST-REJECT: a keyswitch patch with no keys armed plays its default switch for every note."""
    with pytest.raises(AssertionError, match="selects articulation by keyswitch"):
        _build({"target": "vpo_ks"})


def check_a_partial_keyswitch_map_is_refused() -> None:
    """MUST-REJECT: a label with no key plays whichever switch latched last."""
    partial: dict = {k: v for k, v in _FULL_MAP.items() if k != "tenuto"}
    with pytest.raises(AssertionError, match="must name every label"):
        _build({"target": "vpo_ks", "keyswitch": partial})


def check_every_shipped_mix_declares_its_patch_dialect() -> None:
    """Structural, not a roster count (E008): every mix loads with a target; the mix stems are exactly
    reaper.yaml's fx_sources, one mix per patch (the render gate checks the patch itself); and every
    keyswitch mix maps all four labels onto keys of its own."""
    from common.constants import ARTICULATION_LABELS
    from mix.reaper_host import load_reaper_host
    stems: list[str] = sorted(p.stem for p in _MIX_DIR.glob("*.yaml"))
    assert stems == sorted(load_reaper_host().fx_sources), "every mix names a patch, and every patch a mix"
    for stem in stems:
        mix = load_instrument_mix(stem)
        assert (mix.target.artic_mode == "keyswitch") == bool(mix.keyswitch), stem
        assert not mix.keyswitch or set(mix.keyswitch) == ARTICULATION_LABELS, stem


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
