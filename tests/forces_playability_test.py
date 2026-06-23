"""#0075 (Phase 2b) — the Forces-conditioned playability seam.

The vertical veto (keyboard two-hands / span, monophonic polyphony) and
the falsifiable instrument-schema validator. The veto is inert in the live
engine today (one monophonic line per voice), so its proof is the fixtures
it rejects, per the CLAUDE.md testing rule.
"""

import pytest

from common.constants import INSTRUMENTS_DIR
from forces.playability import (
    InstrumentReach,
    body_can_hold,
    load_instrument_reach,
    reach_for_bodies,
    validate_instrument_data,
    vertical_veto,
)


# ---------------------------------------------------------------------------
# Schema validator
# ---------------------------------------------------------------------------


def check_every_shipped_instrument_validates() -> None:
    # The whole authored library must pass its own schema (it was written
    # unchecked — playability.md §10).
    files = sorted(INSTRUMENTS_DIR.glob("*.yaml"))
    assert len(files) >= 10, files
    for path in files:
        reach = load_instrument_reach(path)
        assert reach.actuators, path


def _good_keyboard() -> dict:
    return {
        "name": "toy_keyboard",
        "actuators": [
            {"name": "right_hand", "range": [53, 89], "max_simultaneous": 3,
             "reach": {"method": "span", "span": 10}},
            {"name": "left_hand", "range": [29, 65], "max_simultaneous": 3,
             "reach": {"method": "span", "span": 10}},
        ],
    }


def check_validator_accepts_a_well_formed_file() -> None:
    validate_instrument_data(data=_good_keyboard(), source="toy")


def check_validator_rejects_missing_range() -> None:
    bad = _good_keyboard()
    del bad["actuators"][0]["range"]
    with pytest.raises(AssertionError, match="range"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_span_method_without_span() -> None:
    bad = _good_keyboard()
    del bad["actuators"][0]["reach"]["span"]
    with pytest.raises(AssertionError, match="span"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_monophonic_claiming_polyphony() -> None:
    bad = {
        "name": "toy_recorder",
        "actuators": [
            {"name": "breath", "range": [65, 88], "max_simultaneous": 2,
             "reach": {"method": "monophonic"}},
        ],
    }
    with pytest.raises(AssertionError, match="monophonic"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_combinable_naming_unknown_string() -> None:
    bad = {
        "name": "toy_viol",
        "actuators": [
            {"name": "bow", "range": [38, 72], "max_simultaneous": 3,
             "reach": {
                 "method": "strings",
                 "strings": {"D2": 38, "G2": 43},
                 "combinable": [["D2", "C3"]],  # C3 is not in the map
             }},
        ],
    }
    with pytest.raises(AssertionError, match="combinable"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_duplicate_actuator_name() -> None:
    bad = _good_keyboard()
    bad["actuators"][1]["name"] = "right_hand"
    with pytest.raises(AssertionError, match="duplicate"):
        validate_instrument_data(data=bad, source="toy")


# ---------------------------------------------------------------------------
# The vertical veto
# ---------------------------------------------------------------------------


def _harpsichord() -> InstrumentReach:
    return load_instrument_reach(INSTRUMENTS_DIR / "harpsichord.yaml")


def check_keyboard_two_note_vertical_splits_across_hands() -> None:
    # 60 and 80: left hand takes 60, right hand 80 — playable.
    kb = _harpsichord()
    assert body_can_hold(pitches=(60, 80), reach=kb)
    assert vertical_veto({"harpsichord": (60, 80)}, {"harpsichord": kb}) is None


def check_keyboard_wide_chord_no_two_hands_can_hold_is_vetoed() -> None:
    # Four notes all above the left hand's ceiling (65), spanning 18
    # semitones — one hand cannot span them (span 10) and the left hand
    # cannot reach them at all. The simultaneity no two hands can hold.
    kb = _harpsichord()
    assert not body_can_hold(pitches=(68, 74, 80, 86), reach=kb)
    veto = vertical_veto({"harpsichord": (68, 74, 80, 86)}, {"harpsichord": kb})
    assert veto is not None and "harpsichord" in veto, veto


def check_chord_on_a_monophonic_recorder_is_vetoed() -> None:
    rec = load_instrument_reach(INSTRUMENTS_DIR / "recorder_alto.yaml")
    assert not body_can_hold(pitches=(70, 74), reach=rec)
    veto = vertical_veto({"recorder_alto": (70, 74)}, {"recorder_alto": rec})
    assert veto is not None, veto


def check_consort_one_note_per_body_is_vacuously_playable() -> None:
    # Each consort voice rides its own monophonic body and sounds one note —
    # the veto is vacuous, exactly as the plan says for a consort.
    bodies = frozenset({"recorder_alto", "recorder_tenor", "recorder_bass"})
    reach = reach_for_bodies(bodies)
    vertical = {
        "recorder_alto": (84,),
        "recorder_tenor": (72,),
        "recorder_bass": (60,),
    }
    assert vertical_veto(vertical, reach) is None


def check_reach_for_bodies_resolves_keyboard_body_to_its_file() -> None:
    # The body name is the file stem: "harpsichord" -> harpsichord.yaml,
    # with both hands.
    reach = reach_for_bodies(frozenset({"harpsichord"}))
    assert set(reach) == {"harpsichord"}
    assert len(reach["harpsichord"].actuators) == 2
