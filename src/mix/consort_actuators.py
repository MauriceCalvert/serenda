"""Consort actuator binding: which actuator of its instrument each consort row seats its part on.

A consort names, per row, the actuator its part rides when the instrument has more than one: a keyboard's
`right_hand` / `left_hand` (docs/Tier3_Design/nvoice_parts.md S2.3; the obbligato texture of Bach's flute sonatas,
docs/Tier3_Design/consort_hand_binding.md). This module refuses every binding the scoring cannot honour, at load
and with the fix named, reading each instrument's declared actuators through the one validated reader (#0380):

- an ``actuator`` the instrument does not declare;
- an ``actuator`` on a single-actuator instrument (the part already is that line);
- a multi-actuator instrument with NO ``actuator`` (every part on a keyboard names its hand);
- one actuator of one player held by two ``band: own`` parts (a hand held for the whole piece plays one line).
  A ``band: body`` part SHARES its seating actuator: a keyboard's non-foundation parts all sit on the right hand
  and wander (``harpsichord3``, the canons);
- an actuator LIST (a HAND-FREE part, KB3: its hand chosen per chord window) on a ``band: own`` part -- a held hand
  is one hand.

Split from ``mix.consort_loader`` (M008); the loader calls it after the library-file check, with the formation
the consort names.
"""
from common.constants import INSTRUMENTS_DIR
from common.constants_formation import PART_BAND_OWN
from common.domain_formation import Formation
from mix.consort_descriptor import Consort, ConsortVoice
from playability.playability_schema_loader import load_instrument_data


def instrument_actuator_names(stem: str) -> tuple[str, ...]:
    """The actuator names ``data/instruments/<stem>.yaml`` declares, in file order."""
    path = INSTRUMENTS_DIR / f"{stem}.yaml"
    assert path.exists(), f"instrument {stem!r} not found at {path}; fix the consort voice"
    return tuple(a["name"] for a in load_instrument_data(path)["actuators"])


def validate_consort_actuators(consort: Consort, formation: Formation) -> None:
    """Assert every row's ``actuator`` is one its instrument can honour (module docstring). Falsifiable on a built
    ``Consort`` and ``Formation`` alone, like ``validate_consort_libraries``."""
    held: dict[tuple[str, str], int] = {}
    for voice in consort.voices:
        _check_voice(name=consort.name, voice=voice, declared=instrument_actuator_names(voice.instrument))
        part = formation.parts[voice.index]
        if not voice.actuators or part.band != PART_BAND_OWN:
            continue
        assert len(voice.actuators) == 1, (
            f"consort {consort.name!r}: row {voice.index} holds {list(voice.actuators)} for the piece, but part "
            f"{part.name!r} is `band: own` (a hand held for the whole piece is ONE hand); a hand-free part is "
            f"`band: body` in its formation -- name one actuator, or make the part hand-free there")
        hand: tuple[str, str] = (part.body, voice.actuators[0])
        assert hand not in held, (
            f"consort {consort.name!r}: rows {held.get(hand)} and {voice.index} both hold {voice.instrument!r} "
            f"{voice.actuators[0]!r} for the piece (`band: own` on body {part.body!r}); one held hand plays one "
            f"line -- bind the other hand, or give the extra part its own player")
        held[hand] = voice.index


def _check_voice(*, name: str, voice: ConsortVoice, declared: tuple[str, ...]) -> None:
    """One row's actuator(s) against its instrument's declared actuators."""
    if not voice.actuators:
        assert len(declared) == 1, (
            f"consort {name!r}: row {voice.index} names {voice.instrument!r}, which has {len(declared)} actuators "
            f"{list(declared)}, but no `actuator`: a part on it plays one of them -- add "
            f"`actuator: <one of {list(declared)}>`")
        return
    assert len(declared) > 1, (
        f"consort {name!r}: row {voice.index} gives `actuator: {list(voice.actuators)}` to {voice.instrument!r}, a "
        f"single-actuator instrument -- the part already is its one line; drop the `actuator` key")
    undeclared: list[str] = [a for a in voice.actuators if a not in declared]
    assert not undeclared, (
        f"consort {name!r}: row {voice.index} binds actuator {undeclared}, but {voice.instrument!r} "
        f"declares only {list(declared)}; name one of those")
