"""Falsifiable tests for the canon LOCK -- the co-design gate (finding #0136).

`lock_from_block` is the only place a canon's distance and interval are admitted,
and it exists to REFUSE: a non-octave interval, or a distance that does not match
the ground's period, makes a strict canon impossible, and L021 says that must
throw at source rather than compose a quietly-relaxed canon. Every reject below is
a brief that would otherwise have produced music.
"""

import pytest

from canon.canon_lock import lock_from_block
from common.domain_canon import CanonLock

_GOOD: dict = {"distance_bars": 4, "interval_semitones": -12}


def check_valid_block_locks() -> None:
    assert lock_from_block(block=_GOOD, ground_len=4) == CanonLock(
        distance_bars=4, interval_semitones=-12,
    )


def check_octave_above_locks() -> None:
    """The comes may shadow ABOVE as well as below; only the octave matters."""
    block: dict = {"distance_bars": 2, "interval_semitones": 12}
    assert lock_from_block(block=block, ground_len=2).interval_semitones == 12


def check_two_octaves_lock() -> None:
    block: dict = {"distance_bars": 2, "interval_semitones": -24}
    assert lock_from_block(block=block, ground_len=2).distance_bars == 2


@pytest.mark.parametrize("interval", [-7, -5, 1, 7, -13])
def check_non_octave_interval_is_refused(interval: int) -> None:
    """REJECT: a canon at any non-octave interval moves the derived voice's pitch
    classes out of the local scale, which no chromatic warrant licenses."""
    block: dict = {"distance_bars": 4, "interval_semitones": interval}
    with pytest.raises(AssertionError, match="multiple of 12"):
        lock_from_block(block=block, ground_len=4)


def check_unison_is_refused() -> None:
    """REJECT: interval 0 is not a canon, it is one voice doubled."""
    block: dict = {"distance_bars": 4, "interval_semitones": 0}
    with pytest.raises(AssertionError, match="non-zero"):
        lock_from_block(block=block, ground_len=4)


@pytest.mark.parametrize("ground_len", [1, 2, 3, 5, 8])
def check_distance_must_equal_the_ground_period(ground_len: int) -> None:
    """REJECT: with distance != ground period the comes replays its model over a
    DIFFERENT chord, and no subject admits a strict canon."""
    with pytest.raises(AssertionError, match="equal the ground's"):
        lock_from_block(block=_GOOD, ground_len=ground_len)


@pytest.mark.parametrize("distance", [0, -4, 2.0, True, "4"])
def check_bad_distance_is_refused(distance: object) -> None:
    """REJECT: external data is faulty until proven otherwise."""
    block: dict = {"distance_bars": distance, "interval_semitones": -12}
    with pytest.raises(AssertionError, match="positive whole number"):
        lock_from_block(block=block, ground_len=4)


@pytest.mark.parametrize("block", [
    None, [4, -12], "canon", {"distance_bars": 4},
    {"distance_bars": 4, "interval_semitones": -12, "extra": 1},
])
def check_malformed_block_is_refused(block: object) -> None:
    """REJECT: a `canon:` block that is not exactly the two locked numbers."""
    with pytest.raises(AssertionError):
        lock_from_block(block=block, ground_len=4)
