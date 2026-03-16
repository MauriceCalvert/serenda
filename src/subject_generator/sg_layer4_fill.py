"""Layer 4: fill weak beats with passing and neighbour tones."""

import random
from fractions import Fraction

from src.domain import ResolvedBrief
from src.subject_generator.sg_harmony import degree_distance, wrap_degree
from src.subject_generator.sg_metre import (
    build_onset_list,
    is_strong_beat_onset,
)


def fill_weak_beats(
    brief: ResolvedBrief,
    strong_degrees: list[int],
    rhythm_grid: dict[str, list[Fraction]],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
    """Map strong-beat anchors onto the note grid and fill gaps with passing tones."""
    all_durations: list[Fraction] = []
    zone_order: list[str] = ["kopfmotiv", "fortspinnung", "kadenz", "codetta"]
    for z in zone_order:
        all_durations.extend(rhythm_grid.get(z, []))

    total_notes: int = len(all_durations)
    n_strong: int = len(strong_degrees)
    if n_strong == 0:
        return ([], list(all_durations))

    onsets: list[Fraction] = build_onset_list(durations=all_durations)
    strong_indices: list[int] = [
        i for i, onset in enumerate(onsets)
        if is_strong_beat_onset(onset=onset, metre=brief.metre)
    ]
    assert len(strong_indices) == n_strong, (
        f"Grid has {len(strong_indices)} strong-beat positions but "
        f"Layer 2 produced {n_strong} degrees"
    )

    if total_notes == n_strong:
        return (list(strong_degrees), list(all_durations))

    is_minor: bool = brief.mode == "minor"
    all_degrees: list[int] = [0] * total_notes

    for k, si in enumerate(strong_indices):
        all_degrees[si] = strong_degrees[k]

    boundaries: list[int] = strong_indices + [total_notes]
    for i in range(boundaries[0]):
        all_degrees[i] = strong_degrees[0]

    for seg in range(n_strong):
        seg_start: int = boundaries[seg]
        seg_end: int = boundaries[seg + 1]
        d_start: int = strong_degrees[seg]
        d_end: int = (
            strong_degrees[seg + 1]
            if seg + 1 < n_strong
            else strong_degrees[seg]
        )
        n_weak: int = seg_end - seg_start - 1
        if n_weak <= 0:
            continue
        weak: list[int] = generate_weak_beats(
            d_start=d_start,
            d_end=d_end,
            n_weak=n_weak,
            is_minor=is_minor,
            zone_is_kadenz=False,
            rng=rng,
        )
        for j, w in enumerate(weak):
            all_degrees[seg_start + 1 + j] = w

    assert len(all_degrees) == total_notes, (
        f"Produced {len(all_degrees)} degrees but expected {total_notes}"
    )
    return (all_degrees, list(all_durations))


def generate_weak_beats(
    d_start: int,
    d_end: int,
    n_weak: int,
    is_minor: bool,
    zone_is_kadenz: bool,
    rng: random.Random,
) -> list[int]:
    """Generate n_weak passing/neighbour tone degrees between d_start and d_end."""
    if n_weak == 0:
        return []

    result: list[int] = []
    diff: int = d_end - d_start

    if diff == 0:
        direction: int = rng.choice([-1, 1])
        for i in range(n_weak):
            if i % 2 == 0:
                result.append(wrap_degree(d_start + direction))
            else:
                result.append(d_start)
    else:
        sign: int = 1 if diff > 0 else -1
        current: int = d_start

        for i in range(n_weak):
            steps_remaining: int = n_weak - i
            dist_to_end: int = abs(degree_distance(current, d_end))

            if dist_to_end > 0 and steps_remaining > 0:
                current = wrap_degree(current + sign)
            else:
                nb_dir: int = rng.choice([-1, 1])
                current = wrap_degree(current + nb_dir)

            result.append(current)

    # L007: natural-minor constraint is inherent at the degree level (1-7).
    return result


def fill_cs_degrees(
    strong_indices: list[int],
    strong_degrees: list[int],
    total_notes: int,
    is_minor: bool,
    rng: random.Random,
) -> list[int]:
    """Fill CS degrees: strong-beat degrees plus weak-beat passing tones."""
    degrees: list[int] = [0] * total_notes
    n_strong: int = len(strong_indices)

    for k in range(strong_indices[0]):
        degrees[k] = strong_degrees[0]

    for seg_idx in range(n_strong):
        seg_start: int = strong_indices[seg_idx]
        seg_end: int = (
            strong_indices[seg_idx + 1]
            if seg_idx + 1 < n_strong
            else total_notes
        )

        d_start: int = strong_degrees[seg_idx]
        d_end: int = (
            strong_degrees[seg_idx + 1]
            if seg_idx + 1 < n_strong
            else strong_degrees[seg_idx]
        )

        degrees[seg_start] = d_start
        n_weak: int = seg_end - seg_start - 1
        if n_weak > 0:
            weak: list[int] = generate_weak_beats(
                d_start=d_start,
                d_end=d_end,
                n_weak=n_weak,
                is_minor=is_minor,
                zone_is_kadenz=False,
                rng=rng,
            )
            for k, w in enumerate(weak):
                degrees[seg_start + 1 + k] = w

    return degrees


