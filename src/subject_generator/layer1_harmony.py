"""Layer 1: build the harmonic skeleton (one chord per harmonic-rhythm slot)."""

import random

from src.common.domain import ResolvedBrief
from src.subject_generator.constants import (
    MAJOR_PROGRESSIONS,
    MINOR_PROGRESSIONS,
)
from src.subject_generator.metre import slots_per_bar


def build_harmonic_skeleton(
    brief: ResolvedBrief,
    length_bars: int,
    rng: random.Random,
) -> list[str]:
    """Assign an implied chord to each harmonic-rhythm slot."""
    assert length_bars >= brief.subject_length_bars[0], (
        f"length_bars {length_bars} < min {brief.subject_length_bars[0]}"
    )
    assert length_bars <= brief.subject_length_bars[1], (
        f"length_bars {length_bars} > max {brief.subject_length_bars[1]}"
    )

    spb: int = slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    total_slots: int = length_bars * spb

    tonic: str = "I" if brief.mode == "major" else "i"
    dominant: str = "V"
    progressions: dict[str, list[str]] = (
        MAJOR_PROGRESSIONS if brief.mode == "major" else MINOR_PROGRESSIONS
    )

    if total_slots == 1:
        return [tonic]
    if total_slots == 2:
        return [tonic, dominant]

    skeleton: list[str] = [tonic]
    for slot_idx in range(1, total_slots - 1):
        current: str = skeleton[-1]
        candidates: list[str] = list(progressions.get(current, [tonic]))

        if slot_idx == total_slots - 2:
            can_reach: list[str] = [
                c for c in candidates
                if dominant in progressions.get(c, [])
            ]
            if can_reach:
                candidates = can_reach

        skeleton.append(rng.choice(candidates))

    skeleton.append(dominant)
    return skeleton
