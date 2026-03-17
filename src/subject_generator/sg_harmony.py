"""Interval, consonance, and diatonic-degree helpers."""

from src.subject_generator.sg_constants import (
    CONSONANT_INTERVAL_CLASSES,
    MAJOR_SEMITONES,
    MINOR_SEMITONES,
)


def compute_variable_intervals(distances: list[int]) -> frozenset[int]:
    """Return intervals that are consonant in the original but dissonant after inversion.

    Variable intervals (Taneyev §6.5) are diatonic interval classes m (mod 7)
    where m is consonant but (dist - m) % 7 is dissonant, or vice versa.
    Uses the same derivative formula as safe_intervals_for_distance.
    """
    variable: set[int] = set()
    for d in distances:
        for m in range(7):
            derivative: int = (d - m) % 7
            m_consonant: bool = m in CONSONANT_INTERVAL_CLASSES
            d_consonant: bool = derivative in CONSONANT_INTERVAL_CLASSES
            if m_consonant != d_consonant:
                variable.add(m)
    return frozenset(variable)


def safe_intervals_for_distance(dist: int) -> frozenset[int]:
    """Return interval classes (mod 7) that are safe at *dist*."""
    safe: set[int] = set()
    for i in range(7):
        inv: int = (dist - i) % 7
        if i in CONSONANT_INTERVAL_CLASSES and inv in CONSONANT_INTERVAL_CLASSES:
            safe.add(i)
    return frozenset(safe)


def combined_safe_intervals(distances: list[int]) -> frozenset[int]:
    """Intersection of safe-interval sets across all inversion distances."""
    if not distances:
        return CONSONANT_INTERVAL_CLASSES
    result: frozenset[int] = safe_intervals_for_distance(distances[0])
    for d in distances[1:]:
        result = result & safe_intervals_for_distance(d)
    return result


def has_consonant_pair(
    degree: int,
    chord_tones: frozenset[int],
    safe_set: frozenset[int],
) -> bool:
    """True if *degree* can form a safe interval with some chord tone."""
    for other in chord_tones:
        if (degree - other) % 7 in safe_set:
            return True
    return False


def semitones(degree: int, mode: str) -> int:
    """Semitone offset from tonic for a diatonic degree."""
    table: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    return table[degree]


def wrap_degree(d: int) -> int:
    """Wrap a raw degree value into [1, 7]."""
    return ((d - 1) % 7) + 1


def degree_distance(d1: int, d2: int) -> int:
    """Signed shortest distance from d1 to d2 on the degree circle [1, 7]."""
    raw: int = d2 - d1
    if raw > 3:
        return raw - 7
    if raw < -3:
        return raw + 7
    return raw


def is_consonant_at_all_distances(degree: int, distances: list[int]) -> bool:
    """True if degree is consonant at every inversion distance simultaneously."""
    safe: frozenset[int] = combined_safe_intervals(distances=distances)
    return ((degree - 1) % 7) in safe


def least_faulty_chord_tones(
    chord_tones: frozenset[int],
    subj_deg: int,
    cs1_deg: int,
    safe_subj_cs2: frozenset[int],
    safe_cs1_cs2: frozenset[int],
) -> list[int]:
    """Return chord tones sorted by fewest distance violations (for CS2 fallback)."""
    scored: list[tuple[int, int]] = []
    for c in chord_tones:
        faults: int = 0
        if (subj_deg - c) % 7 not in safe_subj_cs2:
            faults += 1
        if (cs1_deg - c) % 7 not in safe_cs1_cs2:
            faults += 1
        scored.append((faults, c))
    scored.sort(key=lambda x: x[0])
    best_faults: int = scored[0][0]
    return [c for f, c in scored if f == best_faults]
