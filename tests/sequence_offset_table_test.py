"""F5a sequence_offset_table (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6): `common.episode_transposition.
sequence_offset(step, unit)` against a table HAND-COMPUTED from the episode-transposition definition, so a fold bug
fails here before F5 (laps at the sequence offset, S8.5) ever reads it.

The definition (`episode_transposition` module docstring and `sequence_offset`'s): a step of 1 or 2 moves the line by
it every unit; the folded fifth (+-3) takes, each unit, whichever of the step and its octave complement (+3 / -4,
-3 / +4) leaves the cumulative offset nearer 0 -- for +3: 0, 3, -1, 2, -2, 1. The table below was written by hand from
that sentence (the -3 row is its mirror), never by calling the function.
"""
from collections.abc import Callable

from common.episode_transposition import sequence_offset

# step -> the line's cumulative offset at units 0..5.
HAND_TABLE: dict[int, tuple[int, ...]] = {
    -3: (0, -3, 1, -2, 2, -1),
    -2: (0, -2, -4, -6, -8, -10),
    -1: (0, -1, -2, -3, -4, -5),
    0: (0, 0, 0, 0, 0, 0),
    1: (0, 1, 2, 3, 4, 5),
    2: (0, 2, 4, 6, 8, 10),
    3: (0, 3, -1, 2, -2, 1),
}


def _disagreements(fold: Callable[..., int]) -> list[tuple[int, int, int, int]]:
    """(step, unit, table, fold) wherever *fold* departs from the hand table."""
    return [(step, unit, want, fold(step=step, unit=unit))
            for step, row in HAND_TABLE.items() for unit, want in enumerate(row)
            if fold(step=step, unit=unit) != want]


def check_sequence_offset_matches_the_hand_table() -> None:
    assert _disagreements(sequence_offset) == []


def check_a_fold_that_never_takes_the_complement_is_refused() -> None:
    # The F5a must-reject: a fold that stays on the near side once it reaches the fifth (+3, +3 where the definition
    # gives 0, +3, -1) -- the table refuses it at unit 2.
    def stuck(*, step: int, unit: int) -> int:
        return step * min(unit, 1) if abs(step) == 3 else step * unit

    found = _disagreements(stuck)
    assert (3, 2, -1, 3) in found and (-3, 2, 1, -3) in found


def check_an_unfolded_fifth_is_refused() -> None:
    def unfolded(*, step: int, unit: int) -> int:
        return step * unit

    assert {(step, unit) for step, unit, _w, _g in _disagreements(unfolded)} == {
        (s, u) for s in (-3, 3) for u in range(2, 6)}
