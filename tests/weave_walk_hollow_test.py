"""Bob's HOLLOW DOWNBEAT cost (``weave.weave_walk_hollow``, toccata_implement.md S4t): a walk seat on the bar's first
beat with every upper part sounding there on its pitch class costs one. REJECT halves: a third or a fifth among the
uppers, a seat off the bar line, and no upper sounding cost nothing."""
from fractions import Fraction as F

from common.domain import Note
from weave.weave_walk_hollow import hollow_downbeats


def _n(pitch: int, onset: F, duration: F = F(1, 8), voice: int = 0) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, local_key="C")


SEATS: list[Note] = [_n(48, F(0), voice=3), _n(52, F(1, 2), voice=3)]          # C3 on beat 1, E3 on beat 3
BAR: int = SEATS[0].onset.ticks


def check_bare_octaves_over_the_downbeat_seat_cost_one() -> None:
    assert hollow_downbeats(SEATS, [_n(60, F(0)), _n(72, F(0), voice=1)], bar_start=BAR) == 1     # C4, C5 over C3
    held = _n(72, F(-1, 4), duration=F(1, 2))                                                      # C5 held into it
    assert hollow_downbeats(SEATS, [held], bar_start=BAR) == 1


def check_a_full_sonority_an_off_bar_seat_and_silence_cost_nothing() -> None:
    assert hollow_downbeats(SEATS, [_n(60, F(0)), _n(64, F(0), voice=1)], bar_start=BAR) == 0     # C4 with E4
    assert hollow_downbeats(SEATS, [_n(64, F(1, 2)), _n(76, F(1, 2))], bar_start=BAR) == 0        # octaves on beat 3
    assert hollow_downbeats(SEATS, [], bar_start=BAR) == 0
    assert hollow_downbeats(SEATS[1:], [_n(60, F(0))], bar_start=BAR) == 0                        # no seat on beat 1
