"""The walking-bass FRAME (design_fortspinnung.md S8.13.1): the copy-level recurrence (critique B5), the parts (the
foundation walks, two run parts, a four-part weave's resting part), the next entry and its rest, the aims, and the
CONTEXT -- planned material sounding inside the episode stays fixed and its part begins where it ends."""
import random
from dataclasses import replace
from fractions import Fraction

from tests.weave_walk_fixture import note, walk_context, walk_frame, walk_plan
from weave.weave_complex import example_b
from weave.weave_walk_frame import copy_offsets, fold
from weave.weave_walk_frame_build import _resting

F = Fraction


def _ep(progression: tuple[int, ...], step: int = 0):
    return replace(walk_plan(progression=progression).episodes[0], sequence_step=step,
                   bars=len(progression) // 2)


def check_fold_keeps_a_diatonic_interval_within_a_fourth() -> None:
    assert [fold(d) for d in (-4, -3, 0, 3, 4, 5, 6, 7)] == [3, -3, 0, 3, -3, -2, -1, 0]


def check_copy_offsets_follow_the_folded_root_motion() -> None:
    assert copy_offsets(_ep((1, 6, 4, 5)), 0) == (0, -2, -4, -3)
    assert copy_offsets(_ep((1, 6, 4, 5)), 1) == (-2, -4, -3)          # an episode starting in its second half


def check_a_planned_sequence_rules_its_bar_seams_while_the_roots_agree() -> None:
    assert copy_offsets(_ep((1, 2, 4, 5), step=3), 0) == (0, 1, 3, 4)  # bar 2 at sequence_offset(3, 1) = 3
    assert copy_offsets(_ep((1, 2, 5, 6), step=3), 0) == (0, 1, 4, 5)  # roots disagree: the folded motion rules


def check_no_copy_level_leaps_a_seventh_from_its_neighbour() -> None:
    rng = random.Random(7)
    for _ in range(200):
        hp = tuple(rng.randint(1, 7) for _ in range(6))
        offs = copy_offsets(_ep(hp), 0)
        assert all(abs(b - a) <= 3 for a, b in zip(offs, offs[1:])), (hp, offs)


def check_the_parts_entry_rest_and_aims() -> None:
    fr = walk_frame()
    assert (fr.foundation, fr.run_parts, fr.resting, fr.entering) == (2, (0, 1), None, 0)
    assert fr.rest_mode == "beat" and not fr.own_entry_next
    assert dict(fr.aim) == {0: 69, 1: 64, 2: 45}
    assert fr.halves == (F(2), F(5, 2), F(3), F(7, 2))


def check_the_idiom_names_the_rest() -> None:
    assert walk_frame(plan=walk_plan(idiom="wtc4")).rest_mode == "episode"


def check_planned_material_inside_the_episode_is_fixed_context() -> None:
    held = note(1, 69, F(2), F(3, 4))                                  # a follower's tail into the episode
    fr = walk_frame(notes=walk_context() + [held])
    assert fr.free_at[1] == F(11, 4) and fr.free_at[0] == F(2)
    assert held in fr.before and fr.last_pitch[1] == 69


def check_a_four_part_weave_rests_the_entering_upper_part_else_the_longest_silent() -> None:
    cx = replace(example_b(), lines=example_b().lines[:3])               # three lines over four parts, 3 the foundation
    free = {0: F(2), 1: F(5, 2), 2: F(3), 3: F(2)}
    assert _resting(cx, 1, free) == 1
    assert _resting(cx, 3, free) == 0
    assert _resting(cx, None, free) == 0
