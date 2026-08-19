"""Layer 1: build the harmonic skeleton (one chord per harmonic-rhythm slot)."""

import random

from common.domain import ResolvedBrief
from theory.sg_constants import (
    MAJOR_PROGRESSIONS,
    MINOR_PROGRESSIONS,
)
from theory.metre import slots_per_bar

__all__ = ["build_harmonic_skeleton", "enumerate_harmonic_skeletons"]

_DOMINANT: str = "V"


def _skeleton_frame(
    brief: ResolvedBrief,
    length_bars: int,
) -> tuple[int, str, dict[str, list[str]]]:
    """(total_slots, tonic, progressions) -- the walk frame both the rng
    builder and the exhaustive enumerator share."""
    assert length_bars == brief.subject_length_bars, (
        f"length_bars {length_bars} != subject_length_bars "
        f"{brief.subject_length_bars}"
    )
    spb: int = slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    tonic: str = "I" if brief.mode == "major" else "i"
    progressions: dict[str, list[str]] = (
        MAJOR_PROGRESSIONS if brief.mode == "major" else MINOR_PROGRESSIONS
    )
    return length_bars * spb, tonic, progressions


def _slot_candidates(
    current: str,
    slot_idx: int,
    total_slots: int,
    tonic: str,
    progressions: dict[str, list[str]],
) -> list[str]:
    """Legal successors for one interior slot: the progression graph, with the
    penultimate interior slot biased to chords that reach V in one step."""
    candidates: list[str] = list(progressions.get(current, [tonic]))
    if slot_idx == total_slots - 2:
        can_reach: list[str] = [
            c for c in candidates
            if _DOMINANT in progressions.get(c, [])
        ]
        if can_reach:
            return can_reach
    return candidates


def build_harmonic_skeleton(
    brief: ResolvedBrief,
    length_bars: int,
    rng: random.Random,
) -> list[str]:
    """Assign an implied chord to each harmonic-rhythm slot."""
    total_slots, tonic, progressions = _skeleton_frame(
        brief=brief, length_bars=length_bars,
    )
    if total_slots == 1:
        return [tonic]
    if total_slots == 2:
        return [tonic, _DOMINANT]

    skeleton: list[str] = [tonic]
    for slot_idx in range(1, total_slots - 1):
        skeleton.append(rng.choice(_slot_candidates(
            current=skeleton[-1], slot_idx=slot_idx, total_slots=total_slots,
            tonic=tonic, progressions=progressions,
        )))
    skeleton.append(_DOMINANT)
    return skeleton


def enumerate_harmonic_skeletons(
    brief: ResolvedBrief,
    length_bars: int,
) -> list[tuple[str, ...]]:
    """EVERY skeleton build_harmonic_skeleton can draw, in sorted order --
    the exhaustive sweep axis (subject_dcp_search): a seed's only generative
    choice is this walk, so enumerating it replaces coupon-collector seed
    sampling. Shares the frame and slot rules with the builder (A007), so the
    two cannot drift."""
    total_slots, tonic, progressions = _skeleton_frame(
        brief=brief, length_bars=length_bars,
    )
    if total_slots == 1:
        return [(tonic,)]
    if total_slots == 2:
        return [(tonic, _DOMINANT)]
    # L011 guard: the walk tree is bounded by branching^slots; a graph with 7
    # successors over 16 interior slots stays far below this ceiling.
    max_iterations: int = 10_000_000
    iterations: int = 0
    complete: list[tuple[str, ...]] = []
    frontier: list[list[str]] = [[tonic]]
    while frontier:
        iterations += 1
        assert iterations <= max_iterations, (
            f"skeleton enumeration exceeded {max_iterations} steps for "
            f"{total_slots} slots; the progression graph has grown past what "
            f"exhaustive enumeration supports -- shrink the subject or sample"
        )
        partial: list[str] = frontier.pop()
        if len(partial) == total_slots - 1:
            complete.append(tuple(partial + [_DOMINANT]))
            continue
        for c in _slot_candidates(
            current=partial[-1], slot_idx=len(partial), total_slots=total_slots,
            tonic=tonic, progressions=progressions,
        ):
            frontier.append(partial + [c])
    return sorted(set(complete))
