"""Checks for RenderTarget loading/validation (perf-render spec 2, test row 1).

The shipped descriptors load with the right fields (acceptance), and
build_target rejects each spec-5 row-1 fixture: unknown dynamic_mode, cc mode
without dynamic_cc, a CC out of 0..127, a velocity-mode descriptor carrying a CC --
and, since 2026-09-29, ANY articulation map: switch keys are the patch's, declared by
its instrument mix, never by the target (the retired `vpo` descriptor is gone too).
A validator that has never failed proves nothing -- every rejection ships its
fixture (CLAUDE.md Testing)."""
import subprocess
import sys

import pytest

from humanisation.target import RenderTarget, VoiceCurves
from humanisation.target_loader import build_target, load_target


# ---------------------------------------------------------------------------
# Acceptance: the three shipped descriptors load as specced (spec 2.2).
# ---------------------------------------------------------------------------


def check_ships_pianoteq_harpsichord() -> None:
    t: RenderTarget = load_target("pianoteq_harpsichord")
    assert t.dynamic_mode == "velocity"
    assert t.dynamic_cc is None and t.expression_cc is None
    assert t.artic_mode == "duration"
    assert t.chord_roll_ms == 12.0 and t.chord_roll_up is True


def check_ships_sine_baroque() -> None:
    t: RenderTarget = load_target("sine_baroque")
    assert t.dynamic_mode == "cc"
    assert t.dynamic_cc == 1 and t.expression_cc == 11
    assert t.artic_mode == "keyswitch"
    assert t.vibrato_cc == 21


def check_ships_berlin_free_orchestra() -> None:
    t: RenderTarget = load_target("berlin_free_orchestra")
    assert t.dynamic_mode == "cc"
    assert t.dynamic_cc == 1 and t.expression_cc == 11
    assert t.artic_mode == "keyswitch"


def check_ships_gm_soundfont() -> None:
    t: RenderTarget = load_target("gm_soundfont")
    assert t.dynamic_mode == "cc"
    assert t.dynamic_cc == 11 and t.expression_cc is None
    assert t.artic_mode == "duration"


def check_defaults_for_minimal_descriptor() -> None:
    t: RenderTarget = build_target(
        data={"dynamic": {"mode": "velocity"}}, name="bare")
    assert t.chord_roll_ms == 0.0          # missing chord_roll -> disabled
    assert t.chord_roll_up is True         # default direction
    assert t.artic_mode == "duration"      # missing articulation -> duration
    assert t.cc_resolution_per_whole == 16  # documented default


# ---------------------------------------------------------------------------
# Rejection fixtures (spec 5 row 1).
# ---------------------------------------------------------------------------


def check_rejects_unknown_dynamic_mode() -> None:
    with pytest.raises(AssertionError):
        build_target(data={"dynamic": {"mode": "midi2"}}, name="bad_mode")


def check_rejects_cc_mode_without_dynamic_cc() -> None:
    with pytest.raises(AssertionError):
        build_target(data={"dynamic": {"mode": "cc"}}, name="bad_cc")


def check_rejects_cc_out_of_range() -> None:
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "cc", "dynamic_cc": 128}},
            name="bad_range",
        )


def check_an_articulation_map_is_refused() -> None:
    """MUST-REJECT: a target carries no switch keys -- each patch places its own to clear its compass,
    so one map on a target armed a violin's keys on a cello. The refusal names the mix file that owns
    them. Both articulation modes refuse it."""
    for mode in ("keyswitch", "duration"):
        with pytest.raises(AssertionError, match="data/humanisation/mix/<stem>.yaml `keyswitch:`"):
            build_target(
                data={"dynamic": {"mode": "cc", "dynamic_cc": 1},
                      "articulation": {"mode": mode, "map": {"staccato": 40}}},
                name="mapped")
    assert build_target(data={"articulation": {"mode": "keyswitch"}}, name="bare_ks").artic_mode == "keyswitch"


def check_the_retired_vpo_target_is_gone() -> None:
    """MUST-REJECT: `vpo` (the no-switch twin of vpo_ks) was deleted with --target: nothing can name it."""
    with pytest.raises(AssertionError, match="not found"):
        load_target("vpo")


