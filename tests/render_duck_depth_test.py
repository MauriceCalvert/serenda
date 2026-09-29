"""The duck as a DEPTH under the leading voice, and the house balance data it defaults to
(operator ruling 2026-09-18: "ducking must be data in a yaml, adjustable for each instrument
and voice, not hard-coded"; render_mix.md sections 4.3 and 5.3).

Each validator ships the fixtures it must REJECT (E007), and the resolution order is checked
level by level rather than through a rendered piece.
"""
from fractions import Fraction

import pytest

from mix.balance_house import assert_duck_depth, duck_depth_for, load_house_balance
from mix.consort import build_consort
from mix.instrument_mix import build_instrument_mix
from mix.mix_resolve_reference import ride_runs

_LeadSpans = dict[int, tuple[tuple[Fraction, Fraction], ...]]


# --- the house data ---------------------------------------------------------------------------


def check_the_house_carries_every_balance_number() -> None:
    house = load_house_balance()
    assert house.duck_depth_db >= 0.0
    assert house.keyboard_bass_seat_db <= 0.0 and house.accompanying_keyboard_db <= 0.0


@pytest.mark.parametrize("bad", [-3.0, -0.001, 25.0, "3.0", True, None])
def check_rejects_a_depth_that_is_not_a_positive_dB_distance(bad: object) -> None:
    with pytest.raises(AssertionError):
        assert_duck_depth(bad, "probe")


# --- the resolution order ---------------------------------------------------------------------


def check_the_most_specific_authored_depth_wins() -> None:
    assert duck_depth_for(voice=1.0, consort=2.0, instrument=4.0) == 1.0
    assert duck_depth_for(voice=None, consort=2.0, instrument=4.0) == 2.0
    assert duck_depth_for(voice=None, consort=None, instrument=4.0) == 4.0
    assert duck_depth_for(voice=None, consort=None, instrument=None) == load_house_balance().duck_depth_db


def check_a_zero_depth_is_authored_not_absent() -> None:
    # The falsifier of the order above: 0.0 is a real authored depth (never duck), not "unset".
    assert duck_depth_for(voice=0.0, consort=2.0, instrument=4.0) == 0.0


def check_an_instrument_authors_its_own_depth() -> None:
    mix = build_instrument_mix(data={"target": "vcsl", "duck_depth_db": 1.5}, name="probe")
    assert mix.duck_depth_db == 1.5
    assert build_instrument_mix(data={"target": "vcsl"}, name="probe").duck_depth_db is None


def check_a_voice_authors_its_own_depth() -> None:
    voice: dict = {"index": 0, "part": "solo", "instrument": "recorder_alto", "profile": "harpsichord",
                   "mix": "flute_concert", "duck_depth_db": 1.5}
    consort = build_consort(data={"formation": "solo_1", "voices": [voice]}, name="probe")
    assert consort.voices[0].duck_depth_db == 1.5


def check_rejects_a_voice_depth_that_is_a_level() -> None:
    voice: dict = {"index": 0, "part": "solo", "instrument": "recorder_alto", "profile": "harpsichord",
                   "mix": "flute_concert", "duck_depth_db": -3.0}
    with pytest.raises(AssertionError, match="DEPTH below the leading voice"):
        build_consort(data={"formation": "solo_1", "voices": [voice]}, name="probe")


# --- the ride is a contrast against the leader -------------------------------------------------


_HALF: Fraction = Fraction(2)
_WHOLE: Fraction = Fraction(4)
# voice 0 leads the first half, voice 1 the second -- the two-hand handoff.
_HANDOFF: _LeadSpans = {0: ((Fraction(0), _HALF),), 1: ((_HALF, _WHOLE),)}


def _runs(seats: tuple[float, ...], depths: tuple[float, ...]) -> dict:
    return ride_runs(_HANDOFF, seats=seats, depths=depths, lead_db=0.0, total=_WHOLE)


def _sounds(runs: dict, seats: tuple[float, ...], voice: int, half: int) -> float:
    """The voice's SOUNDING level in that half: its seat plus its ride (section 5.3)."""
    return seats[voice] + runs[voice][half][2]


def check_both_hands_duck_the_same_depth_however_they_are_seated() -> None:
    # The change itself. The left hand is seated 3 dB under the right, so before 2026-09-18 one
    # authored duck level put the following RIGHT hand 5 dB down and the following LEFT hand 8,
    # and the handoff read 8 dB one way and 2 dB the other.
    seats: tuple[float, ...] = (0.0, -3.0)
    depths: tuple[float, ...] = (3.0, 3.0)
    runs = _runs(seats, depths)
    for half in (0, 1):
        leader, follower = (0, 1) if half == 0 else (1, 0)
        contrast: float = _sounds(runs, seats, leader, half) - _sounds(runs, seats, follower, half)
        assert contrast == pytest.approx(3.0), (half, runs)


def check_a_voice_already_behind_the_leader_is_not_ducked_further() -> None:
    # An accompaniment seat (the keyboard under a soloist) is deeper than the house depth on its
    # own, so the duck has nothing to add and must not stack a second relief on top of it.
    seats: tuple[float, ...] = (0.0, -6.0)
    runs = _runs(seats, depths=(3.0, 3.0))
    assert runs[1][0][2] == 0.0, "the seated voice rides flat while the other leads"
    assert _sounds(runs, seats, 1, 0) == -6.0


def check_a_zero_depth_never_rides() -> None:
    runs = _runs(seats=(0.0, 0.0), depths=(0.0, 0.0))
    assert all(level == 0.0 for voice in runs for _lo, _hi, level in runs[voice])


def check_refuses_a_piece_moment_no_voice_leads() -> None:
    # A following voice with no leader has nothing to duck against; the role is total by
    # section 4.2, so a gap is a defect upstream and must throw, never pick a level.
    with pytest.raises(AssertionError, match="no voice leads"):
        ride_runs({0: ((Fraction(0), _HALF),)}, seats=(0.0,), depths=(3.0,),
                  lead_db=0.0, total=_WHOLE)


def check_refuses_a_ride_through_the_mix_floor() -> None:
    with pytest.raises(AssertionError, match="past the mix floor"):
        ride_runs(_HANDOFF, seats=(0.0, -22.0), depths=(3.0, 3.0), lead_db=0.0, total=_WHOLE)
