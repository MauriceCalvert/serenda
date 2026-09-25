"""Checks for `publisher.key_evenness` -- how evenly a sampled instrument sounds from key to key.

The positives: an even rank reads even; a register trend that arrives as a STAIRCASE (one sample
every two keys, as the VCSL tenor recorder climbs 11 dB an octave) reads as a trend with no jumps;
the trend is reported in dB per octave and across the compass. The reject fixtures (E007): a
sample 3 dB hot inside a flat rank MUST read as artefact jumps at both its boundaries, the same
sample on a staircase must too, and a compass with a hole, a silent key or a single key is refused.
"""
import math

import pytest

from publisher.key_evenness import (
    JUMP_DB, VERDICT_EVEN, VERDICT_JUMPS, VERDICT_TREND, key_evenness,
)

_LOW: int = 48
_KEYS: range = range(_LOW, _LOW + 25)                       # two octaves and a key
_FLAT: dict[int, float] = {k: -20.0 for k in _KEYS}
# One sample every two keys, each sample 1.8 dB above the last: 10.8 dB an octave, as a staircase.
_STAIRCASE: dict[int, float] = {k: -30.0 + 1.8 * ((k - _LOW) // 2) for k in _KEYS}


def check_an_even_rank_reads_even() -> None:
    reading = key_evenness(_FLAT)
    assert (reading.verdict, reading.spread_db, reading.jumps) == (VERDICT_EVEN, 0.0, ())
    assert (reading.low_key, reading.high_key) == (_LOW, _LOW + 24)


def check_a_staircase_trend_reads_as_a_trend_not_as_jumps() -> None:
    """HOLD: every boundary steps 1.8 dB, but the trend itself moves 0.9 dB a semitone, so no
    step is more than a key's worth of trend away from it."""
    reading = key_evenness(_STAIRCASE)
    assert reading.verdict == VERDICT_TREND and reading.jumps == ()
    assert 10.0 < reading.trend_db_per_octave < 11.5
    assert 20.0 < reading.trend_span_db < 23.0


def check_a_hot_sample_in_a_flat_rank_reads_as_two_jumps() -> None:
    """REJECT: keys 60-61 (one sample) 3 dB above the rank: a jump into it and out of it."""
    hot: dict[int, float] = {k: v + (3.0 if k in (60, 61) else 0.0) for k, v in _FLAT.items()}
    reading = key_evenness(hot)
    assert reading.verdict == VERDICT_JUMPS
    assert [(j.low_key, j.high_key) for j in reading.jumps] == [(59, 60), (61, 62)]
    assert [j.step_db for j in reading.jumps] == [3.0, -3.0]


def check_a_hot_sample_on_a_staircase_is_still_a_jump() -> None:
    """REJECT: the trend does not excuse a sample 3 dB off its own line."""
    hot: dict[int, float] = {k: v + (3.0 if k in (60, 61) else 0.0) for k, v in _STAIRCASE.items()}
    reading = key_evenness(hot)
    assert reading.verdict == VERDICT_JUMPS
    assert all(abs(j.excess_db) > JUMP_DB for j in reading.jumps)
    assert (59, 60) in [(j.low_key, j.high_key) for j in reading.jumps]


def check_a_step_just_inside_the_bar_is_not_a_jump() -> None:
    lifted: dict[int, float] = {k: v + (JUMP_DB - 0.1 if k >= 60 else 0.0) for k, v in _FLAT.items()}
    assert key_evenness(lifted).jumps == ()


@pytest.mark.parametrize("loudness", [
    {k: -20.0 for k in _KEYS if k != 60},                   # a hole in the compass
    {k: (-math.inf if k == 60 else -20.0) for k in _KEYS},  # a silent key
    {60: -20.0},                                            # a single key
])
def check_refuses_a_compass_it_cannot_read(loudness: dict[int, float]) -> None:
    with pytest.raises(AssertionError):
        key_evenness(loudness)
