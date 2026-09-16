"""The global balance rule: a keyboard ACCOMPANYING solo instruments (operator rulings 2026-09-16, "also do
Global stereo/balance rules", generalising the flute_harpsichord ear A/B, choice "h").
docs/Tier4_Specs/render_mix.md section 5.3.

It applies wherever one keyboard body (an instrument with two or more actuators, ``mix.consort_stereo``)
sounds beside one or more solo bodies (one actuator each):

- B1, the keyboard plays its lighter registration when its mix declares one
  (``accompanying_registration``, ``data/humanisation/mix/``): the harpsichord's is its lute stop;
- B2, every keyboard voice sits ``_KEYBOARD_UNDER_DB`` under, on top of its own authored ``level_db`` seat;
- B3, the solo voices never duck.

Everywhere else -- a lone keyboard, a lone instrument, a consort of solo instruments -- every voice keeps its
authored mix and seat and takes the lead/duck ride. Two keyboards in one consort are refused: no rule says
which one accompanies. Derived once, in the loader, so the humanisation (mixes, ducks) and the REAPER
project (mixes, levels) read the same values.
"""
from dataclasses import dataclass

from common.constants import DUCK_DB_MIN
from mix.consort_actuators import instrument_actuator_names
from mix.consort_descriptor import Consort, ConsortVoice
from mix.instrument_mix import InstrumentMix, load_instrument_mix

_KEYBOARD_UNDER_DB: float = -6.0


@dataclass(frozen=True)
class DerivedBalance:
    """Each voice's render mix, static level seat and duck, voice-index-ordered."""
    mixes: tuple[InstrumentMix, ...]
    levels: tuple[float, ...]
    ducks: tuple[bool, ...]


def derive_balance(consort: Consort, bodies: tuple[tuple[int, ...], ...]) -> DerivedBalance:
    """The consort's mixes, levels and ducks under the accompaniment rule (module docstring)."""
    keyboards: list[tuple[int, ...]] = [
        body for body in bodies if len(instrument_actuator_names(consort.voices[body[0]].instrument)) > 1]
    assert len(bodies) == 1 or len(keyboards) <= 1, (
        f"consort {consort.name!r} binds {len(keyboards)} keyboards "
        f"{[consort.voices[body[0]].instrument for body in keyboards]} beside other instruments; the "
        f"balance rule (render_mix.md section 5.3) defines one keyboard accompanying solo instruments, "
        f"not which of two accompanies. Bind one keyboard, or ask the operator for a rule")
    accompanying: tuple[int, ...] = keyboards[0] if len(bodies) > 1 and keyboards else ()
    return DerivedBalance(
        mixes=tuple(_voice_mix(consort, voice, voice.index in accompanying) for voice in consort.voices),
        levels=tuple(_voice_level(consort, voice, voice.index in accompanying) for voice in consort.voices),
        ducks=tuple(not accompanying or voice.index in accompanying for voice in consort.voices))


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


def _voice_level(consort: Consort, voice: ConsortVoice, accompanies: bool) -> float:
    """B2: the voice's authored seat, under by the accompaniment step when it accompanies."""
    level: float = voice.level_db + (_KEYBOARD_UNDER_DB if accompanies else 0.0)
    assert level >= DUCK_DB_MIN, (
        f"consort {consort.name!r} voice {voice.index}: its seat {voice.level_db} dB with the "
        f"accompaniment's {_KEYBOARD_UNDER_DB} dB lands at {level}, below the mix floor {DUCK_DB_MIN}; "
        f"raise the authored level_db")
    return level
