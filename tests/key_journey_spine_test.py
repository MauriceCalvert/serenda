"""The planned-spine key journey (`key_journey_spine`, harmonic_journey_spine.md S4).

Falsifiable: the planned phase keys are placed at the covering block seams; a phase window that
falls entirely inside one block is NOT realized (the measured block-alignment limit).
"""

from composition_model.device_schedule_spine import key_journey_over_seams


def check_places_planned_keys_at_block_seams() -> None:
    blocks = [(1, 9, "D.solo"), (10, 9, "D.trade"), (19, 9, "D.sequence.up"), (28, 3, "D.close")]
    phase_keys = [(1, "C"), (10, "Am"), (19, "C")]
    kj = key_journey_over_seams(
        blocks=blocks, home="C", cadences=[], phase_keys=phase_keys,
    )
    assert kj == [(1, "C"), (10, "Am"), (19, "C")], kj


def check_key_changes_at_the_first_block_inside_the_phase_window() -> None:
    # Am planned at bar 12; the block starting at 13 falls in its window (13-18) -> Am realized there.
    blocks = [(1, 9, "D.solo"), (10, 3, "D.trade"), (13, 6, "D.sequence.up"), (19, 3, "D.close")]
    phase_keys = [(1, "C"), (12, "Am"), (19, "C")]
    kj = key_journey_over_seams(
        blocks=blocks, home="C", cadences=[], phase_keys=phase_keys,
    )
    assert kj == [(1, "C"), (13, "Am"), (19, "C")], kj


def check_phase_inside_a_single_block_is_not_realized() -> None:
    # one coarse block: the Am window (12-15) never coincides with a block start -> stays home.
    blocks = [(1, 30, "D.trade")]
    phase_keys = [(1, "C"), (12, "Am"), (16, "C")]
    kj = key_journey_over_seams(
        blocks=blocks, home="C", cadences=[], phase_keys=phase_keys,
    )
    assert kj == [(1, "C")], kj


def check_home_only_journey_stays_home() -> None:
    blocks = [(1, 9, "D.solo"), (10, 9, "D.trade")]
    kj = key_journey_over_seams(
        blocks=blocks, home="C", cadences=[], phase_keys=[(1, "C")],
    )
    assert kj == [(1, "C")], kj
