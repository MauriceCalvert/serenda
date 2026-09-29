"""Checks for `string_left_ringing`: does the note the bow leaves go on sounding UNDER the
next one?

The predicate the render's ring stands on (render_mix.md section 5.1). A bowed note rings on
after the bow crosses to a HIGHER string -- the bass under a broken chord, the sound of two
voices in one line. It does not ring when the bow stays on its string, when the hand merely
shifts along it, or when the bow crosses DOWN (that tail sits on top of the line, and the
operator heard it as mush and electronic chorus, 2026-09-18). The falsifiable half is those
three refusals, on the instrument's own authored string set."""
from playability.playability_string_geometry import (
    StringGeometry, string_index, string_left_ringing)

# The cello's authored set (data/instruments/cello.yaml): four strings a fifth apart,
# the hand covering a minor third (finger_reach 0..3) and shifting up to 14 semitones.
_CELLO: StringGeometry = StringGeometry(
    strings=(("C2", 36), ("G2", 43), ("D3", 50), ("A3", 57)),
    max_position=14,
    finger_reach=(0, 1, 2, 3),
    combinable=(frozenset({"C2", "G2"}), frozenset({"G2", "D3"}), frozenset({"D3", "A3"})),
    max_gap=1,
)


def check_the_string_is_the_highest_one_that_reaches() -> None:
    assert string_index(36, _CELLO) == 0 and string_index(42, _CELLO) == 0   # the C string
    assert string_index(43, _CELLO) == 1 and string_index(49, _CELLO) == 1   # the G string
    assert string_index(55, _CELLO) == 2                                      # G3, on D
    assert string_index(57, _CELLO) == 3 and string_index(71, _CELLO) == 3   # the A string


def check_a_bass_note_rings_under_the_figure_above_it() -> None:
    # The musical positive: the arpeggio the operator could not hear the bow move in. The
    # bass note is left on a lower string and sounds under the notes above it.
    assert string_left_ringing(first=41, second=53, geometry=_CELLO)   # C string -> D string
    assert string_left_ringing(first=53, second=60, geometry=_CELLO)   # D string -> A string
    assert string_left_ringing(first=36, second=48, geometry=_CELLO)   # C2 under C3


def check_a_step_on_one_string_does_not_ring() -> None:
    # REJECTED: the finger stops the string the bow is already sounding.
    assert not string_left_ringing(first=50, second=52, geometry=_CELLO)
    assert not string_left_ringing(first=57, second=57, geometry=_CELLO)


def check_a_shift_along_one_string_does_not_ring() -> None:
    # REJECTED: a leap the hand takes by shifting -- the bow never left the string.
    assert not string_left_ringing(first=57, second=64, geometry=_CELLO)
    assert not string_left_ringing(first=60, second=71, geometry=_CELLO)


def check_crossing_down_does_not_ring() -> None:
    # REJECTED, and this is the operator's ear (2026-09-18, "mushy ... the other strings
    # sound like an electronic synthesiser"): a ring left ABOVE the line smears it.
    assert not string_left_ringing(first=60, second=53, geometry=_CELLO)
    assert not string_left_ringing(first=53, second=41, geometry=_CELLO)
