"""The free line's pitch steps (realizer.line_steps; docs/Tier3_Design/toccata.md S6d.3)."""
from __future__ import annotations

import pytest

from common.testing.dto_builders import a_slot
from realizer.line_steps import pos_sounding, sounding
from realizer.step_paths import step_path, step_paths
from realizer.step_turns import TURN_REACH, turn_sizes
from register.skeleton import key_pos_midi

_CM_V = a_slot(local_key="Cm", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}), raised_natural_pcs=frozenset({10}))
_CM_I = a_slot(local_key="Cm", numeral="i", root_pc=0, chord_pcs=frozenset({0, 3, 7}))


def check_step_path_lands_on_its_target_in_n_notes() -> None:
    for target in range(-6, 7):
        for n in range(1 if target == 0 else 2, 34):
            path = step_path(start=0, target=target, n=n)
            assert len(path) == n and path[0] == 0 and path[-1] == target, (target, n, path)


def check_step_path_moves_by_step_or_third_where_the_distance_allows() -> None:
    for target in range(-6, 7):
        for n in range(abs(target) + 1, 34):
            path = step_path(start=0, target=target, n=n)
            assert all(abs(b - a) <= 2 for a, b in zip(path, path[1:])), (target, n, path)


def check_step_path_turns_stay_inside_their_reach() -> None:
    path = step_path(start=0, target=0, n=32)
    assert max(path) - min(path) <= 2 * TURN_REACH


def check_no_two_turns_in_a_row_are_the_same_size() -> None:
    for wander in range(1, 30):
        sizes = turn_sizes(wander)
        assert sum(sizes) == wander and all(a != b for a, b in zip(sizes, sizes[1:])), (wander, sizes)
        assert max(sizes) <= TURN_REACH + TURN_REACH - 1, (wander, sizes)


def check_step_path_never_plays_a_stretch_three_times_running() -> None:
    """Three equal stretches in a row are the checker's literal repeat (an error)."""
    for n in (16, 24, 32):
        for start in (0, 3, 8):
            path = step_path(start=start, target=0, n=n)
            for width in (4, 6, 8):
                assert not any(path[e - width:e] == path[e - 2 * width:e - width] == path[e - 3 * width:e - 2 * width]
                               for e in range(3 * width, n + 1)), path


def check_step_paths_offer_a_turn_on_either_side_of_a_repeated_note() -> None:
    shapes = step_paths(start=0, target=0, n=8)
    assert {min(p) < 0 for p in shapes} == {True, False}, shapes


def check_step_path_refuses_a_one_note_path_off_its_target() -> None:
    with pytest.raises(AssertionError, match="one-note path"):
        step_path(start=0, target=2, n=1)


def check_a_position_sounds_the_slots_raised_natural() -> None:
    pm = key_pos_midi(key="Cm")
    b_flat = pos_sounding(pm=pm, slot=_CM_I, midi=70)        # B-flat 4, a natural of C minor
    assert sounding(pos=b_flat, pm=pm, slot=_CM_V) == 71     # over V it sounds the leading tone
    assert sounding(pos=b_flat, pm=pm, slot=_CM_I) == 70


def check_a_chromatic_pitch_has_no_position() -> None:
    with pytest.raises(AssertionError, match="no position"):
        pos_sounding(pm=key_pos_midi(key="Cm"), slot=_CM_I, midi=66)    # F-sharp: neither natural nor raised
