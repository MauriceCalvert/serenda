"""#0075 (Phase 2b) -- the Instrumentation-conditioned playability seam.

The vertical veto (keyboard two-hands / span, monophonic polyphony) and
the falsifiable instrument-schema validator. The veto is inert in the live
engine today (one monophonic line per voice), so its proof is the fixtures
it rejects, per the CLAUDE.md testing rule.
"""

from pathlib import Path

import pytest
import yaml

from common.constants import INSTRUMENTS_DIR
from common.domain import Instrument
from playability.playability import (
    InstrumentReach,
    body_can_hold,
    harmonic_veto,
    load_instrument_data,
    load_instrument_reach,
    multistop_reachable,
    natural_harmonics,
    validate_instrument_data,
)


# ---------------------------------------------------------------------------
# Schema validator
# ---------------------------------------------------------------------------


def check_every_shipped_instrument_validates() -> None:
    # The whole authored library must pass its own schema (it was written
    # unchecked -- playability.md S10).
    files = sorted(INSTRUMENTS_DIR.glob("*.yaml"))
    assert len(files) >= 10, files
    for path in files:
        reach = load_instrument_reach(path)
        assert reach.actuators, path


# ---------------------------------------------------------------------------
# The Baroque instrument library -- inventory and per-family shape
# ---------------------------------------------------------------------------
# The Instrumentation-axis registry is the Baroque collection. These checks are
# falsifiable on the library itself: a deleted file fails the inventory (a
# missing file silently narrows what a genre can score), and a member
# authored in the wrong physical shape -- a wind given polyphony, a viol given
# 4 strings, a plucked harp made monophonic -- fails its family check.

_BOWED_VIOLIN_FAMILY = ("violin", "viola", "cello")  # curved bridge: double stops
_VIOL_CONSORT = ("viol_treble", "viol_tenor", "viol_bass", "violone")  # flat, fretted
_MONOPHONIC_WINDS = (
    "recorder_soprano", "recorder_alto",
    "recorder_tenor", "recorder_bass", "recorder_great_bass",
    "flute_concert", "oboe",
    "bassoon",
    "trumpet_natural", "horn_natural",
)
_PLUCKED = ("harp",)  # a plucked polyphonic span unit
_KEYBOARDS = ("harpsichord", "organ", "clavichord", "piano")  # two-hand span


def _reach(stem: str) -> InstrumentReach:
    return load_instrument_reach(INSTRUMENTS_DIR / f"{stem}.yaml")


def check_full_baroque_library_is_present() -> None:
    expected = set(
        _BOWED_VIOLIN_FAMILY + _VIOL_CONSORT + _MONOPHONIC_WINDS
        + _PLUCKED + _KEYBOARDS
    )
    on_disk = {p.stem for p in INSTRUMENTS_DIR.glob("*.yaml")}
    missing = expected - on_disk
    assert not missing, f"instrument library missing files: {sorted(missing)}"


def check_the_great_bass_recorder_steps_an_octave_under_the_tenor() -> None:
    """R4's bass floor (nvoice_parts.md S10.6 item 6): the great bass in C bottoms at C3 = 48, inside Bob's 43-50,
    its compass the tenor's an octave down. Falsifiable: the bass recorder's F3 = 53 floor fails it."""
    great, tenor = _reach("recorder_great_bass").actuators[0], _reach("recorder_tenor").actuators[0]
    assert (great.lo, great.hi) == (48, 71) and (great.lo + 12, great.hi + 12) == (tenor.lo, tenor.hi)


def check_monophonic_winds_are_single_breath_monophonic() -> None:
    for stem in _MONOPHONIC_WINDS:
        reach = _reach(stem)
        assert len(reach.actuators) == 1, stem
        act = reach.actuators[0]
        assert act.method == "monophonic", f"{stem}: {act.method}"
        assert act.max_simultaneous == 1, stem
        # A monophonic body cannot hold a chord -- the veto is its proof.
        assert not body_can_hold(pitches=(act.lo, act.lo + 7), reach=reach), stem


def check_violin_family_is_curved_bridge_double_stops_only() -> None:
    for stem in _BOWED_VIOLIN_FAMILY:
        act = _reach(stem).actuators[0]
        assert act.method == "strings", stem
        assert act.max_simultaneous == 2, f"{stem}: a curved bridge bows double-stops"


def check_viol_consort_is_flat_bridge_fretted_six_string() -> None:
    for stem in _VIOL_CONSORT:
        act = _reach(stem).actuators[0]
        assert act.method == "strings" and act.geometry is not None, stem
        assert len(act.geometry.strings) == 6, f"{stem}: a viol has 6 strings"
        # Fretted: the chromatic finger frame includes the consecutive frets,
        # unlike the violin family's diatonic [0, 2, 3, 5].
        assert set(act.geometry.finger_reach) >= {0, 1, 2, 3, 4}, stem


