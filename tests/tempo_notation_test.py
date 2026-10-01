"""theory.tempo_notation.felt_beat_length: the felt beat the phrase breath is sized in (stage BR) -- `metronome_unit`
read as a length. A dotted crotchet in a compound /8 metre, 3/8 included (his ear: one-in-a-bar); a minim alla breve;
else a crotchet. Expected lengths written by hand; a metre `metronome_unit` refuses is refused. E008: no past output.
"""
from fractions import Fraction

import pytest

from theory.tempo_notation import felt_beat_length


@pytest.mark.parametrize(("metre", "felt"), [
    ((3, 8), Fraction(3, 8)), ((6, 8), Fraction(3, 8)), ((9, 8), Fraction(3, 8)), ((12, 8), Fraction(3, 8)),
    ((2, 2), Fraction(1, 2)),
    ((2, 4), Fraction(1, 4)), ((3, 4), Fraction(1, 4)), ((4, 4), Fraction(1, 4)),
])
def check_the_felt_beat_of_each_metre(metre: tuple[int, int], felt: Fraction) -> None:
    assert felt_beat_length(metre) == felt


def check_3_8_is_felt_one_in_a_bar() -> None:
    """3/8 is the felt-beat question, not the notated one: its felt beat is the whole bar, never a quaver."""
    assert felt_beat_length((3, 8)) == Fraction(3, 8) != Fraction(1, 8)


@pytest.mark.parametrize("metre", [[3, 4], (3,), (3, 4, 1)])
def check_a_metre_metronome_unit_refuses_is_refused(metre: object) -> None:
    with pytest.raises(AssertionError, match="metre must be a"):
        felt_beat_length(metre)  # type: ignore[arg-type]
