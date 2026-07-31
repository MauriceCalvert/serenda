"""Layer 4 - the Farbood arc (the target): the tension curve.

The curve primitives (normalise, leaky_integrate, resample, dtw_distance) moved to
`common.curve` when the dramaturgic-arc measurement needed the same four (#0207).
Behaviour here is unchanged -- this module's tests are the guard on that.

Farbood's parametric, listener-validated model maps musical parameters to a
perceived-tension curve over time, with TEMPORAL INTEGRATION (tension is a
windowed response, not an instantaneous reading). For a harmony-only skeleton
the dominant input is the harmonic dimension - distance from the home tonic,
dissonance, dominant-preparation density - integrated into a harmonic_tension
curve (s6.1).

fantasia_notes s2.4 calls for a DUAL-tension arc: harmonic_tension independent
of structural_tension. PlannedArc carries both (s6.3 - the one genuine
architectural extension, designed up front; kept local to this component
rather than retrofitted onto the shipped DramaturgicArc). The planner scores
arc-fit as DTW(realised_curve, planned_curve) so the SHAPE matches even when
panel boundaries shift, and fit shape rather than absolute tension (the model
is calibrated for full texture; we use the harmonic dimension only, s12).
"""

from chromatic.constants import (
    ARC_CLIMAX_FRACTION,
    ARC_FUNCTION_TENSION,
    ARC_INTEGRATION_RETENTION,
    ARC_REMOTENESS_WEIGHT,
    MAX_REMOTENESS,
)
from chromatic.cp_types import ChordRegion, PlannedArc
from common.curve import dtw_distance, leaky_integrate, normalise, resample



def realised_tension(regions: tuple[ChordRegion, ...]) -> tuple[float, ...]:
    """The Farbood harmonic_tension(t) curve a region sequence realises.

    Raw per-region tension blends the functional strain (D > PD > T) with
    harmonic remoteness; a causal leaky integrator then supplies the temporal
    window (each region's tension carries forward into the next). Normalised to
    [0, 1] for shape comparison."""
    assert regions, "cannot compute tension of an empty region sequence"
    raw: list[float] = []
    for r in regions:
        assert r.function in ARC_FUNCTION_TENSION, (
            f"no tension weight for function {r.function!r}"
        )
        functional: float = ARC_FUNCTION_TENSION[r.function]
        remote: float = ARC_REMOTENESS_WEIGHT * (r.remoteness / MAX_REMOTENESS)
        raw.append(functional + remote)
    # Seeded from rest: a chord sequence genuinely BEGINS at the home tonic, so the
    # opening transient here is the music, not the filter (contrast tension_measure).
    integrated: tuple[float, ...] = leaky_integrate(
        curve=tuple(raw), retention=ARC_INTEGRATION_RETENTION, initial=0.0,
    )
    return normalise(curve=integrated)


def planned_arc(length: int, climax_fraction: float = ARC_CLIMAX_FRACTION) -> PlannedArc:
    """The dual-tension target sampled at *length* points.

    harmonic_tension is an arch: it rises from home to a peak at
    climax_fraction (maximum harmonic remoteness), then relaxes back toward
    home. structural_tension rises monotonically to the end (the form
    accumulates) - independent of the harmonic peak, which is the whole point
    of the dual arc."""
    assert length >= 1, f"planned arc length {length} must be >= 1"
    assert 0.0 < climax_fraction < 1.0, (
        f"climax_fraction {climax_fraction} must be in (0, 1)"
    )
    harmonic: list[float] = []
    structural: list[float] = []
    for i in range(length):
        pos: float = i / (length - 1) if length > 1 else climax_fraction
        if pos <= climax_fraction:
            h: float = pos / climax_fraction
        else:
            # Relax to ~0.3 of the peak by the end, not all the way to 0.
            h = 1.0 - 0.7 * (pos - climax_fraction) / (1.0 - climax_fraction)
        harmonic.append(h)
        structural.append(pos)
    return PlannedArc(
        harmonic_tension=tuple(harmonic), structural_tension=tuple(structural),
    )




def arc_cost(regions: tuple[ChordRegion, ...], planned: PlannedArc) -> float:
    """DTW between the realised harmonic-tension curve and the planned target.

    A derivation peaking remoteness at the planned climax fits (low cost); one
    that spends its trapdoor too early reads worse (Leak 1 from the
    exploration)."""
    realised: tuple[float, ...] = realised_tension(regions=regions)
    target: tuple[float, ...] = resample(
        curve=planned.harmonic_tension, length=len(realised),
    )
    return dtw_distance(a=realised, b=target)
