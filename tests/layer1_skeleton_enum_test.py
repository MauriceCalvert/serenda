"""Tests for enumerate_harmonic_skeletons (layer1_harmony) -- the exhaustive
sweep axis of the DCP subject search.

The enumerator must return EXACTLY the set build_harmonic_skeleton can draw:
every drawn skeleton is a member (superset direction), every member obeys the
walk rules (tonic head, dominant tail, graph successors -- the falsifier
rejects a fabricated off-graph path), and the order is sorted-deterministic.
"""
import random

from common.domain import ResolvedBrief
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_harmony import (
    build_harmonic_skeleton,
    enumerate_harmonic_skeletons,
)
from theory.sg_constants import MAJOR_PROGRESSIONS

# 3 bars x half_bar in 4/4 = 6 slots -- the fugue-shaped frame the DCP sweep
# enumerates (57 skeletons); a_brief's default 2-slot frame is trivial.
_SIX_SLOT_BRIEF: ResolvedBrief = a_brief(
    subject_length_bars=3, harmonic_rhythm="half_bar",
)


def check_every_drawn_skeleton_is_enumerated() -> None:
    space: set[tuple[str, ...]] = set(enumerate_harmonic_skeletons(
        brief=_SIX_SLOT_BRIEF, length_bars=3,
    ))
    for seed in range(500):
        drawn: tuple[str, ...] = tuple(build_harmonic_skeleton(
            brief=_SIX_SLOT_BRIEF, length_bars=3, rng=random.Random(seed),
        ))
        assert drawn in space, (seed, drawn)


def check_members_obey_the_walk_rules() -> None:
    skeletons = enumerate_harmonic_skeletons(brief=_SIX_SLOT_BRIEF, length_bars=3)
    assert len(skeletons) > 1, skeletons
    for sk in skeletons:
        assert len(sk) == 6, sk
        assert sk[0] == "I", sk
        assert sk[-1] == "V", sk
        for cur, nxt in zip(sk[:-2], sk[1:-1]):
            assert nxt in MAJOR_PROGRESSIONS[cur], (sk, cur, nxt)


def check_rejects_off_graph_path() -> None:
    """Falsifier: a fabricated path breaking the progression graph is NOT in
    the enumerated space (I never proceeds to vii-diminished twice etc. --
    pick a successor pair absent from MAJOR_PROGRESSIONS)."""
    space: set[tuple[str, ...]] = set(enumerate_harmonic_skeletons(
        brief=_SIX_SLOT_BRIEF, length_bars=3,
    ))
    bogus: tuple[str, ...] = ("I", "I", "I", "I", "I", "V")
    if "I" in MAJOR_PROGRESSIONS.get("I", []):
        # If the graph ever allows I->I this fixture must be replaced; fail
        # loudly rather than silently passing a vacuous falsifier.
        assert False, "I->I became legal; pick a new off-graph fixture"
    assert bogus not in space, bogus


def check_enumeration_is_sorted_and_deterministic() -> None:
    first = enumerate_harmonic_skeletons(brief=_SIX_SLOT_BRIEF, length_bars=3)
    second = enumerate_harmonic_skeletons(brief=_SIX_SLOT_BRIEF, length_bars=3)
    assert first == second, "enumeration must be deterministic"
    assert first == sorted(first), "enumeration must be sorted"
    assert len(first) == len(set(first)), "enumeration must be duplicate-free"


def check_trivial_frames() -> None:
    two_slot: ResolvedBrief = a_brief()  # 2 bars x "bar" = 2 slots
    assert enumerate_harmonic_skeletons(brief=two_slot, length_bars=2) == [
        ("I", "V"),
    ]
