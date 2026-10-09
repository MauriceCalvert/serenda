"""Can one player's hands hold a retrieved final (cadence.final_hold; docs/Tier3_Design/toccata.md S6g.1)?"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

from cadence.final_hold import holdable
from playability.playability_body_reach import body_reach

_HANDS = body_reach(instrument="harpsichord", hand_span=12)
# The draw reads the body's WHOLE-COMPASS model (`playability_hand_reach.reach_bodies`): either hand reaches any key of
# one player's keyboard, so the answer cannot depend on the seat.
_KEYBOARD = dataclasses.replace(_HANDS, actuators=tuple(
    dataclasses.replace(a, lo=min(h.lo for h in _HANDS.actuators), hi=max(h.hi for h in _HANDS.actuators))
    for a in _HANDS.actuators))
_W = Fraction(1)


def _line(*pitches: int) -> tuple:
    return tuple((Fraction(i), _W, p) for i, p in enumerate(pitches))


def check_a_final_two_hands_hold_is_holdable() -> None:
    lines = (_line(72, 71), _line(67, 67), _line(64, 62), _line(48, 55))     # C5 G4 E4 C3, then B4 G4 D4 G3
    assert holdable(lines=lines, reach=_KEYBOARD)


def check_a_final_wider_than_two_hands_is_refused() -> None:
    """Gm/1005's bar 11, the must-reject: a right hand asked for A4-E-flat6 over a left hand asked for C3-A4."""
    lines = (_line(87), _line(84), _line(69), _line(48))
    assert not holdable(lines=lines, reach=_KEYBOARD)


def check_the_answer_holds_at_any_seat() -> None:
    """A whole-octave shift moves every pitch alike, so the draw may judge the unseated lines."""
    lines = (_line(72, 71), _line(67, 67), _line(64, 62), _line(48, 55))
    shifted = tuple(tuple((o, d, m + 12) for o, d, m in line) for line in lines)
    assert holdable(lines=shifted, reach=_KEYBOARD) == holdable(lines=lines, reach=_KEYBOARD)


def check_a_key_struck_while_another_part_holds_it_is_refused() -> None:
    """Capriccio D/1010 b40 (toccata.md S6cc): the alto holds F#4 and the top's run strikes it inside the hold --
    spans alone read [45, 52, 66, 66] as holdable; a unison struck together is one key, and passes."""
    alto = ((Fraction(0), Fraction(5, 16), 66),)
    top = ((Fraction(0), Fraction(1, 8), 62), (Fraction(1, 8), Fraction(1, 8), 66), (Fraction(1, 4), Fraction(1, 4), 69))
    low = ((Fraction(0), Fraction(1, 2), 52),)
    bass = ((Fraction(0), Fraction(1, 2), 45),)
    assert not holdable(lines=(top, alto, low, bass), reach=_KEYBOARD)
    unison = ((Fraction(0), Fraction(1, 2), 66),)
    assert holdable(lines=(unison, alto, low, bass), reach=_KEYBOARD), "struck together: one key"