def check_plucked_is_a_polyphonic_span_unit() -> None:
    for stem in _PLUCKED:
        reach = _reach(stem)
        assert len(reach.actuators) == 1, stem
        act = reach.actuators[0]
        assert act.method == "span" and act.span is not None, stem
        assert act.max_simultaneous >= 3, f"{stem}: a plucked chord is polyphonic"


def check_keyboards_are_two_span_hands() -> None:
    for stem in _KEYBOARDS:
        reach = _reach(stem)
        assert len(reach.actuators) == 2, f"{stem}: a keyboard is two hands"
        assert all(a.method == "span" for a in reach.actuators), stem


def _good_keyboard() -> dict:
    return {
        "name": "toy_keyboard", "label": "toy keyboard", "gm_program": 6,
        "actuators": [
            {"name": "right_hand", "range": [53, 89], "max_simultaneous": 3,
             "reach": {"method": "span", "span": 10}},
            {"name": "left_hand", "range": [29, 65], "max_simultaneous": 3,
             "reach": {"method": "span", "span": 10}},
        ],
    }


def check_validator_accepts_a_well_formed_file() -> None:
    validate_instrument_data(data=_good_keyboard(), source="toy")


@pytest.mark.parametrize("key", ["label", "gm_program"])
def check_validator_refuses_a_file_without_a_required_key(key: str) -> None:
    """REJECT (K1, nvoice_parts.md S8.3, S9.3): `label` (the FORMATION line's words) and `gm_program` are
    required; a fallback to the stem or to the harpsichord's program is forbidden (L021)."""
    bad = _good_keyboard()
    del bad[key]
    with pytest.raises(AssertionError, match=key):
        validate_instrument_data(data=bad, source="toy")


def check_the_loader_refuses_a_name_that_is_not_the_file_stem(tmp_path: Path) -> None:
    """REJECT: an instrument file's `name` is its stem (piano.yaml once said `keyboard`)."""
    path = tmp_path / "toy_piano.yaml"
    path.write_text(yaml.safe_dump(_good_keyboard()), encoding="utf-8")
    with pytest.raises(AssertionError, match="must be the file stem"):
        load_instrument_data(path)


