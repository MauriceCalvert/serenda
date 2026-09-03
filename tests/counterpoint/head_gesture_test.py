# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The character-first head selector (gesture-first sec 10 step 1): every pooled head is a RESOLVED
LEAP on a DISTINCTIVE rhythm -- the corpus shoulder, not the bland/uniform peak. Falsifiers: the
gate rejects a scale/neighbour shape and a uniform rhythm; the switch defaults to enumerated and
refuses a bad value."""

import os
import random
from fractions import Fraction

import pytest

from counterpoint.duration_window import default_window
from counterpoint.head_gesture import (
    _distinctive, _resolved_leap, gesture_head_pool, head_source_mode, set_head_source_mode,
)

_E = Fraction(1, 8)
_S = Fraction(1, 16)
_Q = Fraction(1, 4)


@pytest.fixture(autouse=True)
def _reset_mode():
    yield
    os.environ.pop("SG_HEAD_SOURCE", None)


def check_every_pool_head_is_a_resolved_leap_on_a_distinctive_rhythm() -> None:
    pool = gesture_head_pool(window=default_window(), start_degree=1, rng=random.Random(1000))
    assert pool, "the gesture pool must not be empty"
    for h in pool:
        assert _resolved_leap(h.pitch_levels), f"non-resolved-leap head: {h.pitch_levels}"
        assert _distinctive(h.durations), f"uniform-rhythm head: {h.durations}"


def check_resolved_leap_gate_rejects_scale_and_neighbour_admits_recovered_leap() -> None:
    assert not _resolved_leap((0, 1, 2)), "an ascending scale is not a resolved leap"
    assert not _resolved_leap((0, -1, 0)), "a neighbour is not a resolved leap"
    assert not _resolved_leap((0, 3, 5)), "a leap that continues (arpeggio) is not RESOLVED"
    assert _resolved_leap((0, 3, 2)), "a 4th up then a step down IS a resolved leap"
    assert _resolved_leap((0, 7, 6)), "an octave then a step down IS a resolved leap"
    assert _resolved_leap((0, -3, -2)), "a 4th down then a step up IS a resolved leap"


def check_distinctive_rejects_uniform_admits_long_first() -> None:
    assert not _distinctive((_E, _E, _E)), "an all-equal rhythm is the uniform mode, not distinctive"
    assert _distinctive((_Q, _S, _S)), "long-then-fast IS distinctive"
    assert _distinctive((_E, _S, _S)), "non-uniform IS distinctive"


def check_pool_spreads_across_note_counts() -> None:
    pool = gesture_head_pool(window=default_window(), start_degree=1, rng=random.Random(7))
    lengths = {len(h.pitch_levels) for h in pool}
    assert len(lengths) >= 2, f"the pool collapsed onto one length: {lengths}"


def check_switch_defaults_enumerated_and_refuses_bad() -> None:
    assert head_source_mode() == "enumerated", "the enumerated pool is the untouched default"
    set_head_source_mode("gesture")
    assert head_source_mode() == "gesture"
    with pytest.raises(AssertionError):
        set_head_source_mode("bogus")
    set_head_source_mode("enumerated")
    assert head_source_mode() == "enumerated"
