"""Layer 1: build the harmonic skeleton (one chord per harmonic-rhythm slot).

The final slot is the DOMINANT by default -- a swept subject is COMPOSED to arrive on the chord
tones of whatever slot ends its frame, so pinning that slot to V costs the sweep nothing and gives
every swept subject the open close an answer can follow.

`draw_final` lifts the pin, and the `.mid` IMPORT is what needs it (operator ruling 2026-09-19).
The relation runs the other way there: the subject is GIVEN, so the harmony must fit IT, and a
given line may perfectly well cadence onto its tonic -- the engine already accepts exactly that on
a 1-bar frame, whose single slot IS the tonic, so the pin was never a principle the engine held,
only what a multi-slot walk happened to do. With it lifted the last slot is drawn from the same
progression graph as any interior slot, and the caller keeps whichever skeletons the subject's own
close can arrive on (subject_dcp_import.admitting_skeletons)."""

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
    draw_final: bool = False,
    prolong: bool = False,
) -> list[str]:
    """Legal successors for one slot: the progression graph, with the penultimate slot biased to
    chords that reach V in one step -- a bias that exists only to guarantee the pinned final V, so
    it is dropped when the final slot is DRAWN and there is no V to reach. *prolong* also lets the
    slot HOLD the current chord: a song tune's harmony stands across bar lines (partite_genre.md
    S13.2), which the subject graph, built for a subject that moves every slot, never does."""
    candidates: list[str] = list(progressions.get(current, [tonic])) + ([current] if prolong else [])
    if slot_idx == total_slots - 2 and not draw_final:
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
    draw_final: bool = False,
) -> list[str]:
    """Assign an implied chord to each harmonic-rhythm slot. *draw_final* draws the last slot from
    the progression graph instead of pinning it to V (module docstring); False is the sweep's own
    walk, byte-identical."""
    total_slots, tonic, progressions = _skeleton_frame(
        brief=brief, length_bars=length_bars,
    )
    if total_slots == 1:
        return [tonic]
    if total_slots == 2 and not draw_final:
        return [tonic, _DOMINANT]

    skeleton: list[str] = [tonic]
    walked: int = total_slots if draw_final else total_slots - 1
    for slot_idx in range(1, walked):
        skeleton.append(rng.choice(_slot_candidates(
            current=skeleton[-1], slot_idx=slot_idx, total_slots=total_slots,
            tonic=tonic, progressions=progressions, draw_final=draw_final,
        )))
    if not draw_final:
        skeleton.append(_DOMINANT)
    return skeleton


def enumerate_harmonic_skeletons(
    brief: ResolvedBrief,
    length_bars: int,
    draw_final: bool = False,
    prolong: bool = False,
) -> list[tuple[str, ...]]:
    """EVERY skeleton build_harmonic_skeleton can draw, in sorted order --
    the exhaustive sweep axis (subject_dcp_search): a seed's only generative
    choice is this walk, so enumerating it replaces coupon-collector seed
    sampling. Shares the frame and slot rules with the builder (A007), so the
    two cannot drift. *prolong* (a given tune's harmonisation, `_slot_candidates`)
    admits a slot holding the chord before it; False is the sweep's own space."""
    total_slots, tonic, progressions = _skeleton_frame(
        brief=brief, length_bars=length_bars,
    )
    if total_slots == 1:
        return [(tonic,)]
    if total_slots == 2 and not draw_final:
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
        if draw_final and len(partial) == total_slots:
            complete.append(tuple(partial))
            continue
        if not draw_final and len(partial) == total_slots - 1:
            complete.append(tuple(partial + [_DOMINANT]))
            continue
        for c in _slot_candidates(
            current=partial[-1], slot_idx=len(partial), total_slots=total_slots,
            tonic=tonic, progressions=progressions, draw_final=draw_final, prolong=prolong,
        ):
            frontier.append(partial + [c])
    return sorted(set(complete))