def check_every_shipped_instrument_names_its_label_and_program() -> None:
    for path in sorted(INSTRUMENTS_DIR.glob("*.yaml")):
        data = load_instrument_data(path)
        assert data["label"].strip() and isinstance(data["gm_program"], int), path.stem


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
        "name": "toy_recorder", "label": "toy recorder", "gm_program": 6,
        "actuators": [
            {"name": "breath", "range": [65, 88], "max_simultaneous": 2,
             "reach": {"method": "monophonic"}},
        ],
    }
    with pytest.raises(AssertionError, match="monophonic"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_combinable_naming_unknown_string() -> None:
    bad = {
        "name": "toy_viol", "label": "toy viol", "gm_program": 6,
        "actuators": [
            {"name": "bow", "range": [38, 72], "max_simultaneous": 3,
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


def _good_wind() -> dict:
    """A well-formed breathing (wind) instrument -- one monophonic actuator
    declaring requires_rest + a fraction-string breath_unit."""
    return {
        "name": "toy_wind", "label": "toy wind", "gm_program": 6,
        "actuators": [
            {"name": "breath", "range": [65, 88], "max_simultaneous": 1,
             "requires_rest": True, "breath_unit": "2",
             "reach": {"method": "monophonic"}},
        ],
    }


def check_validator_accepts_a_breathing_wind() -> None:
    validate_instrument_data(data=_good_wind(), source="toy")
    # A '3/2' breath is equally well-formed (the brass value).
    ok = _good_wind()
    ok["actuators"][0]["breath_unit"] = "3/2"
    validate_instrument_data(data=ok, source="toy")


def check_validator_rejects_requires_rest_without_breath_unit() -> None:
    bad = _good_wind()
    del bad["actuators"][0]["breath_unit"]
    with pytest.raises(AssertionError, match="breath_unit"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_breath_unit_without_requires_rest() -> None:
    # A keyboard/string body must not carry a breath_unit -- breath belongs
    # only to a breathing instrument.
    bad = _good_keyboard()
    bad["actuators"][0]["breath_unit"] = "2"
    with pytest.raises(AssertionError, match="requires_rest"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_malformed_breath_unit() -> None:
    for bogus in ("0", "-1", "2/0", "abc", 2):
        bad = _good_wind()
        bad["actuators"][0]["breath_unit"] = bogus
        with pytest.raises(AssertionError, match="breath_unit"):
            validate_instrument_data(data=bad, source="toy")


# ---------------------------------------------------------------------------
# The vertical veto
# ---------------------------------------------------------------------------


def _harpsichord() -> InstrumentReach:
    return load_instrument_reach(INSTRUMENTS_DIR / "harpsichord.yaml")


def check_keyboard_two_note_vertical_splits_across_hands() -> None:
    # 60 and 80: left hand takes 60, right hand 80 -- playable.
    kb = _harpsichord()
    assert body_can_hold(pitches=(60, 80), reach=kb)


def check_keyboard_wide_chord_no_two_hands_can_hold_is_vetoed() -> None:
    # Four notes all above the left hand's ceiling (65), spanning 18
    # semitones -- one hand cannot span them (span 12) and the left hand
    # cannot reach them at all. The simultaneity no two hands can hold.
    kb = _harpsichord()
    assert not body_can_hold(pitches=(68, 74, 80, 86), reach=kb)


def check_chord_on_a_monophonic_recorder_is_vetoed() -> None:
    rec = load_instrument_reach(INSTRUMENTS_DIR / "recorder_alto.yaml")
    assert not body_can_hold(pitches=(70, 74), reach=rec)


def check_one_note_on_a_monophonic_body_is_holdable() -> None:
    # A single note is trivially holdable: the range gate owns whether it is in compass.
    rec = load_instrument_reach(INSTRUMENTS_DIR / "recorder_alto.yaml")
    assert body_can_hold(pitches=(84,), reach=rec)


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
    # Two adjacent open strings (D2=38, G2=43) are a combinable pair, gap 1 --
    # the canonical viol double-stop is reachable.
    _viol, geom = _viol_geometry()
    assert multistop_reachable(pitches=(38, 43), geometry=geom)


def check_viol_three_string_chord_is_reachable() -> None:
    # The flat-bridged viol's idiomatic three-string chord across consecutive
    # combinable strings (D2 G2 C3 = 38 43 48) is reachable even though the
    # outer D2/C3 pair is neither combinable nor adjacent -- the bow rolls the
    # contiguous run.
    _viol, geom = _viol_geometry()
    assert multistop_reachable(pitches=(38, 43, 48), geometry=geom)


def check_viol_unreachable_double_stop_is_rejected() -> None:
    # THE OWED FIXTURE (#0075): an unreachable double-stop on the viol. Two
    # distinct pitches (39, 41) lie inside the D2 string's band ALONE -- no
    # other string reaches either -- so they can only be stopped on the SAME
    # string, which the bow cannot sound as two simultaneous pitches.
    _viol, geom = _viol_geometry()
    assert not multistop_reachable(pitches=(39, 41), geometry=geom)


def check_viol_wide_non_combinable_double_stop_is_rejected() -> None:
    # A second unreachable case: D2 (38, reachable only on the lowest string)
    # against D4 (62, reachable only on the upper strings). No assignment puts
    # them on two combinable, gap-<=1 strings -- the bow cannot span them.
    _viol, geom = _viol_geometry()
    assert not multistop_reachable(pitches=(38, 62), geometry=geom)


def check_viol_body_vetoes_the_unreachable_double_stop() -> None:
    # The geometry feeds through can_hold -> body_can_hold:
    # the same unreachable double-stop is refused at the body level.
    viol, _geom = _viol_geometry()
    assert not body_can_hold(pitches=(39, 41), reach=viol)


def check_violin_double_stop_uses_diatonic_finger_frame() -> None:
    # The violin is unfretted (finger_reach [0,2,3,5]); two open strings
    # (G=55, D=62) are a combinable double-stop.
    violin = load_instrument_reach(INSTRUMENTS_DIR / "violin.yaml")
    geom = violin.actuators[0].geometry
    assert geom is not None
    assert multistop_reachable(pitches=(55, 62), geometry=geom)


# ---------------------------------------------------------------------------
# Schema validator -- the geometry field shapes
# ---------------------------------------------------------------------------


def _good_viol() -> dict:
    return {
        "name": "toy_viol", "label": "toy viol", "gm_program": 6,
        "actuators": [
            {"name": "bow", "range": [38, 72], "max_simultaneous": 3,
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


# ---------------------------------------------------------------------------
# Natural-brass harmonic-series lock (#0106)
# ---------------------------------------------------------------------------


def check_natural_harmonics_are_the_partials_within_range() -> None:
    # The 8' D trumpet (fundamental D2 = 38) within [62, 86] is partials 4-16:
    # D4(62) F#4(66) A4(69) C5(72) D5(74) E5(76) F#5(78) G#5(80) A5(81) Bb5(82)
    # C6(84) C#6(85) D6(86) -- gapped (the non-harmonic chromatic notes absent).
    harm = natural_harmonics(fundamental=38, lo=62, hi=86)
    assert harm == frozenset({62, 66, 69, 72, 74, 76, 78, 80, 81, 82, 84, 85, 86})
    # The lipped scale degrees (G5=79, B5=83) are NOT natural partials.
    assert 79 not in harm and 83 not in harm
    # And the chromatic neighbours of D4 are absent -- it is not a compass.
    assert 63 not in harm and 64 not in harm and 65 not in harm


def check_natural_harmonics_densen_for_a_lower_fundamental() -> None:
    # The horn's longer tube (fundamental D1 = 26) crowds the partials, so its
    # reachable set in the same top octave is strictly richer than the trumpet's.
    horn = natural_harmonics(fundamental=26, lo=74, hi=86)
    trumpet = natural_harmonics(fundamental=38, lo=74, hi=86)
    assert trumpet < horn, (horn, trumpet)


def check_shipped_natural_brass_carry_the_harmonic_lock() -> None:
    for stem in ("trumpet_natural", "horn_natural"):
        act = load_instrument_reach(INSTRUMENTS_DIR / f"{stem}.yaml").actuators[0]
        assert act.harmonics is not None and act.harmonics, stem
        # Every chromatic instrument leaves it None (the common case).
    flute = load_instrument_reach(INSTRUMENTS_DIR / "flute_concert.yaml").actuators[0]
    assert flute.harmonics is None


def check_harmonic_veto_passes_a_partial_and_blocks_an_off_series_pitch() -> None:
    trumpet = load_instrument_reach(INSTRUMENTS_DIR / "trumpet_natural.yaml").actuators[0]
    assert harmonic_veto(pitch=72, actuator=trumpet) is None   # C5, partial 7
    reason = harmonic_veto(pitch=79, actuator=trumpet)         # G5, off-series
    assert reason is not None and "harmonic series" in reason, reason


def check_harmonic_veto_is_vacuous_for_a_chromatic_actuator() -> None:
    # A chromatic wind has no lock -- the veto never fires (THE OWED no-op).
    flute = load_instrument_reach(INSTRUMENTS_DIR / "flute_concert.yaml").actuators[0]
    assert harmonic_veto(pitch=63, actuator=flute) is None


def check_natural_brass_actuator_cannot_hold_an_off_series_pitch() -> None:
    # THE OWED FIXTURE (#0106): can_hold enforces the harmonic lock per pitch,
    # parallel to its range check. (A single note's playability is owned by the
    # per-note harmonic_veto, so body_can_hold short-circuits one pitch to True
    # by design, #0074 -- the actuator-level can_hold is where the lock bites.)
    act = load_instrument_reach(INSTRUMENTS_DIR / "trumpet_natural.yaml").actuators[0]
    assert act.can_hold((74,))        # D5, partial 8 -- playable
    assert not act.can_hold((75,))    # Eb5, off-series -- unplayable


def _good_natural_brass() -> dict:
    return {
        "name": "toy_trumpet", "label": "toy trumpet", "gm_program": 6,
        "actuators": [
            {"name": "breath", "range": [62, 86], "max_simultaneous": 1,
             "harmonics_fundamental": 38,
             "reach": {"method": "monophonic"}},
        ],
    }


def check_validator_accepts_a_well_formed_natural_brass() -> None:
    validate_instrument_data(data=_good_natural_brass(), source="toy")


def check_validator_rejects_non_positive_harmonics_fundamental() -> None:
    bad = _good_natural_brass()
    bad["actuators"][0]["harmonics_fundamental"] = 0
    with pytest.raises(AssertionError, match="harmonics_fundamental"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_rejects_fundamental_with_no_partials_in_range() -> None:
    # A fundamental ABOVE the range yields an empty playable set -- the
    # instrument could sound nothing. The validator must reject it.
    bad = _good_natural_brass()
    bad["actuators"][0]["harmonics_fundamental"] = 200
    with pytest.raises(AssertionError, match="partials"):
        validate_instrument_data(data=bad, source="toy")


# ---------------------------------------------------------------------------
# Schema validator -- the closed key set and the optional-field checks (#0380)
# ---------------------------------------------------------------------------


def check_validator_refuses_an_undeclared_top_level_key() -> None:
    """REJECT: a misspelt `gm_program` must not ride through as the harpsichord program."""
    bad = _good_keyboard()
    bad["gm_progam"] = 40
    with pytest.raises(AssertionError, match=r"undeclared key\(s\) \['gm_progam'\]") as excinfo:
        validate_instrument_data(data=bad, source="toy")
    assert "gm_program" in str(excinfo.value), "the refusal must name the legal set"


def check_validator_refuses_an_undeclared_actuator_key() -> None:
    """REJECT: a misspelt planning band must not silently leave the hand without one."""
    bad = _good_keyboard()
    bad["actuators"][0]["tesitura_high"] = 84
    with pytest.raises(AssertionError, match=r"actuator 0: undeclared key\(s\) \['tesitura_high'\]"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_refuses_a_reach_key_its_method_does_not_read() -> None:
    """REJECT: a monophonic reach reads only `method`, so a `span` there is read by nothing."""
    bad = _good_wind()
    bad["actuators"][0]["reach"]["span"] = 10
    with pytest.raises(AssertionError, match=r"reach \(monophonic\): undeclared key\(s\) \['span'\]"):
        validate_instrument_data(data=bad, source="toy")


def check_validator_refuses_a_gm_program_that_is_not_a_midi_program() -> None:
    """REJECT x5: out of the 7-bit range either side, a bool (YAML `true`), a string, a float."""
    for bogus in (128, -1, True, "40", 40.0):
        bad = _good_keyboard()
        bad["gm_program"] = bogus
        with pytest.raises(AssertionError, match="gm_program"):
            validate_instrument_data(data=bad, source="toy")


def check_validator_accepts_a_gm_program_at_both_ends_of_the_byte() -> None:
    for program in (0, 127):
        ok = _good_keyboard()
        ok["gm_program"] = program
        validate_instrument_data(data=ok, source="toy")


def _banded_keyboard() -> dict:
    """The toy keyboard with the harpsichord's planning band: a right-hand ceiling, a left-hand floor."""
    data = _good_keyboard()
    data["actuators"][0]["tessitura_high"] = 84
    data["actuators"][1]["tessitura_low"] = 41
    return data


def check_validator_accepts_a_planning_band_inside_the_range() -> None:
    validate_instrument_data(data=_banded_keyboard(), source="toy")


def check_validator_refuses_a_planning_band_outside_the_range() -> None:
    """REJECT x7 (right hand [53, 89], left hand [29, 65]): a ceiling above the top or not above
    the bottom, a floor below the bottom or not below the top, a floor not below its own ceiling,
    and a non-int bound either way."""
    cases: tuple[tuple[int, str, object], ...] = (
        (0, "tessitura_high", 90), (0, "tessitura_high", 53),
        (1, "tessitura_low", 28), (1, "tessitura_low", 65),
        (0, "tessitura_low", 84),
        (0, "tessitura_high", 84.5), (1, "tessitura_low", True),
    )
    for actuator, key, value in cases:
        bad = _banded_keyboard()
        bad["actuators"][actuator][key] = value
        with pytest.raises(AssertionError, match=key):
            validate_instrument_data(data=bad, source="toy")


def check_the_instrument_object_keeps_the_same_planning_band_rule() -> None:
    """REJECT: the shared rule still refuses when a piece builds the Instrument (not only at load)."""
    with pytest.raises(AssertionError, match="tessitura_high 90"):
        Instrument(name="toy_rh", sounding_low=53, sounding_high=89, written_low=53,
                   written_high=89, transposition=0, monophonic=True, tessitura_high=90,
                   gm_program=6, stem="toy", body="keyboard")


def check_the_raw_loader_validates_what_it_reads(tmp_path: Path) -> None:
    """REJECT: `load_instrument_data` is how driver_scoring, the consort keyboard test and the
    exordium ceiling read an instrument file, so a bad file must fail there, not only in the
    reach loader."""
    bad = _good_keyboard()
    bad["gm_progam"] = 40
    path = tmp_path / "toy_keyboard.yaml"
    path.write_text(yaml.safe_dump(bad), encoding="utf-8")
    with pytest.raises(AssertionError, match="gm_progam"):
        load_instrument_data(path)


@pytest.mark.parametrize("key", ["appoggiatura_min_attack_ms", "turn_min_attack_ms"])
@pytest.mark.parametrize("value", [0, -1, True, None, "127", 127.5])
def check_ornament_minimum_rejects_invalid_spacing(key: str, value: object) -> None:
    data = _good_keyboard()
    data["actuators"][0][key] = value
    with pytest.raises(AssertionError, match=key):
        validate_instrument_data(data=data, source="toy")
