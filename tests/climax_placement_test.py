"""The mined climax-placement law, and the guards that keep it from becoming a currency change.

The inventions place their intensity peak at or just after the TONAL FAR POINT, as a texture event
inside the unbroken span. `climax_block` answers only WHERE. These check the law, the tie rule the
dossier's wording dictates ("at or just AFTER"), and the two refusals -- an over-long block and a
piece that never leaves home -- both of which must yield None rather than a wrong placement.
"""
import pytest

from planner.climax_placement import CLIMAX_MAX_BARS, climax_block, fifths_distance

_JOURNEY: list[tuple[int, str]] = [(1, "C"), (5, "G"), (9, "Am"), (13, "Eb"), (17, "C")]


def check_fifths_distance_measures_the_short_way_round():
    assert fifths_distance(key="C", home="C") == 0
    assert fifths_distance(key="G", home="C") == 1          # the dominant
    assert fifths_distance(key="F", home="C") == 1          # the subdominant, the other way
    assert fifths_distance(key="Eb", home="C") == 3         # the flat-side far point
    assert fifths_distance(key="F#", home="C") == 6         # the tritone, the furthest there is
    assert fifths_distance(key="Am", home="C") == 3, (
        "mode is not part of the measure -- A minor is read at A's own remove")


def check_climax_lands_on_the_tonal_far_point():
    """Eb at bar 13 is 3 fifths out, further than G (1) or Am (3, but earlier)."""
    blocks = [(1, 4, "D.trade"), (5, 4, "D.sequence.up"), (9, 4, "D.modulate"), (13, 4, "D.sequence.down"), (17, 4, "D.close")]
    assert climax_block(blocks=blocks, key_journey=_JOURNEY, home="C") == 3


def check_ties_go_to_the_later_block():
    """The law is 'at or just AFTER' the far point, so when a key is held across several blocks
    the climax is the LAST of them -- the arrival is not the peak."""
    journey = [(1, "C"), (5, "Eb")]
    blocks = [(1, 4, "D.trade"), (5, 4, "D.sequence.up"), (9, 4, "D.sequence.down")]
    assert climax_block(blocks=blocks, key_journey=journey, home="C") == 2


def check_over_long_block_is_declined_not_trimmed():
    """A ground-length block is not a climax PANEL. Halving its currency for nineteen bars would
    state a new prevailing speed; trimming it would split a walked device span and break the
    device chain's recoverability. It must decline."""
    blocks = [(1, 4, "D.trade"), (5, CLIMAX_MAX_BARS + 1, "D.sequence.up")]
    journey = [(1, "C"), (5, "Eb")]
    assert climax_block(blocks=blocks, key_journey=journey, home="C") is None


def check_a_piece_that_never_leaves_home_has_no_climax():
    """None is a real answer: no departure, no far point, so one uniform currency throughout."""
    blocks = [(1, 4, "D.trade"), (5, 4, "D.sequence.up")]
    assert climax_block(blocks=blocks, key_journey=[(1, "C")], home="C") is None


def check_empty_tiling_is_rejected():
    with pytest.raises(AssertionError):
        climax_block(blocks=[], key_journey=_JOURNEY, home="C")
