"""The hand-bound consort: one keyboard hand per voice beside other instruments.

docs/Tier3_Design/consort_hand_binding.md. Every load refusal ships a fixture it must reject; the
shipped `flute_harpsichord` consort is the hold fixture; and every shipped consort that binds no hand
must score exactly as the PRE-CHANGE dispatch scored it -- the byte-identity guard, compared against
the historic builders reproduced below, never against stored output (E008).
"""
import dataclasses
from pathlib import Path

import pytest
import yaml

from common.constants import INSTRUMENTS_DIR, MIDI_PROGRAM_HARPSICHORD, _ROOT
from common import voice_layout
from common.domain import Instrument, Scoring
from driver_capability import _capability_fields
from driver_scoring import keyboard_scoring, scoring_from_consort, scoring_from_instrumentation
from mix.consort import (
    ConsortBinding,
    ConsortVoice,
    build_consort,
    load_consort,
    validate_consort_actuators,
)
from playability.playability import reach_for_bodies

_CONSORTS_DIR: Path = _ROOT / "data" / "consorts"


def _voice(index: int, instrument: str, **over: object) -> dict:
    base: dict = {"index": index, "instrument": instrument, "profile": instrument,
                  "mix": instrument}
    base.update(over)
    return base


def _validate(*voices: dict) -> None:
    validate_consort_actuators(build_consort(data={"voices": list(voices)}, name="probe"))


# --- the load refusals (each a must-reject fixture) ------------------------------------------------


def check_refuses_an_actuator_the_instrument_does_not_declare() -> None:
    with pytest.raises(AssertionError, match="declares only"):
        _validate(_voice(0, "flute_concert"),
                  _voice(1, "harpsichord", actuator="pedals"),
                  _voice(2, "harpsichord", actuator="left_hand"))


def check_refuses_one_hand_bound_twice() -> None:
    with pytest.raises(AssertionError, match="one hand plays one line"):
        _validate(_voice(0, "flute_concert"),
                  _voice(1, "harpsichord", actuator="right_hand"),
                  _voice(2, "harpsichord", actuator="right_hand"))


def check_refuses_an_actuator_on_a_single_actuator_instrument() -> None:
    # `breath` IS the flute's one declared actuator: the refusal is about binding a hand to a
    # single-line instrument at all, not about the name.
    with pytest.raises(AssertionError, match="single-actuator"):
        _validate(_voice(0, "flute_concert", actuator="breath"),
                  _voice(1, "harpsichord", actuator="right_hand"),
                  _voice(2, "harpsichord", actuator="left_hand"))


def check_refuses_a_keyboard_voice_without_a_hand_in_a_mixed_consort() -> None:
    with pytest.raises(AssertionError, match="no `actuator`"):
        _validate(_voice(0, "flute_concert"),
                  _voice(1, "harpsichord"),
                  _voice(2, "harpsichord", actuator="left_hand"))


def check_refuses_a_mixed_consort_that_names_no_hand() -> None:
    # flute + harpsichord + harpsichord with no actuator anywhere is NOT the one-keyboard form
    # (two instruments): the historic scoring would have refused it deep in the scoring pass.
    with pytest.raises(AssertionError, match="no `actuator`"):
        _validate(_voice(0, "flute_concert"), _voice(1, "harpsichord"), _voice(2, "harpsichord"))


def check_refuses_an_explicit_null_actuator() -> None:
    with pytest.raises(AssertionError, match="actuator: null"):
        build_consort(data={"voices": [_voice(0, "flute_concert", actuator=None)]}, name="probe")


def check_refuses_a_non_string_actuator() -> None:
    with pytest.raises(AssertionError, match="actuator must be"):
        ConsortVoice(index=0, instrument="harpsichord", profile="harpsichord",
                     mix="harpsichord", actuator=3)


def check_refuses_a_binding_whose_actuators_do_not_cover_its_voices() -> None:
    with pytest.raises(AssertionError, match="one actuator slot per voice"):
        ConsortBinding(instruments=("flute_concert", "harpsichord"), actuators=(None,))


def check_the_one_keyboard_form_still_validates() -> None:
    # The must-NOT-reject twin of the mixed refusals: every voice the same keyboard, no hand named.
    _validate(_voice(0, "harpsichord"), _voice(1, "harpsichord"), _voice(2, "harpsichord"))


# --- the hold fixture: flute + harpsichord right hand + left hand ----------------------------------


