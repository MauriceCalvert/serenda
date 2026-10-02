"""The consort's actuator binding: which actuator of its instrument each row seats its part on.

docs/Tier3_Design/consort_hand_binding.md and docs/Tier3_Design/nvoice_parts.md S2.3. Every load refusal ships a
fixture it must reject; the shipped `flute_harpsichord` consort (formation `obbligato_1`, both hands held for the
piece), `harpsichord3` (formation `keyboard_3_rh`, two parts sharing the right hand) and `harpsichord3_free`
(formation `keyboard_3`, the middle HAND-FREE on both hands, KB3.1) are the hold fixtures.
"""
import dataclasses

import pytest

from common.domain import Scoring
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_load import load_formation
from common.testing.scoring_builders import a_consort_scoring, a_keyboard_scoring
from driver_capability import _union_block
from mix.consort import (
    ConsortVoice,
    build_consort,
    load_consort,
    validate_consort_actuators,
)

_OBBLIGATO: str = "obbligato_1"      # solo; rh, lh held for the piece (band: own)
_KEYBOARD_3: str = "keyboard_3_rh"   # upper, middle, lower on one keyboard (band: body)
_KEYBOARD_2: str = "keyboard_2"


def _voice(index: int, part: str, instrument: str, **over: object) -> dict:
    base: dict = {"index": index, "part": part, "instrument": instrument, "profile": instrument,
                  "mix": instrument}
    base.update(over)
    return base


def _validate(formation: str, *voices: dict) -> None:
    consort = build_consort(data={"formation": formation, "voices": list(voices)}, name="probe")
    validate_consort_actuators(consort, load_formation(formation))


def _obbligato(solo: dict, rh: dict, lh: dict) -> None:
    _validate(_OBBLIGATO, _voice(0, "solo", "flute_concert", **solo), _voice(1, "rh", "harpsichord", **rh),
              _voice(2, "lh", "harpsichord", **lh))


# --- the load refusals (each a must-reject fixture) ------------------------------------------------


def check_refuses_an_actuator_the_instrument_does_not_declare() -> None:
    with pytest.raises(AssertionError, match="declares only"):
        _obbligato({}, {"actuator": "pedals"}, {"actuator": "left_hand"})


def check_refuses_one_held_hand_bound_twice() -> None:
    with pytest.raises(AssertionError, match="one held hand plays one line"):
        _obbligato({}, {"actuator": "right_hand"}, {"actuator": "right_hand"})


def check_refuses_an_actuator_on_a_single_actuator_instrument() -> None:
    # `breath` IS the flute's one declared actuator: the refusal is about binding an actuator to a
    # single-line instrument at all, not about the name.
    with pytest.raises(AssertionError, match="single-actuator"):
        _obbligato({"actuator": "breath"}, {"actuator": "right_hand"}, {"actuator": "left_hand"})


def check_refuses_a_keyboard_part_without_a_hand() -> None:
    with pytest.raises(AssertionError, match="no `actuator`"):
        _obbligato({}, {}, {"actuator": "left_hand"})


def check_refuses_a_keyboard_that_names_no_hand() -> None:
    # The retired one-keyboard form: every part of a keyboard names the hand it sits on (K1).
    with pytest.raises(AssertionError, match="no `actuator`"):
        _validate(_KEYBOARD_2, _voice(0, "upper", "harpsichord"), _voice(1, "lower", "harpsichord"))


def check_refuses_an_explicit_null_actuator() -> None:
    with pytest.raises(AssertionError, match="actuator: null"):
        build_consort(data={"formation": _OBBLIGATO,
                            "voices": [_voice(0, "solo", "flute_concert", actuator=None)]}, name="probe")


def check_refuses_a_non_string_actuator() -> None:
    with pytest.raises(AssertionError, match="actuator must be"):
        ConsortVoice(index=0, part="upper", instrument="harpsichord", profile="harpsichord",
                     mix="harpsichord", actuators=(3,))


def check_refuses_rows_that_do_not_bind_the_parts_in_order() -> None:
    binding = load_consort("flute_harpsichord", voice_count=3)[0]
    with pytest.raises(AssertionError, match="row i must bind part i"):
        FormationBinding(formation=binding.formation, rows=(binding.rows[1], binding.rows[0], binding.rows[2]))
    with pytest.raises(AssertionError, match="row i must bind part i"):
        FormationBinding(formation=binding.formation,
                         rows=binding.rows[:2] + (PartBinding(part="bass", instrument="harpsichord", actuators=()),))


def check_band_body_parts_share_their_seating_hand() -> None:
    # The must-NOT-reject twin of the held-hand refusal: a keyboard's wandering parts all sit on the right hand.
    _validate(_KEYBOARD_3, _voice(0, "upper", "harpsichord", actuator="right_hand"),
              _voice(1, "middle", "harpsichord", actuator="right_hand"),
              _voice(2, "lower", "harpsichord", actuator="left_hand"))


# --- the hand-free part's refusals (KB3.1) ----------------------------------------------------------

_FREE: str = "keyboard_3"            # upper, middle, lower on one keyboard (band: body), the middle hand-free


def _free(middle: dict) -> None:
    _validate(_FREE, _voice(0, "upper", "harpsichord", actuator="right_hand"), _voice(1, "middle", "harpsichord", **middle),
              _voice(2, "lower", "harpsichord", actuator="left_hand"))


def check_refuses_a_hand_list_on_a_held_hand() -> None:
    with pytest.raises(AssertionError, match="ONE hand"):
        _obbligato({}, {"actuators": ["right_hand", "left_hand"]}, {"actuator": "left_hand"})


