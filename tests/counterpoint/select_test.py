"""The selection layer scores a subject's HEAD for memorability (design S2).

Adapted from the old kopfmotiv scorer: shape is read on PITCH LEVELS, so a head that
varies its intervals, changes direction and leaps outranks a flat or one-interval head.
"""

from counterpoint.select import kopfmotiv_interest


def check_flat_head_scores_low() -> None:
    # A flat head floors near the adapted formula's minimum (no movement, no leap, no
    # reversals; only the "mixed" contour's 0.5 and the single 0-interval survive).
    assert kopfmotiv_interest([0, 0, 0, 0]) < 0.25, "a head that does not move must score dull"


def check_shapely_head_scores_high() -> None:
    # up a fourth, down a step, up a third, down a fourth: variety, reversals, a leap.
    assert kopfmotiv_interest([0, 3, 2, 4, 0]) > 0.6


def check_shape_outranks_stasis() -> None:
    shapely = kopfmotiv_interest([0, 4, 1, 5, 2])
    monotone = kopfmotiv_interest([0, 1, 2, 3, 4])   # rising scale: no reversal, one interval
    assert shapely > monotone


def check_pitch_levels_not_degrees() -> None:
    # A descending fifth (levels fall) must not read as an ascending step: scoring on
    # levels is the whole point of the adaptation.
    descending = kopfmotiv_interest([0, -4, -2, -5], contour="descending")
    assert descending > 0.4, "a real descending leaping head is memorable"


def check_degenerate_lengths_are_safe() -> None:
    assert kopfmotiv_interest([]) == 0.0
    assert kopfmotiv_interest([3]) == 0.0


def check_band_normalisation_lets_long_heads_win() -> None:
    # The S11.6 length-bias fix: under per-head normalisation the 3-note up-leap-down
    # shape saturated (variety 2/2, one reversal 1/1 -> 0.875) and buried every longer
    # head; band normalisation makes a genuinely richer 5-note head outrank it.
    rich_five = kopfmotiv_interest([0, 3, 2, 4, 0])
    short_saturator = kopfmotiv_interest([0, 3, 2])
    assert rich_five > short_saturator, (
        "a rich 5-note head must outrank a trivially-saturating 3-note one"
    )


def check_dull_long_head_still_loses() -> None:
    # Length is only rewarded insofar as it buys real shape: a 5-note scale run
    # (one interval size, no reversal) must not outrank a shapely 3-note head.
    scale_run = kopfmotiv_interest([0, 1, 2, 3, 4])
    shapely_three = kopfmotiv_interest([0, 3, 2])
    assert shapely_three > scale_run
