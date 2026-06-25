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
    effective_leap_ceiling,
    leap_veto,
    load_instrument_reach,
    multistop_reachable,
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
             "max_leap": 24,
             "reach": {"method": "span", "span": 10}},
            {"name": "left_hand", "range": [29, 65], "max_simultaneous": 3,
             "max_leap": 24,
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
             "max_leap": 12,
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
             "max_leap": 12,
             "reach": {
                 "method": "strings",
                 "strings": {"D2": 38, "G2": 43},
                 "max_position": 12,
                 "finger_reach": [0, 1, 2, 3, 4],
                 "max_gap": 1,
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


# ---------------------------------------------------------------------------
# String-reach geometry (#0075 residual): double / multi-stop reachability
# ---------------------------------------------------------------------------


def _viol_geometry():
    # The bass viol's bow actuator carries the string-stopping geometry.
    viol = load_instrument_reach(INSTRUMENTS_DIR / "viol_bass.yaml")
    bow = viol.actuators[0]
    assert bow.geometry is not None, "viol bow must carry strings geometry"
    return viol, bow.geometry


def check_viol_open_double_stop_is_reachable() -> None:
    # Two adjacent open strings (D2=38, G2=43) are a combinable pair, gap 1 —
    # the canonical viol double-stop is reachable.
    _viol, geom = _viol_geometry()
    assert multistop_reachable(pitches=(38, 43), geometry=geom)


def check_viol_three_string_chord_is_reachable() -> None:
    # The flat-bridged viol's idiomatic three-string chord across consecutive
    # combinable strings (D2 G2 C3 = 38 43 48) is reachable even though the
    # outer D2/C3 pair is neither combinable nor adjacent — the bow rolls the
    # contiguous run.
    _viol, geom = _viol_geometry()
    assert multistop_reachable(pitches=(38, 43, 48), geometry=geom)


def check_viol_unreachable_double_stop_is_rejected() -> None:
    # THE OWED FIXTURE (#0075): an unreachable double-stop on the viol. Two
    # distinct pitches (39, 41) lie inside the D2 string's band ALONE — no
    # other string reaches either — so they can only be stopped on the SAME
    # string, which the bow cannot sound as two simultaneous pitches.
    _viol, geom = _viol_geometry()
    assert not multistop_reachable(pitches=(39, 41), geometry=geom)


def check_viol_wide_non_combinable_double_stop_is_rejected() -> None:
    # A second unreachable case: D2 (38, reachable only on the lowest string)
    # against D4 (62, reachable only on the upper strings). No assignment puts
    # them on two combinable, gap-<=1 strings — the bow cannot span them.
    _viol, geom = _viol_geometry()
    assert not multistop_reachable(pitches=(38, 62), geometry=geom)


def check_viol_body_vetoes_the_unreachable_double_stop() -> None:
    # The geometry feeds through can_hold -> body_can_hold -> vertical_veto:
    # the same unreachable double-stop is vetoed at the body level.
    viol, _geom = _viol_geometry()
    assert not body_can_hold(pitches=(39, 41), reach=viol)
    veto = vertical_veto({"viol_bass": (39, 41)}, {"viol_bass": viol})
    assert veto is not None and "viol_bass" in veto, veto


def check_violin_double_stop_uses_diatonic_finger_frame() -> None:
    # The violin is unfretted (finger_reach [0,2,3,5]); two open strings
    # (G=55, D=62) are a combinable double-stop.
    violin = load_instrument_reach(INSTRUMENTS_DIR / "violin.yaml")
    geom = violin.actuators[0].geometry
    assert geom is not None
    assert multistop_reachable(pitches=(55, 62), geometry=geom)


# ---------------------------------------------------------------------------
# Per-actuator leap veto (#0075 residual): physical AND stylistic both bind
# ---------------------------------------------------------------------------


def check_effective_leap_ceiling_is_the_stricter_of_the_two() -> None:
    # playability.md §10: BOTH ceilings bind; the effective one is the min.
    assert effective_leap_ceiling(physical_max_leap=12, stylistic_max_leap=7) == 7
    assert effective_leap_ceiling(physical_max_leap=12, stylistic_max_leap=24) == 12
    assert effective_leap_ceiling(physical_max_leap=7, stylistic_max_leap=7) == 7


def check_effective_leap_ceiling_rejects_non_positive_inputs() -> None:
    with pytest.raises(AssertionError, match="physical_max_leap"):
        effective_leap_ceiling(physical_max_leap=0, stylistic_max_leap=7)
    with pytest.raises(AssertionError, match="stylistic_max_leap"):
        effective_leap_ceiling(physical_max_leap=12, stylistic_max_leap=-1)


def check_leap_within_both_ceilings_passes() -> None:
    viol = load_instrument_reach(INSTRUMENTS_DIR / "viol_bass.yaml")
    bow = viol.actuators[0]
    assert leap_veto(prev_pitch=60, pitch=64, actuator=bow, stylistic_max_leap=7) is None


def check_per_actuator_leap_breach_is_rejected() -> None:
    # THE OWED FIXTURE (#0075): a per-actuator leap breach. A 14-semitone
    # melodic leap on the viol bow exceeds the PHYSICAL ceiling (12), even
    # when the stylistic ceiling (24) would allow it — the physical limit
    # binds, so the veto fires.
    viol = load_instrument_reach(INSTRUMENTS_DIR / "viol_bass.yaml")
    bow = viol.actuators[0]
    assert bow.max_leap == 12
    reason = leap_veto(prev_pitch=60, pitch=74, actuator=bow, stylistic_max_leap=24)
    assert reason is not None and "physical" in reason, reason


def check_stylistic_leap_breach_is_rejected_even_within_physical() -> None:
    # The dual: a 10-semitone leap is within the physical ceiling (12) but
    # breaches a tender affect's stylistic ceiling (7) — stylistic binds.
    viol = load_instrument_reach(INSTRUMENTS_DIR / "viol_bass.yaml")
    bow = viol.actuators[0]
    reason = leap_veto(prev_pitch=60, pitch=70, actuator=bow, stylistic_max_leap=7)
    assert reason is not None and "stylistic" in reason, reason


# ---------------------------------------------------------------------------
# Schema validator — the new geometry / leap field shapes
# ---------------------------------------------------------------------------


def _good_viol() -> dict:
    return {
        "name": "toy_viol",
        "actuators": [
            {"name": "bow", "range": [38, 72], "max_simultaneous": 3,
             "max_leap": 12,
             "reach": {
                 "method": "strings",
                 "strings": {"D2": 38, "G2": 43, "C3": 48},
                 "max_position": 12,
                 "finger_reach": [0, 1, 2, 3, 4],
                 "combinable": [["D2", "G2"], ["G2", "C3"]],
                 "max_gap": 1,
             }},
        ],
    }


def check_validator_accepts_a_well_formed_viol() -> None:
    validate_instrument_data(data=_good_viol(), source="toy")


def check_validator_rejects_missing_max_leap() -> None:
    bad = _good_viol()
    del bad["actuators"][0]["max_leap"]
    with pytest.raises(AssertionError, match="max_leap"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_non_positive_max_leap() -> None:
    bad = _good_viol()
    bad["actuators"][0]["max_leap"] = 0
    with pytest.raises(AssertionError, match="max_leap"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_missing_max_position() -> None:
    bad = _good_viol()
    del bad["actuators"][0]["reach"]["max_position"]
    with pytest.raises(AssertionError, match="max_position"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_finger_reach_without_zero() -> None:
    bad = _good_viol()
    bad["actuators"][0]["reach"]["finger_reach"] = [1, 2, 3]
    with pytest.raises(AssertionError, match="finger_reach"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_non_positive_max_gap() -> None:
    bad = _good_viol()
    bad["actuators"][0]["reach"]["max_gap"] = 0
    with pytest.raises(AssertionError, match="max_gap"):
        validate_instrument_data(data=bad, source="toy")
