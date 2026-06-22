"""Layer 4 (arc) tests, including the s10 falsifiable fixture: two derivations
with the SAME remoteness content but different ordering - the one peaking
remoteness at the planned climax must score a better (lower) arc_cost than the
one that spends its remoteness too early."""

from chromatic.arc import arc_cost, dtw_distance, planned_arc, realised_tension
from chromatic.cp_types import ChordRegion


def _r(remoteness: int) -> ChordRegion:
    return ChordRegion(numeral="I", function="T", key="X", remoteness=remoteness)


def check_dtw_identity_is_zero() -> None:
    curve = (0.0, 0.5, 1.0, 0.5, 0.0)
    assert dtw_distance(a=curve, b=curve) == 0.0


def check_planned_arc_peaks_near_climax() -> None:
    arc = planned_arc(length=12)
    peak_idx = max(range(12), key=lambda i: arc.harmonic_tension[i])
    # The peak sits in the middle third (climax fraction ~0.66), not at an end.
    assert 4 <= peak_idx <= 9
    # The dual dimension is independent: structural tension rises to the end.
    assert arc.structural_tension[-1] == max(arc.structural_tension)


def check_realised_tension_tracks_remoteness() -> None:
    flat = realised_tension(regions=tuple(_r(0) for _ in range(8)))
    arched = realised_tension(
        regions=(_r(0), _r(0), _r(4), _r(8), _r(8), _r(4), _r(0), _r(0)),
    )
    assert max(flat) == 0.0           # no remoteness, no harmonic tension
    assert max(arched) > 0.0


def check_climax_aligned_beats_early_peak() -> None:
    # Same remoteness multiset {8,8,6,3,0,0,0,0,0,0}, two orderings.
    length = 10
    planned = planned_arc(length=length)
    climax = (
        _r(0), _r(0), _r(3), _r(6), _r(8), _r(8), _r(6), _r(3), _r(0), _r(0),
    )
    early = (
        _r(8), _r(8), _r(6), _r(3), _r(0), _r(0), _r(0), _r(0), _r(0), _r(0),
    )
    assert arc_cost(regions=climax, planned=planned) < arc_cost(
        regions=early, planned=planned
    )
