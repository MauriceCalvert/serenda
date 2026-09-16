"""The global stereo and balance rules (operator rulings 2026-09-16, render_mix.md section 5.3): every
consort's pans, and a keyboard-accompanies-solo consort's mixes / levels / ducks, are derived at load.

Must-reject fixtures: four or more bodies; a body split by another instrument; two keyboards beside a solo
instrument; a registration chain; a derived seat below the mix floor; a registration naming itself. The
holds pin each rule's values and the shipped flute_harpsichord, whose derivation must equal the ear's A/B.
"""
import pytest

from mix import consort_accompaniment
from mix.consort import build_consort, load_consort
from mix.consort_accompaniment import DerivedBalance, derive_balance
from mix.consort_descriptor import Consort
from mix.consort_stereo import consort_bodies, derive_pans
from mix.instrument_mix import InstrumentMix, load_instrument_mix


def _consort(*rows: tuple) -> Consort:
    """Rows of (instrument, mix, actuator or None, level_db)."""
    voices: list[dict] = []
    for index, (instrument, mix, actuator, level_db) in enumerate(rows):
        voice: dict = {"index": index, "instrument": instrument, "profile": "harpsichord", "mix": mix,
                       "level_db": level_db}
        if actuator is not None:
            voice["actuator"] = actuator
        voices.append(voice)
    return build_consort(data={"voices": voices}, name="probe")


def _keyboard(count: int, instrument: str = "harpsichord") -> Consort:
    return _consort(*[(instrument, instrument, None, 0.0)] * count)


def _balance(consort: Consort) -> DerivedBalance:
    return derive_balance(consort, consort_bodies(consort))


# --- S1: one body --------------------------------------------------------------------------------------


def check_a_keyboard_duet_spreads_treble_right_bass_left() -> None:
    assert derive_pans(_keyboard(2)) == (0.35, -0.35)


def check_a_three_voice_keyboard_centres_its_middle_voice() -> None:
    assert derive_pans(_keyboard(3)) == (0.35, 0.0, -0.35)


def check_a_four_voice_keyboard_spaces_its_inner_voices_evenly_by_seat() -> None:
    pans: tuple[float, ...] = derive_pans(_keyboard(4))
    assert pans[0] == 0.35 and pans[3] == pytest.approx(-0.35)
    assert pans[1] == pytest.approx(0.35 - 0.7 / 3) and pans[2] == pytest.approx(-0.35 + 0.7 / 3)


def check_a_single_actuator_body_stays_centred() -> None:
    assert derive_pans(_consort(("violin", "violin", None, 0.0), ("violin", "violin", None, 0.0))) == (0.0, 0.0)


def check_the_harp_declares_one_actuator_so_its_consort_stays_centred() -> None:
    assert load_consort("harp", voice_count=2)[1].pans == (0.0, 0.0)


# --- S2, S3, S4: several bodies ----------------------------------------------------------------------------


def check_two_bodies_put_the_upper_left_and_the_lower_right() -> None:
    assert derive_pans(_consort(("flute_concert", "flute_concert", None, 0.0),
                                ("cello", "cello", None, 0.0))) == (-0.5, 0.5)


def check_a_keyboards_hands_share_its_position_beside_another_body() -> None:
    assert derive_pans(_consort(("flute_concert", "flute_concert", None, 0.0),
                                ("harpsichord", "harpsichord", "right_hand", 0.0),
                                ("harpsichord", "harpsichord", "left_hand", -3.0))) == (-0.5, 0.5, 0.5)


def check_three_bodies_seat_the_bass_centre() -> None:
    assert derive_pans(_consort(("flute_concert", "flute_concert", None, 0.0),
                                ("recorder_bass", "recorder_bass", None, 0.0),
                                ("bassoon", "bassoon", None, 0.0))) == (-0.5, 0.5, 0.0)


def check_refuses_four_bodies() -> None:
    consort: Consort = _consort(("flute_concert", "flute_concert", None, 0.0), ("oboe", "oboe", None, 0.0),
                                ("recorder_bass", "recorder_bass", None, 0.0), ("bassoon", "bassoon", None, 0.0))
    with pytest.raises(AssertionError, match="no stereo rule is defined yet"):
        derive_pans(consort)


