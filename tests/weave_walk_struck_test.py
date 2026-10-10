"""Bob's GRIND cost (``weave.weave_walk_struck``, design_fortspinnung.md S8.14.16): an upper note struck with a walk seat
a second, seventh or ninth from it costs one; a held upper note (Bach's suspension), a consonance and a clash off the
seat cost nothing."""
from fractions import Fraction as F

from common.domain import Note
from weave.weave_walk_struck import struck_on_seats


def _n(pitch: int, onset: F, duration: F = F(1, 8), voice: int = 0) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, local_key="C")


SEATS: list[Note] = [_n(48, F(0), voice=3), _n(52, F(1, 2), voice=3)]          # C3 on beat 1, E3 on beat 3


def check_a_ninth_and_a_seventh_struck_with_the_seat_each_cost_one() -> None:
    # D5 over C3 (a ninth) on beat 1; D#4 over E3 (a major seventh) on beat 3 -- Bob's shape, an appoggiatura
    assert struck_on_seats(SEATS, [_n(74, F(0)), _n(72, F(1, 8)), _n(63, F(1, 2), voice=1)]) == 2


def check_a_held_dissonance_a_consonance_and_an_off_seat_clash_cost_nothing() -> None:
    held = _n(62, F(-1, 8), duration=F(1, 4))      # D4 tied over the seat: the suspension's shape, not struck
    assert struck_on_seats(SEATS, [held]) == 0
    assert struck_on_seats(SEATS, [_n(64, F(0)), _n(67, F(0), voice=1), _n(71, F(1, 2))]) == 0   # E4, G4; B4 over E3
    assert struck_on_seats(SEATS, [_n(49, F(1, 8)), _n(74, F(1, 4))]) == 0                       # not on a seat


def check_every_upper_part_struck_dissonant_counts() -> None:
    assert struck_on_seats(SEATS, [_n(62, F(0)), _n(71, F(0), voice=1)]) == 2                   # D4 and B4 over C3


def check_a_dissonance_doubled_in_octaves_over_a_walk_note_costs_one() -> None:
    """toccata_implement.md S4y (three-part Gm/1005 b16): E-flat5 and E-flat4 struck over a walking D3 cost one; a single
    passing dissonance, two different dissonant pitch classes, and a doubled consonance cost nothing (REJECT halves)."""
    from weave.weave_walk_struck import doubled_dissonance
    walk = [_n(50, F(3, 8), voice=2)]                                                    # D3, a passing note
    assert doubled_dissonance(walk, [_n(75, F(3, 8)), _n(63, F(3, 8), voice=1)]) == 1    # E-flat5, E-flat4
    assert doubled_dissonance(walk, [_n(75, F(3, 8))]) == 0, "a single passing dissonance is Bach's"
    assert doubled_dissonance(walk, [_n(75, F(3, 8)), _n(61, F(3, 8), voice=1)]) == 0, "E-flat and C-sharp: not doubled"
    assert doubled_dissonance(walk, [_n(74, F(3, 8)), _n(62, F(3, 8), voice=1)]) == 0, "D in octaves: a consonance"


def check_an_upper_note_under_the_walk_costs_one_each() -> None:
    """toccata_implement.md S4bb (three-part C/1002 b11): each upper note attacked below the sounding walk note costs one
    -- a bar's ten notes under the bass cost ten; a note above it, or attacked where no walk note sounds, costs nothing
    (REJECT halves)."""
    from weave.weave_walk_struck import under_walk
    walk = [_n(50, F(0), duration=F(1, 4), voice=2), _n(45, F(1, 4), duration=F(1, 4), voice=2)]   # D3, then A2
    assert under_walk(walk, [_n(38, F(0)), _n(34, F(1, 8)), _n(33, F(1, 4))]) == 3, "D2, A#1, A1 all under"
    assert under_walk(walk, [_n(62, F(0)), _n(57, F(1, 4))]) == 0, "D4 over D3, A3 over A2"
    assert under_walk(walk, [_n(30, F(1, 2))]) == 0, "no walk note sounds at beat 3"
