"""The global balance rule: a keyboard ACCOMPANYING solo instruments (operator rulings 2026-09-16, "also do
Global stereo/balance rules", generalising the flute_harpsichord ear A/B, choice "h").
docs/Tier4_Specs/render_mix.md section 5.3.

It applies wherever one keyboard body (an instrument with two or more actuators, ``mix.consort_stereo``)
sounds beside one or more solo bodies (one actuator each); a body is the formation's ``PartSpec.body``, read by
``mix.consort_stereo.consort_bodies`` (the parts core's K9b), never the instrument:

- B1, the keyboard plays its lighter registration when its mix declares one
  (``accompanying_registration``, ``data/humanisation/mix/``): the harpsichord's is its lute stop;
- B2, every keyboard voice sits ``accompanying_keyboard_db`` under, on top of its seat (the left-hand rule's,
  ``mix.consort_keyboard_seat``: a keyboard's hands author none);
- B3, the solo voices never duck.

Everywhere else -- a lone keyboard, a lone instrument, a consort of solo instruments -- every voice keeps its
authored mix, its seat (``mix.consort_keyboard_seat``) and the lead/duck ride. A consort of KEYBOARDS ONLY (operator
ruling 2026-10-03: a four-voice fugue "for TWO HARPSICHORDS", `harpsichord_duo_4`) is the same case: no body is a
solo instrument, so no keyboard accompanies and each keeps its own. Two or more keyboards BESIDE solo instruments
are refused: no rule says which one accompanies. Derived once, in the loader, so the humanisation (mixes, ducks) and the REAPER
project (mixes, levels) read the same values.
"""
from dataclasses import dataclass

from common.constants import DUCK_DB_MIN
from mix.balance_house import duck_depth_for, load_house_balance
from mix.consort_descriptor import Consort, ConsortVoice
from mix.consort_keyboard_seat import seated_levels
from mix.consort_stereo import is_keyboard
from mix.instrument_mix import InstrumentMix, load_instrument_mix


@dataclass(frozen=True)
class DerivedBalance:
    """Each voice's render mix, static level seat, duck flag and duck DEPTH, voice-index-ordered."""
    mixes: tuple[InstrumentMix, ...]
    levels: tuple[float, ...]
    ducks: tuple[bool, ...]
    duck_depths: tuple[float, ...]


def derive_balance(consort: Consort, bodies: tuple[tuple[int, ...], ...]) -> DerivedBalance:
    """The consort's mixes, levels and ducks under the accompaniment rule (module docstring)."""
    keyboards: list[tuple[int, ...]] = [body for body in bodies if is_keyboard(consort, body)]
    assert len(keyboards) <= 1 or len(keyboards) == len(bodies), (
        f"consort {consort.name!r} binds {len(keyboards)} keyboards "
        f"{[consort.voices[body[0]].instrument for body in keyboards]} beside other instruments; the "
        f"balance rule (render_mix.md section 5.3) defines one keyboard accompanying solo instruments, "
        f"not which of two accompanies. Bind one keyboard, or ask the operator for a rule")
    accompanying: tuple[int, ...] = keyboards[0] if len(keyboards) == 1 and len(bodies) > 1 else ()
    seats: tuple[float, ...] = seated_levels(consort, bodies)
    mixes: tuple[InstrumentMix, ...] = tuple(
        _voice_mix(consort, voice, voice.index in accompanying) for voice in consort.voices)
    return DerivedBalance(
        mixes=mixes,
        levels=tuple(_voice_level(consort, voice.index, seats[voice.index], voice.index in accompanying)
                     for voice in consort.voices),
        ducks=tuple(not mix.fixed_registration and (not accompanying or index in accompanying)
                    for index, mix in enumerate(mixes)),
        duck_depths=tuple(duck_depth_for(voice=voice.duck_depth_db,
                                         consort=consort.balance.duck.depth_db,
                                         instrument=mixes[voice.index].duck_depth_db)
                          for voice in consort.voices))


def _voice_mix(consort: Consort, voice: ConsortVoice, accompanies: bool) -> InstrumentMix:
    """B1: the voice's authored mix, or its declared lighter registration when it accompanies."""
    authored: InstrumentMix = load_instrument_mix(voice.mix)
    if not accompanies or authored.accompanying_registration is None:
        return authored
    lighter: InstrumentMix = load_instrument_mix(authored.accompanying_registration)
    assert lighter.accompanying_registration is None, (
        f"consort {consort.name!r} voice {voice.index}: mix {voice.mix!r} accompanies on "
        f"{lighter.name!r}, which declares its own accompanying_registration "
        f"{lighter.accompanying_registration!r}; a registration is one step lighter, never a chain -- "
        f"delete the key from data/humanisation/mix/{lighter.name}.yaml")
    return lighter


def _voice_level(consort: Consort, index: int, seat: float, accompanies: bool) -> float:
    """B2: the voice's seat, under by the accompaniment step when it accompanies."""
    under: float = load_house_balance().accompanying_keyboard_db
    if consort.accompanying_keyboard_db is not None:
        under = consort.accompanying_keyboard_db
        assert DUCK_DB_MIN <= under <= 0.0, "accompanying_keyboard_db must be a cut within the mix envelope"
    level: float = seat + (under if accompanies else 0.0)
    assert level >= DUCK_DB_MIN, (
        f"consort {consort.name!r} voice {index}: its seat {seat} dB with the "
        f"accompaniment's {under} dB lands at {level}, below the mix floor {DUCK_DB_MIN}; "
        f"raise the voice's level_db")
    return level