def check_refuses_a_hand_list_of_one() -> None:
    with pytest.raises(AssertionError, match="two or more"):
        _free({"actuators": ["right_hand"]})


def check_refuses_both_actuator_keys() -> None:
    with pytest.raises(AssertionError, match="both `actuator` and `actuators`"):
        _free({"actuator": "right_hand", "actuators": ["right_hand", "left_hand"]})


def check_refuses_an_undeclared_hand_in_a_list() -> None:
    with pytest.raises(AssertionError, match="declares only"):
        _free({"actuators": ["right_hand", "pedals"]})


def check_refuses_a_hand_list_on_a_single_actuator_instrument() -> None:
    with pytest.raises(AssertionError, match="single-actuator"):
        _obbligato({"actuators": ["breath", "bow"]}, {"actuator": "right_hand"}, {"actuator": "left_hand"})


def check_refuses_a_null_or_empty_hand_list() -> None:
    for listed in (None, []):
        with pytest.raises(AssertionError, match="two or more"):
            _free({"actuators": listed})


def check_refuses_a_union_of_hands_whose_capability_differs() -> None:
    """Must-reject (Chaz, KB3.1): two hands that do not agree on a capability field cannot be one hand-free part --
    the union never keeps one hand's value and drops the other's."""
    rh = {"name": "right_hand", "range": [53, 89], "max_simultaneous": 3}
    lh = {"name": "left_hand", "range": [29, 65], "max_simultaneous": 2}
    with pytest.raises(AssertionError, match="max_simultaneous"):
        _union_block([rh, lh])
    assert _union_block([rh, dict(lh, max_simultaneous=3)])["range"] == [29, 89]


def check_refuses_one_hand_twice_in_a_list() -> None:
    with pytest.raises(AssertionError, match="twice"):
        _free({"actuators": ["right_hand", "right_hand"]})


# --- the hold fixtures -------------------------------------------------------------------------------


def check_the_hand_free_middle_rides_both_hands() -> None:
    """KB3.1: harpsichord3_free's middle binds both hands and rides their UNION; the outer parts keep one hand."""
    binding, _mix = load_consort("harpsichord3_free", voice_count=3)
    assert [r.actuators for r in binding.rows] == [("right_hand",), ("right_hand", "left_hand"), ("left_hand",)]
    scoring: Scoring = a_consort_scoring(consort="harpsichord3_free")
    assert [scoring.assignments[v].name for v in (0, 1, 2)] == ["harpsichord_rh", "harpsichord_rh_lh",
                                                                 "harpsichord_lh"]
    rh, free, lh = (scoring.assignments[v] for v in (0, 1, 2))
    assert (free.sounding_low, free.sounding_high) == (lh.sounding_low, rh.sounding_high)
    assert (free.tessitura_low, free.tessitura_high) == (lh.tessitura_low, rh.tessitura_high) == (41, 84)
    assert free.max_simultaneous == rh.max_simultaneous == 3
    assert free.planning_body == "" and len(set(scoring.voice_bodies().values())) == 1



def check_flute_harpsichord_scores_the_obbligato_topology() -> None:
    binding, _mix = load_consort("flute_harpsichord", voice_count=3)
    assert [r.actuators for r in binding.rows] == [(), ("right_hand",), ("left_hand",)]
    scoring: Scoring = a_consort_scoring(consort="flute_harpsichord")
    names: list[str] = [scoring.assignments[v].name for v in (0, 1, 2)]
    assert names == ["flute_concert", "harpsichord_rh", "harpsichord_lh"], names
    bodies: dict[int, str] = scoring.voice_bodies()
    assert bodies[1] == bodies[2] != bodies[0], bodies
    ranges = [(scoring.assignments[v].sounding_low, scoring.assignments[v].sounding_high)
              for v in (0, 1, 2)]
    assert ranges == [(60, 91), (53, 89), (29, 65)], ranges
    # One keyboard: both hands share the body's union COMPASS (#0074, #0079) but each PLANS in
    # its own hand's band (#0400) -- the register frame is stepped, the reach is not.
    assert scoring.voice_compass() == {0: (60, 91), 1: (29, 89), 2: (29, 89)}
    assert scoring.voice_planning_band() == {0: (60, 91), 1: (53, 84), 2: (41, 65)}


def check_a_held_hand_is_the_keyboards_hand() -> None:
    # A hand held for the piece (band: own) rides the Instrument the keyboard's wandering hand rides -- same
    # compass, body and capabilities -- differing in ONE field: it plans in its own band (#0400).
    held: Scoring = a_consort_scoring(consort="flute_harpsichord")
    pair: Scoring = a_keyboard_scoring()
    assert [dataclasses.replace(held.assignments[v], planning_body="") for v in (1, 2)] == [
        pair.assignments[0], pair.assignments[1]]
    assert [held.assignments[v].planning_body for v in (1, 2)] == ["keyboard/right_hand", "keyboard/left_hand"]
    assert all(inst.planning_body == "" for inst in pair.assignments.values())


def check_the_three_part_keyboard_seats_two_parts_on_the_right_hand() -> None:
    scoring: Scoring = a_consort_scoring(consort="harpsichord3")
    assert [scoring.assignments[v].name for v in (0, 1, 2)] == ["harpsichord_rh", "harpsichord_rh", "harpsichord_lh"]
    assert len(set(scoring.voice_planning_band().values())) == 1   # band: body -- one union band
