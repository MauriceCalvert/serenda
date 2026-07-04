"""Invertible-counterpoint interval consonance helpers."""

from theory.sg_constants import (
    CONSONANT_INTERVAL_CLASSES,
    MAJOR_SEMITONES,
    MINOR_SEMITONES,
)


def compute_variable_intervals(distances: list[int]) -> frozenset[int]:
    """Return intervals that are consonant in the original but dissonant after inversion.

    Variable intervals (Taneyev S6.5) are diatonic interval classes m (mod 7)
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
    result: frozenset[int] = safe_intervals_for_distance(dist=distances[0])
    for d in distances[1:]:
        result &= safe_intervals_for_distance(dist=d)
        if not result:
            break
    return result


def _consonant_with_voices(
    start: list[int],
    fixed: list[tuple[int, int, bool]],
    scale_st: dict[int, int],
) -> list[int]:
    """Filter *start* degrees to those consonant with EVERY fixed voice:
    the per-voice safe-interval class under its inversion distance, plus
    the diminished-fifth (tritone) guard. Each *fixed* entry is
    (degree, distance, consonance_only)."""
    allowed: list[int] = list(start)
    for fv_deg, fv_dist, cons_only in fixed:
        fv_safe: frozenset[int] = (
            CONSONANT_INTERVAL_CLASSES if cons_only
            else safe_intervals_for_distance(dist=fv_dist)
        )
        allowed = [a for a in allowed if (fv_deg - a) % 7 in fv_safe]
        allowed = [
            a for a in allowed
            if not (
                (fv_deg - a) % 7 == 4
                and (scale_st[fv_deg] - scale_st[a]) % 12 == 6
            )
        ]
    return allowed


def consonant_cs_degrees(
    fixed: list[tuple[int, int, bool]],
    inversion_distances: list[int],
    mode: str,
) -> frozenset[int]:
    """CS degrees (1..7) consonant with EVERY fixed voice sounding at one
    strong-beat onset. Each *fixed* entry is (degree, distance,
    consonance_only). Single source of truth for the CS solver's Step 2
    strong-beat gate AND the #0056 dud filter, so a dud the filter kills is
    exactly one the solve would find infeasible.

    Two-stage, with an R014 relaxation between them:

    1. Seed with degrees inversion-safe relative to the tonic (C03 /
       chord_membership_e), then intersect with per-voice consonance.
    2. If that empties, the chord-membership seed has CONFLICTED with the
       actual sounding voices. C03 is LOWER priority than per-voice
       consonance (R015), so R014 says relax it: drop the tonic seed and
       return the degrees consonant with every voice from the full scale.
       An invertibly-consonant degree (e.g. a 3rd that inverts to a 6th)
       can live outside the tonic chord; the old code reported a FALSE
       clang there. Additive -- the relaxation fires only when stage 1 is
       empty, so every already-feasible beat is byte-identical.

    The octave-inversion distance already drops the 5th in the per-voice
    safe set (it inverts to a 4th), so 'no fifths that become fourths' is
    enforced against every fixed voice, the answer included."""
    scale_st: dict[int, int] = (
        MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    )
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=inversion_distances,
    )
    seed: list[int] = [d for d in range(1, 8) if ((d - 1) % 7) in safe_set]
    if not seed:
        seed = list(range(1, 8))
    seeded: list[int] = _consonant_with_voices(
        start=seed, fixed=fixed, scale_st=scale_st,
    )
    if seeded:
        return frozenset(seeded)
    return frozenset(_consonant_with_voices(
        start=list(range(1, 8)), fixed=fixed, scale_st=scale_st,
    ))


def semitones(degree: int, mode: str) -> int:
    """Semitone offset from tonic for a diatonic degree."""
    table: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    return table[degree]
