"""Checks for where a recorded note starts to speak and how loud it plays from there
(`publisher.sample_level`) -- what a generated patch starts each region at and levels it by.

A take that leans in for 300 ms before its body must start a fixed pre-roll before the body, not at
the file's start (a 100 ms note off the start plays almost nothing), and its level is what the
first fraction of a second plays, not the whole file."""
import numpy as np
import pytest

from publisher.sample_level import played_level, speaks_at

_RATE: int = 44100


def _take(quiet_s: float, body_s: float) -> np.ndarray:
    """A take that sits 40 dB under its body for *quiet_s*, then plays its body."""
    t: np.ndarray = np.arange(int((quiet_s + body_s) * _RATE)) / _RATE
    envelope: np.ndarray = np.where(t < quiet_s, 0.01, 1.0)
    return (envelope * np.sin(2 * np.pi * 220.0 * t)).astype(np.float32)


def check_a_region_starts_its_pre_roll_before_the_body() -> None:
    start: int = speaks_at(_take(0.3, 1.0), _RATE, pre_roll_s=0.08)
    assert abs(start / _RATE - (0.3 - 0.08)) <= 0.02, f"starts at {start / _RATE:.3f} s"


def check_a_take_that_speaks_at_once_starts_at_its_start() -> None:
    assert speaks_at(_take(0.0, 1.0), _RATE, pre_roll_s=0.08) == 0


def check_the_level_is_read_over_the_window_from_the_start() -> None:
    take: np.ndarray = _take(0.3, 1.0)
    body: float = played_level(take, _RATE, offset=int(0.4 * _RATE), window_s=0.15)
    assert abs(body - 20.0 * np.log10(1.0 / np.sqrt(2.0))) < 0.1, "a unit sine's RMS"
    assert played_level(take, _RATE, offset=0, window_s=0.15) < body - 35.0, "the lean-in"


def check_nothing_to_play_is_refused() -> None:
    # MUST-REJECT: a region that starts past its sample's end has no level to match.
    with pytest.raises(AssertionError, match="nothing to play"):
        played_level(_take(0.0, 0.1), _RATE, offset=_RATE, window_s=0.15)
