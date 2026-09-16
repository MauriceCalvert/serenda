"""A voice bound to ONE keyboard hand plans in THAT hand's band (#0400).

The compass stays the keyboard's union (a hand may reach the other's keys); only the soft
register frame narrows. The keyboard pair (`keyboard_scoring`), whose hands are not bound to
voices, keeps the union band -- the byte-identity guard for every all-keyboard consort.
"""
from common.domain import Instrument, Scoring
from driver_capability import hand_instrument
from driver_scoring import keyboard_scoring, scoring_from_consort
from mix.consort import load_consort

# The harpsichord file's own actuators: right hand range [53, 89] with tessitura_high 84,
# left hand [29, 65] with tessitura_low 41. The bands below are read from those, never typed.
_UNION_BAND: tuple[int, int] = (41, 84)


def _flute_harpsichord() -> Scoring:
    binding, _mix = load_consort("flute_harpsichord", voice_count=3)
    return scoring_from_consort(binding)


def check_each_bound_hand_plans_in_its_own_band() -> None:
    scoring: Scoring = _flute_harpsichord()
    right: Instrument = scoring.assignments[1]
    left: Instrument = scoring.assignments[2]
    assert scoring.voice_planning_band() == {
        0: (60, 91),
        1: (right.planning_low(), right.planning_high()),
        2: (left.planning_low(), left.planning_high()),
    }
    # ... which is each hand's OWN actuator band, stepped, not one shared frame.
    assert scoring.voice_planning_band()[1] == (53, 84)
    assert scoring.voice_planning_band()[2] == (41, 65)


def check_a_bound_hand_does_not_plan_in_the_keyboard_union() -> None:
    # The must-reject fixture: before #0400 both hands planned in the union [41, 84], which is
    # what let the inner line roam the whole keyboard and the low voices merge. Neither hand
    # may return it.
    band: dict[int, tuple[int, int]] = _flute_harpsichord().voice_planning_band()
    assert band[1] != _UNION_BAND, "the right hand still plans in the keyboard union"
    assert band[2] != _UNION_BAND, "the left hand still plans in the keyboard union"


def check_the_compass_is_still_the_whole_keyboard() -> None:
    # Only the planning frame narrows: the hands share one body, so the hard compass is
    # unchanged (#0074) and a hand reaching into the other's keys is still not a fault.
    scoring: Scoring = _flute_harpsichord()
    assert scoring.voice_compass()[1] == scoring.voice_compass()[2] == (29, 89)
    assert scoring.voice_bodies()[1] == scoring.voice_bodies()[2] == "harpsichord"


def check_the_keyboard_pair_keeps_the_union_band() -> None:
    # The byte-identity guard: keyboard_scoring's hands are not bound to voices (an inner voice
    # rides the right hand), so every all-keyboard consort keeps the historic union frame.
    for voice_count in (2, 3, 4):
        band = keyboard_scoring("harpsichord", voice_count=voice_count).voice_planning_band()
        assert set(band.values()) == {_UNION_BAND}, (voice_count, band)


def check_planning_body_groups_alone_while_body_still_shares_the_compass() -> None:
    # The field itself, at the domain level: two hands of one keyboard, each planning alone.
    scoring: Scoring = Scoring(
        assignments={0: hand_instrument(instrument="harpsichord", actuator="right_hand",
                                        plans_alone=True),
                     1: hand_instrument(instrument="harpsichord", actuator="left_hand",
                                        plans_alone=True)},
        preferences={0: "high", 1: "low"})
    assert scoring.voice_planning_band() == {0: (53, 84), 1: (41, 65)}
    assert scoring.voice_compass() == {0: (29, 89), 1: (29, 89)}


def check_an_unbound_hand_still_shares_the_planning_band() -> None:
    # The falsifier of the check above: the same two hands built WITHOUT plans_alone (the
    # keyboard pair's own instruments) share the union band.
    scoring: Scoring = Scoring(
        assignments={0: hand_instrument(instrument="harpsichord", actuator="right_hand"),
                     1: hand_instrument(instrument="harpsichord", actuator="left_hand")},
        preferences={0: "high", 1: "low"})
    assert scoring.voice_planning_band() == {0: _UNION_BAND, 1: _UNION_BAND}
