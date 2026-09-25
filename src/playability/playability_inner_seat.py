"""The INNER SEAT's reach (prelude_voices.md S9 R8; S4.5 A4): an instrument's reach with every hand spanning
R8's span.

A texture preset that declares `inner_seat` seats an inner rank on a keyboard whose two hands hold three
lines between them, and R8 ruled the span that holding is judged at -- `common.constants_texture.R8_HAND_SPAN`,
the operator's (b), not the instrument file's own (harpsichord.yaml states 10, the general hand span every
other genre keeps). The plan's A4 row reads this reach (`body_can_hold` of the runner, the middle and the
principal); the close filter (ruling (i)) and the render read it from S3. The census tools read it too -- the
seat census's A4 and the finals census's R8 hold model -- so a census row and the plan row it predicts judge
one reach.

R8 is a KEYBOARD hand's span. A keyboard is an instrument declaring two or more actuators, its hands (the test
`mix.consort_stereo.is_keyboard` and the brief resolver read), and a hand reaches by `span`. Anything else is
refused by name, never handed a span it cannot use: a bow's string geometry or a wind's one breath has no hand
span, and the harp's single `span` actuator is its two hands' whole spread (38), not one hand's stretch.
"""
import dataclasses

from common.constants import INSTRUMENTS_DIR
from common.constants_texture import R8_HAND_SPAN
from playability.playability_reach_model import InstrumentReach
from playability.playability_schema_loader import load_instrument_reach

_HAND_METHOD: str = "span"   # the reach method of a keyboard hand (playability_reach_model.VALID_REACH_METHODS)
_KEYBOARD_HANDS_MIN: int = 2   # a keyboard declares two or more actuators, its hands (mix.consort_stereo.is_keyboard)


def inner_seat_reach(*, instrument: str) -> InstrumentReach:
    """*instrument*'s reach (its file stem under data/instruments/) with every hand's span set to R8's."""
    reach = load_instrument_reach(INSTRUMENTS_DIR / f"{instrument}.yaml")
    others = [(a.name, a.method) for a in reach.actuators if a.method != _HAND_METHOD]
    assert len(reach.actuators) >= _KEYBOARD_HANDS_MIN and not others, (
        f"inner_seat_reach: {instrument} declares {[(a.name, a.method) for a in reach.actuators]}; an inner seat "
        f"is a keyboard hand's -- {_KEYBOARD_HANDS_MIN} or more actuators, each a {_HAND_METHOD!r} hand -- and only "
        f"a keyboard hand has a span to set to R8's {R8_HAND_SPAN}. Seat the inner rank on a keyboard instrument")
    return dataclasses.replace(
        reach, actuators=tuple(dataclasses.replace(a, span=R8_HAND_SPAN) for a in reach.actuators))