def check_rejects_velocity_mode_carrying_a_cc() -> None:
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "velocity", "dynamic_cc": 1}},
            name="bad_velocity_cc",
        )


def check_rejects_velocity_mode_carrying_an_expression_cc() -> None:
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "velocity", "expression_cc": 11}},
            name="bad_velocity_expr",
        )


def check_ships_vpo_ks_pins_attack_velocity() -> None:
    t: RenderTarget = load_target("vpo_ks")
    assert t.dynamic_mode == "cc" and t.dynamic_cc == 1
    assert t.artic_mode == "keyswitch"
    assert t.attack_velocity == 74   # CC1 owns loudness; velocity is a fixed attack


def check_ships_philharmonia() -> None:
    """The Philharmonia cello's dialect: loudness crossfades on CC1, two bows on switch keys (the keys
    are its mix's), and a pinned attack that selects nothing on a patch with amp_veltrack=0."""
    t: RenderTarget = load_target("philharmonia")
    assert (t.dynamic_mode, t.dynamic_cc, t.artic_mode, t.attack_velocity) == ("cc", 1, "keyswitch", 74)


def check_ships_vcsl() -> None:
    """Every VCSL patch (keyboards, harp, recorders): velocity is the dynamic, length the articulation."""
    t: RenderTarget = load_target("vcsl")
    assert (t.dynamic_mode, t.dynamic_cc, t.artic_mode, t.attack_velocity) == ("velocity", None, "duration", None)
    assert t.chord_roll_ms == 0.0


def check_accepts_cc_mode_attack_velocity() -> None:
    t: RenderTarget = build_target(
        data={"dynamic": {"mode": "cc", "dynamic_cc": 1, "attack_velocity": 70}},
        name="cc_pinned")
    assert t.attack_velocity == 70


def check_rejects_velocity_mode_with_attack_velocity() -> None:
    # velocity IS the dynamic in velocity mode, so it cannot also be pinned.
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "velocity", "attack_velocity": 74}},
            name="bad_velocity_pin",
        )


def check_rejects_attack_velocity_out_of_range() -> None:
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "cc", "dynamic_cc": 1,
                              "attack_velocity": 200}},
            name="bad_attack_vel",
        )


def check_rejects_negative_chord_roll_ms() -> None:
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "velocity"},
                  "chord_roll": {"ms_per_note": -5}},
            name="bad_roll",
        )


def check_rejects_cc_resolution_below_one() -> None:
    with pytest.raises(AssertionError):
        build_target(
            data={"dynamic": {"mode": "velocity"},
                  "cc_resolution_per_whole": 0},
            name="bad_res",
        )


def check_voice_curves_defaults_are_empty() -> None:
    vc: VoiceCurves = VoiceCurves()
    assert vc.dynamic is None
    assert vc.vibrato is None
    assert vc.articulation == {}


def check_rejects_attack_velocity_at_the_arm_velocity() -> None:
    """MUST-REJECT: a pinned attack is written on EVERY played note-on, so a pin at 1 -- the
    keyswitch arm's reserved velocity -- would make every note read back as an arm. HOLD: 2, the
    softest played velocity, is accepted."""
    with pytest.raises(AssertionError, match="keyswitch arm"):
        build_target(
            data={"dynamic": {"mode": "cc", "dynamic_cc": 1, "attack_velocity": 1}},
            name="arm_pin",
        )
    assert build_target(
        data={"dynamic": {"mode": "cc", "dynamic_cc": 1, "attack_velocity": 2}},
        name="softest_pin",
    ).attack_velocity == 2


def check_the_loader_imports_first_in_a_fresh_interpreter() -> None:
    """MUST-REJECT (the old cycle): `humanisation.target` used to re-import its loader at its foot while
    the loader imported the target, so importing the LOADER first -- as `mix.instrument_mix` must, to
    load each mix's target -- met a partially initialised module. Each import runs first in a clean
    interpreter, where the order is real."""
    for module in ("humanisation.target_loader", "mix.instrument_mix", "humanisation.target"):
        proc = subprocess.run([sys.executable, "-c", f"import {module}"], capture_output=True, text=True)
        assert proc.returncode == 0, f"importing {module} first fails: {proc.stderr[-400:]}"
