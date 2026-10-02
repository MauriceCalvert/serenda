"""episode.episode_pseudo_third.pseudo_third_admitted: Device D, the pseudo-third-voice swell (duetto_genre.md
S3.3a), doubles a line as a chord member IN ITS OWN PART, so it needs both exchanging parts able to sound two notes.

MUST REJECT: the doubling admitted on a single-line player (oboe_violone G/1000 b28-29 wrote violone tenths, Bob
2026-10-02); admitted on a keyboard hand with one exchanging part single-line; admitted off the knob or off the
10th exchange.
"""
from dataclasses import replace

from common.testing.dto_builders import a_instrument, a_scoring
from episode.episode_pseudo_third import pseudo_third_admitted

_HAND = replace(a_instrument(name="rh"), max_simultaneous=3)
_LINE = a_instrument(name="line", body="player_2")      # max_simultaneous 1: a single-line player
_KEYBOARD = a_scoring(assignments={0: _HAND, 1: replace(a_instrument(name="lh", sounding_low=29, sounding_high=65),
                                                        max_simultaneous=3)})
_SOLO_AND_HAND = a_scoring(assignments={0: _HAND, 1: _LINE})


def check_a_keyboard_on_the_tenth_exchange_admits_the_doubling() -> None:
    assert pseudo_third_admitted(wanted=True, exchange_interval=10, scoring=_KEYBOARD, voices=(0, 1))


def check_a_single_line_part_refuses_the_doubling() -> None:
    assert not pseudo_third_admitted(wanted=True, exchange_interval=10, scoring=_SOLO_AND_HAND, voices=(0, 1))
    assert not pseudo_third_admitted(wanted=True, exchange_interval=10, scoring=_SOLO_AND_HAND, voices=(1, 0))


def check_off_the_knob_or_the_tenth_nothing_doubles() -> None:
    assert not pseudo_third_admitted(wanted=False, exchange_interval=10, scoring=_KEYBOARD, voices=(0, 1))
    assert not pseudo_third_admitted(wanted=True, exchange_interval=12, scoring=_KEYBOARD, voices=(0, 1))
    assert not pseudo_third_admitted(wanted=True, exchange_interval=None, scoring=_KEYBOARD, voices=(0, 1))