def check_refuses_a_body_split_by_another_instrument() -> None:
    consort: Consort = _consort(("violin", "violin", None, 0.0), ("cello", "cello", None, 0.0),
                                ("violin", "violin", None, 0.0))
    with pytest.raises(AssertionError, match="must be adjacent"):
        consort_bodies(consort)


# --- balance: a keyboard accompanying solo instruments -------------------------------------------------


def _flute_and_hands(instrument: str = "harpsichord", left_db: float = -3.0) -> Consort:
    return _consort(("flute_concert", "flute_concert", None, 0.0),
                    (instrument, instrument, "right_hand", 0.0),
                    (instrument, instrument, "left_hand", left_db))


def check_an_accompanying_harpsichord_plays_its_lute_stop_six_under_and_the_solo_never_ducks() -> None:
    balance: DerivedBalance = _balance(_flute_and_hands())
    assert [m.name for m in balance.mixes] == ["flute_concert", "harpsichord_lute", "harpsichord_lute"]
    assert balance.levels == (0.0, -6.0, -9.0)
    assert balance.ducks == (False, True, True)


def check_a_keyboard_declaring_no_registration_keeps_its_mix_but_still_sits_under() -> None:
    balance: DerivedBalance = _balance(_flute_and_hands(instrument="organ"))
    assert [m.name for m in balance.mixes] == ["flute_concert", "organ", "organ"]
    assert balance.levels == (0.0, -6.0, -9.0)


def check_a_lone_keyboard_keeps_its_mix_seats_and_duck() -> None:
    balance: DerivedBalance = _balance(_consort(("harpsichord", "harpsichord", None, 0.0),
                                                ("harpsichord", "harpsichord", None, -3.0)))
    assert [m.name for m in balance.mixes] == ["harpsichord", "harpsichord"]
    assert balance.levels == (0.0, -3.0) and balance.ducks == (True, True)


def check_solo_instruments_alone_keep_their_duck() -> None:
    balance: DerivedBalance = _balance(_consort(("flute_concert", "flute_concert", None, 0.0),
                                                ("cello", "cello", None, 0.0)))
    assert balance.ducks == (True, True) and balance.levels == (0.0, 0.0)


def check_refuses_two_keyboards_beside_each_other() -> None:
    consort: Consort = _consort(("harpsichord", "harpsichord", "right_hand", 0.0),
                                ("organ", "organ", "left_hand", 0.0))
    with pytest.raises(AssertionError, match="binds 2 keyboards"):
        _balance(consort)


def check_refuses_a_seat_the_step_pushes_below_the_mix_floor() -> None:
    with pytest.raises(AssertionError, match="below the mix floor"):
        _balance(_flute_and_hands(left_db=-20.0))


def check_refuses_a_registration_chain(monkeypatch: pytest.MonkeyPatch) -> None:
    chained: dict[str, InstrumentMix] = {
        "harpsichord": InstrumentMix(name="harpsichord", accompanying_registration="harpsichord_lute"),
        "harpsichord_lute": InstrumentMix(name="harpsichord_lute", accompanying_registration="harpsichord"),
        "flute_concert": load_instrument_mix("flute_concert")}
    monkeypatch.setattr(consort_accompaniment, "load_instrument_mix", chained.__getitem__)
    with pytest.raises(AssertionError, match="never a chain"):
        _balance(_flute_and_hands())


def check_refuses_a_registration_naming_its_own_mix() -> None:
    with pytest.raises(AssertionError, match="must name ANOTHER mix stem"):
        InstrumentMix(name="harpsichord", accompanying_registration="harpsichord")


# --- the shipped consort the rules were ruled from ---------------------------------------------------------


def check_flute_harpsichord_derives_the_ears_ab_choice() -> None:
    mix = load_consort("flute_harpsichord", voice_count=3)[1]
    assert [m.name for m in mix.mixes] == ["flute_concert", "harpsichord_lute", "harpsichord_lute"]
    assert mix.levels == (0.0, -6.0, -9.0)
    assert mix.ducks == (False, True, True)
    assert mix.pans == (-0.5, 0.5, 0.5)
