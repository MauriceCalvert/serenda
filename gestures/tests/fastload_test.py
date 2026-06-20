"""Guards for the 1/32 rhythm grid: binary + dotted, NO triplets (sec.6).

Falsifiable: dotted values must be exact on the grid (so they survive), and
triplets must be OFF it (so they are detected and excluded, never snapped to a
wrong binary value).
"""
from pipeline.bridge import rhythm_strings
from pipeline.fastload import is_on_grid, snap_to_grid


def check_dotted_values_are_on_the_grid() -> None:
    # dotted eighth (3/16), dotted quarter (3/8), 7/16, 32nd -- all exact on 1/32
    for value in (3 / 16, 3 / 8, 7 / 16, 1 / 32, 1 / 8, 1 / 4):
        assert is_on_grid(value), value
        assert abs(snap_to_grid(value) - value) < 1e-9, value


def check_triplets_are_off_the_grid_and_excluded() -> None:
    # the hard-learned point: triplets sit on no binary grid -> detected, dropped
    for value in (1 / 12, 1 / 24, 1 / 6, 1 / 3):
        assert not is_on_grid(value), value


def check_human_value_is_off_grid() -> None:
    # piece-21-style performance float -> not notated, excluded
    assert not is_on_grid(0.247395833333)


def check_dotted_rhythm_emits_dotted_string() -> None:
    # the payoff: a dotted-quarter + eighth head renders as 3/8, not 1/2
    assert rhythm_strings((snap_to_grid(3 / 8), snap_to_grid(1 / 8))) == ["3/8", "1/8"]
    assert rhythm_strings((snap_to_grid(3 / 16), snap_to_grid(1 / 16))) == ["3/16", "1/16"]
