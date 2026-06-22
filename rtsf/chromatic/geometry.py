"""Layer 2 - Tymoczko geometry (the surface): smoothness, measured.

Efficient voice-leading is a SHORT PATH in the orbifold of n-note chords
modulo voice permutation. "Hold one voice, move the others by semitone" - the
common-tone mechanism behind every chromatic-mediant move - is exactly such a
short path. This module realises each ChordRegion as a voiced triad in a
central band and scores each adjacency by the minimal sum-of-displacements
path between voiced chords (s4.2). It scores the TRANSITION (how the voices
move), not the endpoints (how far apart the chords are) - better founded than
a raw distance scalar (Appendix A.2).

A region adjacency whose minimal path exceeds VL_DISPLACEMENT_CAP prunes the
whole derivation at generation (D008 - prevented, never voiced-and-repaired):
voice() returns None. This is where "getting back convincingly" becomes
concrete - the surviving returns are the geometrically short ones.

The central-band voicing is the metric substrate; the surface renderer
re-voices for the instrument (s4.3, D004). region_pcs is the single source of
a region's chord pitch classes (L017), shared with the surface grid.
"""

from planner.harmonic_planner import dominant_triad_pcs, triad_pcs

from chromatic.constants import (
    VL_DISPLACEMENT_CAP,
    VL_OCTAVE_SEARCH,
    VL_REGISTER_HIGH,
    VL_REGISTER_LOW,
)
from chromatic.cp_types import ChordRegion, Derivation, Voicing, VoicedSkeleton

# Function -> the diatonic root degree of its triad (the dominant is the TRUE
# dominant triad, with the leading tone, built separately).
_PD_ROOT_DEGREE: int = 4
_T_ROOT_DEGREE: int = 1


def region_pcs(region: ChordRegion) -> frozenset[int]:
    """The region's chord as chromatic pitch classes, in its local key.

    T -> tonic triad, PD -> subdominant triad, D -> the true dominant triad
    (major third = leading tone, regardless of mode). The chord is diatonic
    within the region's own (tonicized) key - chromaticism is the key journey,
    not chord spelling."""
    if region.function == "D":
        return dominant_triad_pcs(key=region.key)
    if region.function == "PD":
        return triad_pcs(key=region.key, root_degree=_PD_ROOT_DEGREE)
    assert region.function == "T", f"unknown function {region.function!r}"
    return triad_pcs(key=region.key, root_degree=_T_ROOT_DEGREE)


def _clamp_to_band(midi: int) -> int:
    """Shift *midi* by octaves into [VL_REGISTER_LOW, VL_REGISTER_HIGH]."""
    out: int = midi
    while out < VL_REGISTER_LOW:
        out += 12
    while out > VL_REGISTER_HIGH:
        out -= 12
    return out


def _nearest_pitch(pc: int, target: int) -> int:
    """The pitch of pitch-class *pc* nearest *target* (before band clamp)."""
    base: int = target - (target % 12) + (pc % 12)
    return min(
        (base + o for o in VL_OCTAVE_SEARCH),
        key=lambda m: abs(m - target),
    )


def _permutations3(items: tuple[int, ...]) -> list[tuple[int, ...]]:
    """All orderings of three distinct items (6); kept explicit and tiny."""
    a, b, c = items
    return [
        (a, b, c), (a, c, b), (b, a, c), (b, c, a), (c, a, b), (c, b, a),
    ]


def _voice_against(
    prev: tuple[int, ...],
    pcs: frozenset[int],
) -> tuple[tuple[int, ...], float]:
    """Minimal-displacement voicing of *pcs* against the previous voicing.

    Searches the bijections of the chord's pitch classes onto the previous
    voices; for each the nearest in-band pitch is taken and the total
    displacement summed. Returns (sorted pitches, minimal path length). A held
    voice (same pc) contributes zero, so common-tone retention falls out."""
    pc_tuple: tuple[int, ...] = tuple(sorted(pcs))
    assert len(pc_tuple) == 3, f"expected a triad, got pcs {pc_tuple}"
    best_pitches: tuple[int, ...] | None = None
    best_cost: float | None = None
    for perm in _permutations3(items=pc_tuple):
        pitches: list[int] = []
        cost: float = 0.0
        for pc, prev_pitch in zip(perm, prev):
            placed: int = _clamp_to_band(midi=_nearest_pitch(pc=pc, target=prev_pitch))
            pitches.append(placed)
            cost += abs(placed - prev_pitch)
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best_pitches = tuple(sorted(pitches))
    assert best_pitches is not None and best_cost is not None
    return best_pitches, best_cost


def _initial_voicing(pcs: frozenset[int]) -> tuple[int, ...]:
    """Voice the first region as a close triad near the band centre."""
    centre: int = (VL_REGISTER_LOW + VL_REGISTER_HIGH) // 2
    pitches: list[int] = [
        _clamp_to_band(midi=_nearest_pitch(pc=pc, target=centre))
        for pc in sorted(pcs)
    ]
    return tuple(sorted(pitches))


def voice(
    derivation: Derivation,
    cap: int = VL_DISPLACEMENT_CAP,
) -> VoicedSkeleton | None:
    """Voice the derivation's regions; None if any adjacency exceeds *cap*.

    Returns the voiced skeleton + the per-adjacency vl_cost vector the selector
    reads (s4.3). The cap is the impossibility guard (D008); the graded
    smoothness preference is applied by the selector. *cap* is a parameter so
    the prune is falsifiable in tests (a forced wide pair rejected at a tight
    cap, a near-cap pair accepted)."""
    regions: tuple[ChordRegion, ...] = derivation.regions
    assert regions, "cannot voice an empty derivation"
    voicings: list[Voicing] = [Voicing(pitches=_initial_voicing(pcs=region_pcs(regions[0])))]
    costs: list[float] = []
    for region in regions[1:]:
        prev: tuple[int, ...] = voicings[-1].pitches
        pitches, cost = _voice_against(prev=prev, pcs=region_pcs(region))
        if cost > cap:
            return None
        voicings.append(Voicing(pitches=pitches))
        costs.append(cost)
    return VoicedSkeleton(
        regions=regions, voicing=tuple(voicings), vl_cost=tuple(costs),
    )
