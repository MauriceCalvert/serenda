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


# --- the DRAWN final slot (operator ruling 2026-09-19, the .mid import) --------------------
# `draw_final` lifts the pinned final V so a GIVEN subject can bring its own close -- a tune
# that cadences onto its tonic has a harmony, and the engine already accepts exactly that on a
# 1-bar frame. The sweep keeps the pin, so these check both that the wider space is a strict
# SUPERSET (additive, never replacing) and that everything new in it is still a legal walk.

def check_drawing_the_final_slot_keeps_every_pinned_skeleton() -> None:
    pinned: set[tuple[str, ...]] = set(enumerate_harmonic_skeletons(
        brief=_SIX_SLOT_BRIEF, length_bars=3))
    drawn: set[tuple[str, ...]] = set(enumerate_harmonic_skeletons(
        brief=_SIX_SLOT_BRIEF, length_bars=3, draw_final=True))
    assert pinned <= drawn, "drawing the final slot LOST skeletons the pin produced"
    assert drawn > pinned, "drawing the final slot added nothing"


def check_every_drawn_final_skeleton_is_a_legal_walk() -> None:
    for skeleton in enumerate_harmonic_skeletons(
            brief=_SIX_SLOT_BRIEF, length_bars=3, draw_final=True):
        assert skeleton[0] == "I", f"{skeleton} does not open on the tonic"
        for before, after in zip(skeleton, skeleton[1:]):
            assert after in MAJOR_PROGRESSIONS[before], (
                f"{skeleton} steps {before} -> {after}, which the graph does not allow")


def check_a_drawn_final_slot_is_not_always_the_dominant() -> None:
    """The whole point: a subject may close on a chord other than V."""
    finals: set[str] = {s[-1] for s in enumerate_harmonic_skeletons(
        brief=_SIX_SLOT_BRIEF, length_bars=3, draw_final=True)}
    assert finals > {"V"}, f"the final slot is still only the dominant: {finals}"
    assert "I" in finals, "no skeleton cadences onto the tonic"


def check_the_two_slot_frame_opens_up_too() -> None:
    """A 2-slot frame short-circuits to [tonic, V] when pinned; drawn, it walks the graph."""
    brief: ResolvedBrief = a_brief(subject_length_bars=2, harmonic_rhythm="bar")
    assert enumerate_harmonic_skeletons(brief=brief, length_bars=2) == [("I", "V")]
    drawn = enumerate_harmonic_skeletons(brief=brief, length_bars=2, draw_final=True)
    assert ("I", "V") in drawn and len(drawn) == len(MAJOR_PROGRESSIONS["I"])


def check_drawn_builder_and_enumerator_agree() -> None:
    """The rng walk and the enumeration must describe one space under draw_final too (A007)."""
    space: set[tuple[str, ...]] = set(enumerate_harmonic_skeletons(
        brief=_SIX_SLOT_BRIEF, length_bars=3, draw_final=True))
    for seed in range(300):
        drawn = tuple(build_harmonic_skeleton(
            brief=_SIX_SLOT_BRIEF, length_bars=3, rng=random.Random(seed), draw_final=True))
        assert drawn in space, f"seed {seed} drew {drawn}, which the enumerator does not list"
