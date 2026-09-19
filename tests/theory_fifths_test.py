"""Falsifiable checks for the tree's one circle-of-fifths distance (`theory.fifths`).

The arithmetic moved down to `theory/` because the analysis layer needs it and may not
import the planner. Two things must hold: the closed form is the SAME measure the planner's
search gave (checked over every pitch-class pair against the definition, not against a
recorded answer), and `climax_placement.fifths_distance` still speaks its callers' key
names.
"""
from __future__ import annotations

import pytest

from planner.climax_placement import fifths_distance
from theory.fifths import fifths_distance_pc

_PITCH_CLASSES: int = 12
_SEMITONES_PER_FIFTH: int = 7


def _by_definition(pc: int, home_pc: int) -> int:
    """The shorter way round, found by searching -- the definition the closed form encodes."""
    steps = (pc - home_pc) % _PITCH_CLASSES
    found = [min(k, _PITCH_CLASSES - k) for k in range(_PITCH_CLASSES)
             if (k * _SEMITONES_PER_FIFTH) % _PITCH_CLASSES == steps]
    assert found, "every semitone offset is reachable by some number of fifths"
    return found[0]


def check_the_closed_form_is_the_definition_for_every_pair() -> None:
    for home_pc in range(_PITCH_CLASSES):
        for pc in range(_PITCH_CLASSES):
            assert fifths_distance_pc(pc=pc, home_pc=home_pc) == _by_definition(pc, home_pc)


def check_the_familiar_distances_from_C() -> None:
    """Dominant and subdominant are both 1; the tritone is 6; home is 0."""
    assert [fifths_distance_pc(pc=pc, home_pc=0) for pc in range(_PITCH_CLASSES)] == [
        0, 5, 2, 3, 4, 1, 6, 1, 4, 3, 2, 5]


def check_it_is_symmetric() -> None:
    for home_pc in range(_PITCH_CLASSES):
        for pc in range(_PITCH_CLASSES):
            assert (fifths_distance_pc(pc=pc, home_pc=home_pc)
                    == fifths_distance_pc(pc=home_pc, home_pc=pc))


def check_a_pitch_class_outside_the_octave_is_refused() -> None:
    with pytest.raises(AssertionError):
        fifths_distance_pc(pc=12, home_pc=0)
    with pytest.raises(AssertionError):
        fifths_distance_pc(pc=0, home_pc=-1)


def check_the_planner_wrapper_still_speaks_key_names() -> None:
    """Mode is deliberately not part of the measure: a relative minor sits where its major does."""
    assert fifths_distance(key="D", home="C") == 2
    assert fifths_distance(key="F#", home="C") == 6
    assert fifths_distance(key="Am", home="C") == 3
    assert fifths_distance(key="C", home="C") == 0
