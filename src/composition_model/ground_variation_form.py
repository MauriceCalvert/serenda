"""Choose the literal bass cycle and its physical octave for a ground variation."""

from fractions import Fraction
from random import Random

from common.domain import ResolvedBrief, Scoring
from common.domain_ground import PlannedGround
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import MINOR_SCALE_ST, parse_key


_CYCLE_BARS = 4
_CYCLE_COUNTS = (7, 8, 9)
_FORM_SALT = 481737
BODY_BARS_RANGE = (min(_CYCLE_COUNTS) * _CYCLE_BARS, max(_CYCLE_COUNTS) * _CYCLE_BARS)

def cycle_count(seed: int) -> int:
    return Random(seed + _FORM_SALT).choice(_CYCLE_COUNTS)


def ground_for(*, brief: ResolvedBrief, bar: Fraction, voice: int, scoring: Scoring) -> PlannedGround:
    tonic_pc, mode = parse_key(key=brief.home_key)
    degrees = brief.ground_degrees
    assert mode == "minor", "this descending ground requires a minor home key"
    assert len(degrees) == _CYCLE_BARS and degrees[0] == 1 and all(
        a > b for a, b in zip(degrees[1:], degrees[2:])
    ), "declare a four-bar descending ground beginning on the tonic"
    offsets = (0, *(MINOR_SCALE_ST[d - 1] - PITCH_CLASSES for d in degrees[1:]))
    low, high = scoring.voice_compass()[voice]
    seats = [tonic for tonic in range(low, high + 1) if tonic % PITCH_CLASSES == tonic_pc
             and low <= tonic + min(offsets)]  # lawcheck: L028 -- octave-class seat
    assert seats, f"ground {degrees} cannot fit the foundation compass {low}..{high} in {brief.home_key}"
    tonic = min(seats, key=lambda pitch: abs(2 * pitch - low - high))
    return PlannedGround(voice=voice, start=bar * len(degrees), period=bar * len(degrees),
                         cycles=cycle_count(brief.seed) - 1,
                         motif=tuple((index * bar, bar, tonic + step) for index, step in enumerate(offsets)))
