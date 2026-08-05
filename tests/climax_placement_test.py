"""The mined climax-placement law, and the guards that keep it from becoming a currency change.

The inventions place their intensity peak at or just after the TONAL FAR POINT, as a texture event
inside the unbroken span. `climax_block` answers only WHERE. These check the law, the tie rule the
dossier's wording dictates ("at or just AFTER"), and the two refusals -- an over-long block and a
piece that never leaves home -- both of which must yield None rather than a wrong placement.
"""
import pytest

from planner.climax_placement import (
    CLIMAX_MAX_BARS,
    LIQUIDATION_MAX_BARS,
    climax_block,
    fifths_distance,
    liquidation_block,
)

_JOURNEY: list[tuple[int, str]] = [(1, "C"), (5, "G"), (9, "Am"), (13, "Eb"), (17, "C")]
_TOTAL: int = 24


def check_fifths_distance_measures_the_short_way_round():
    assert fifths_distance(key="C", home="C") == 0
    assert fifths_distance(key="G", home="C") == 1          # the dominant
    assert fifths_distance(key="F", home="C") == 1          # the subdominant, the other way
    assert fifths_distance(key="Eb", home="C") == 3         # the flat-side far point
    assert fifths_distance(key="F#", home="C") == 6         # the tritone, the furthest there is
    assert fifths_distance(key="Am", home="C") == 3, (
        "mode is not part of the measure -- A minor is read at A's own remove")


def check_climax_lands_on_the_tonal_far_point():
    """Eb at bar 13 is 3 fifths out, further than G (1) or Am (3, but earlier). Block 3 ends at
    bar 16 of 24 = 0.667 of the span, inside the closing bound."""
    blocks = [(1, 4, "D.trade"), (5, 4, "D.sequence.up"), (9, 4, "D.modulate"), (13, 4, "D.sequence.down"), (17, 4, "D.close")]
    assert climax_block(blocks=blocks, key_journey=_JOURNEY, home="C", total_bars=_TOTAL) == 3


def check_ties_go_to_the_later_block():
    """The law is 'at or just AFTER' the far point, so when a key is held across several blocks
    the climax is the LAST of them -- the arrival is not the peak."""
    journey = [(1, "C"), (5, "Eb")]
    blocks = [(1, 4, "D.trade"), (5, 4, "D.sequence.up"), (9, 4, "D.sequence.down")]
    assert climax_block(blocks=blocks, key_journey=journey, home="C", total_bars=_TOTAL) == 2


def check_over_long_block_is_declined_not_trimmed():
    """A ground-length block is not a climax PANEL. Halving its currency for nineteen bars would
    state a new prevailing speed; trimming it would split a walked device span and break the
    device chain's recoverability. It must decline."""
    blocks = [(1, 4, "D.trade"), (5, CLIMAX_MAX_BARS + 1, "D.sequence.up")]
    journey = [(1, "C"), (5, "Eb")]
    assert climax_block(blocks=blocks, key_journey=journey, home="C", total_bars=_TOTAL) is None


def check_a_climax_in_the_closing_region_is_declined():
    """The 2026-08-05 ear ruling, as a checker. The mined climax ends by 0.75 of the span at the
    latest; past that the piece is liquidating, and a currency spike there arrives as a cadenza a
    bar before the close ("too rushed ... it needs to slow down into the cadence"). Falsifiable:
    the same block inside the bound IS selected, so this is the position test and nothing else."""
    journey = [(1, "C"), (25, "Eb")]
    late = [(1, 24, "D.trade"), (25, 2, "D.modulate")]          # ends b26 of 28 = 0.929
    assert climax_block(blocks=late, key_journey=journey, home="C", total_bars=28) is None
    early = [(1, 10, "D.trade"), (11, 2, "D.modulate")]          # ends b12 of 28 = 0.429
    assert climax_block(
        blocks=early, key_journey=[(1, "C"), (11, "Eb")], home="C", total_bars=28) == 1


def check_a_piece_that_never_leaves_home_has_no_climax():
    """None is a real answer: no departure, no far point, so one uniform currency throughout."""
    blocks = [(1, 4, "D.trade"), (5, 4, "D.sequence.up")]
    assert climax_block(
        blocks=blocks, key_journey=[(1, "C")], home="C", total_bars=_TOTAL) is None


def check_empty_tiling_is_rejected():
    with pytest.raises(AssertionError):
        climax_block(blocks=[], key_journey=_JOURNEY, home="C", total_bars=_TOTAL)
    with pytest.raises(AssertionError):
        liquidation_block(blocks=[])


# --- the terminal liquidation ----------------------------------------------------------------

def check_liquidation_takes_the_last_block():
    """The cadence bars are reserved out of the tiling upstream, so the last block is the bar or
    bars immediately before the close -- no position test is needed or wanted."""
    blocks = [(1, 19, "D.trade"), (20, 3, "D.sequence.up"), (23, 2, "D.modulate")]
    assert liquidation_block(blocks=blocks) == 2


def check_a_ground_length_last_block_is_declined():
    """A liquidation is "the final 1-3 bars". If the walk ends on the ground device, collapsing
    nineteen bars would restate the prevailing density rather than close with it."""
    blocks = [(1, 3, "D.sequence.up"), (4, LIQUIDATION_MAX_BARS + 1, "D.trade")]
    assert liquidation_block(blocks=blocks) is None
