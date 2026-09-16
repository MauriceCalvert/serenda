"""Consort hand binding: which actuator of its instrument each consort voice binds.

A consort may mix a keyboard with other instruments by binding ONE hand per voice
(``{instrument: harpsichord, actuator: right_hand}``) -- the obbligato texture of
Bach's flute sonatas (docs/Tier3_Design/consort_hand_binding.md). This module refuses
every binding the scoring cannot honour, at load and with the fix named, reading each
instrument's declared actuators from its ``data/instruments/`` file:

- an ``actuator`` the instrument does not declare;
- one hand bound by two voices (one hand plays one line);
- an ``actuator`` on a single-actuator instrument (the voice already is that line);
- a multi-actuator instrument with NO ``actuator`` outside the one-keyboard form -- every
  voice the same keyboard and no hand named anywhere, the historic keyboard consort
  (``harpsichord``, ``harpsichord3``, ...), which keeps scoring as the keyboard pair.

Split from ``mix.consort_loader`` (M008); the loader calls it after the library-file check.
"""
from typing import Any

import yaml

from common.constants import INSTRUMENTS_DIR
from mix.consort_descriptor import Consort, ConsortVoice


def instrument_actuator_names(stem: str) -> tuple[str, ...]:
    """The actuator names ``data/instruments/<stem>.yaml`` declares, in file order."""
    path = INSTRUMENTS_DIR / f"{stem}.yaml"
    assert path.exists(), f"instrument {stem!r} not found at {path}; fix the consort voice"
    with path.open(encoding="utf-8") as handle:
        data: Any = yaml.safe_load(handle)
    actuators: Any = data.get("actuators") if isinstance(data, dict) else None
    assert isinstance(actuators, list) and actuators and all(
        isinstance(a, dict) and isinstance(a.get("name"), str) for a in actuators
    ), f"{path}: `actuators` must be a non-empty list of mappings each with a string `name`"
    return tuple(a["name"] for a in actuators)


def validate_consort_actuators(consort: Consort) -> None:
    """Assert every voice's ``actuator`` is one its instrument can honour (module docstring).
    Falsifiable on a built ``Consort`` alone, like ``validate_consort_libraries``."""
    declared: dict[str, tuple[str, ...]] = {
        v.instrument: instrument_actuator_names(v.instrument) for v in consort.voices}
    one_keyboard: bool = (
        all(v.actuator is None for v in consort.voices)
        and len({v.instrument for v in consort.voices}) == 1)
    bound: dict[tuple[str, str], int] = {}
    for voice in consort.voices:
        _check_voice(name=consort.name, voice=voice, declared=declared[voice.instrument],
                     one_keyboard=one_keyboard, bound=bound)


def _check_voice(
    *, name: str, voice: ConsortVoice, declared: tuple[str, ...], one_keyboard: bool,
    bound: dict[tuple[str, str], int],
) -> None:
    """One voice's binding against its instrument's declared actuators; records a bound hand."""
    if voice.actuator is None:
        assert len(declared) == 1 or one_keyboard, (
            f"consort {name!r}: voice {voice.index} names {voice.instrument!r}, which has "
            f"{len(declared)} actuators {list(declared)}, but no `actuator`. In a consort that "
            f"mixes it with other instruments each voice on it plays one hand: add "
            f"`actuator: <one of {list(declared)}>`")
        return
    assert len(declared) > 1, (
        f"consort {name!r}: voice {voice.index} gives `actuator: {voice.actuator}` to "
        f"{voice.instrument!r}, a single-actuator instrument -- the voice already is its one "
        f"line; drop the `actuator` key")
    assert voice.actuator in declared, (
        f"consort {name!r}: voice {voice.index} binds actuator {voice.actuator!r}, but "
        f"{voice.instrument!r} declares only {list(declared)}; name one of those")
    hand: tuple[str, str] = (voice.instrument, voice.actuator)
    assert hand not in bound, (
        f"consort {name!r}: voices {bound.get(hand)} and {voice.index} both bind "
        f"{voice.instrument!r} {voice.actuator!r}; one hand plays one line -- bind the other "
        f"hand, or give the extra voice its own instrument")
    bound[hand] = voice.index