def check_flute_harpsichord_scores_the_obbligato_topology() -> None:
    binding, _mix = load_consort("flute_harpsichord", voice_count=3)
    assert binding.actuators == (None, "right_hand", "left_hand")
    scoring: Scoring = scoring_from_consort(binding)
    names: list[str] = [scoring.assignments[v].name for v in (0, 1, 2)]
    assert names == ["flute_concert", "harpsichord_rh", "harpsichord_lh"], names
    bodies: dict[int, str] = scoring.voice_bodies()
    assert bodies[1] == bodies[2] == "harpsichord" != bodies[0], bodies
    ranges = [(scoring.assignments[v].sounding_low, scoring.assignments[v].sounding_high)
              for v in (0, 1, 2)]
    assert ranges == [(60, 91), (53, 89), (29, 65)], ranges
    # One keyboard: both hands share the body's union COMPASS (#0074, #0079) but each PLANS in
    # its own hand's band (#0400) -- the register frame is stepped, the reach is not.
    assert scoring.voice_compass() == {0: (60, 91), 1: (29, 89), 2: (29, 89)}
    assert scoring.voice_planning_band() == {0: (60, 91), 1: (53, 84), 2: (41, 65)}
    # ...and the vertical veto finds one reach model per body.
    assert set(reach_for_bodies(frozenset(bodies.values()))) == {"flute_concert", "harpsichord"}


def check_a_bound_hand_is_the_keyboard_pairs_hand() -> None:
    # Both hands of one keyboard, bound explicitly, ride the Instrument the keyboard pair gives
    # that hand -- same compass, body and capabilities -- differing in ONE field: a bound hand
    # plans alone (#0400), where the pair's wandering hands share the union band.
    bound: Scoring = scoring_from_consort(ConsortBinding(
        instruments=("harpsichord", "harpsichord"), actuators=("right_hand", "left_hand")))
    pair: Scoring = keyboard_scoring("harpsichord", voice_count=2)
    assert {v: dataclasses.replace(inst, planning_body="")
            for v, inst in bound.assignments.items()} == pair.assignments
    assert [inst.planning_body for inst in bound.assignments.values()] == [
        "harpsichord_rh", "harpsichord_lh"]
    assert all(inst.planning_body == "" for inst in pair.assignments.values())
    assert bound.preferences == pair.preferences


# --- byte identity: every shipped hand-free consort scores exactly as before -----------------------


def _pre_change_hand(instrument: str, hand: str, label: str) -> Instrument:
    """The pre-change `keyboard_scoring._inst`, reproduced as the oracle."""
    data: dict = yaml.safe_load((INSTRUMENTS_DIR / f"{instrument}.yaml").read_text(encoding="utf-8"))
    actuator: dict = {a["name"]: a for a in data["actuators"]}[hand]
    rng: list[int] = actuator["range"]
    gm: object = data.get("gm_program")
    opt = lambda value: int(value) if value is not None else None  # noqa: E731
    return Instrument(
        name=f"{instrument}_{label}", sounding_low=int(rng[0]), sounding_high=int(rng[1]),
        written_low=int(rng[0]), written_high=int(rng[1]), transposition=0, monophonic=True,
        tessitura_high=opt(actuator.get("tessitura_high")),
        tessitura_low=opt(actuator.get("tessitura_low")),
        gm_program=int(gm) if gm is not None else MIDI_PROGRAM_HARPSICHORD,
        body=instrument, **_capability_fields(actuator))


def _pre_change_scoring(instruments: tuple[str, ...]) -> Scoring:
    """The pre-change `scoring_from_consort` dispatch and `keyboard_scoring` seat, reproduced."""
    data: dict = yaml.safe_load(
        (INSTRUMENTS_DIR / f"{instruments[0]}.yaml").read_text(encoding="utf-8"))
    if len(set(instruments)) != 1 or len(data["actuators"]) == 1:
        return scoring_from_instrumentation(instruments)
    layout = voice_layout.dense(voice_count=len(instruments))
    return Scoring(
        assignments={v: (_pre_change_hand(instruments[0], "left_hand", "lh") if v == layout.bass
                         else _pre_change_hand(instruments[0], "right_hand", "rh"))
                     for v in layout.present},
        preferences=layout.preferences())


def _hand_free_consorts() -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for path in sorted(_CONSORTS_DIR.glob("*.yaml")):
        voices: list[dict] = yaml.safe_load(path.read_text(encoding="utf-8"))["voices"]
        if all("actuator" not in v for v in voices):
            out.append((path.stem, len(voices)))
    return out


def check_the_shipped_consorts_include_the_keyboards_and_the_duos() -> None:
    # Guards the parametrised identity check below against an empty or keyboard-less sweep.
    stems: set[str] = {stem for stem, _count in _hand_free_consorts()}
    assert {"harpsichord", "harpsichord3", "harpsichord4", "clavichord", "organ", "piano",
            "florence", "sinfonia_trio"} <= stems, stems


@pytest.mark.parametrize(("stem", "voice_count"), _hand_free_consorts())
def check_every_hand_free_consort_scores_as_before(stem: str, voice_count: int) -> None:
    binding, _mix = load_consort(stem, voice_count=voice_count)
    assert binding.actuators == (None,) * voice_count
    new: Scoring = scoring_from_consort(binding)
    old: Scoring = _pre_change_scoring(binding.instruments)
    assert new.assignments == old.assignments, stem
    assert new.preferences == old.preferences, stem
