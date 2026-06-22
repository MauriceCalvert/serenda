"""Layer 4 - the Farbood arc (the target): the tension curve.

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


def _normalise(curve: tuple[float, ...]) -> tuple[float, ...]:
    """Scale a non-negative curve into [0, 1] by its own maximum (shape, not
    absolute level - s6.2 / s12). An all-zero curve is returned unchanged."""
    peak: float = max(curve) if curve else 0.0
    if peak <= 0.0:
        return curve
    return tuple(v / peak for v in curve)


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
    integrated: list[float] = []
    running: float = 0.0
    for value in raw:
        running = (
            ARC_INTEGRATION_RETENTION * running
            + (1.0 - ARC_INTEGRATION_RETENTION) * value
        )
        integrated.append(running)
    return _normalise(curve=tuple(integrated))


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


def _resample(curve: tuple[float, ...], length: int) -> tuple[float, ...]:
    """Linearly resample *curve* to *length* points over normalised position."""
    assert curve, "cannot resample an empty curve"
    assert length >= 1, f"resample length {length} must be >= 1"
    if length == 1:
        return (curve[0],)
    src_last: int = len(curve) - 1
    out: list[float] = []
    for i in range(length):
        x: float = i / (length - 1) * src_last
        lo: int = int(x)
        hi: int = min(lo + 1, src_last)
        frac: float = x - lo
        out.append(curve[lo] + frac * (curve[hi] - curve[lo]))
    return tuple(out)


def dtw_distance(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    """Dynamic-time-warp distance between two curves; local cost is |a - b|.

    Not path-length-normalised: arc_cost only ever compares candidates of the
    SAME panel length (the budget is fixed per panel), so the raw warp cost is
    the honest comparator and keeps the term on the scale of R, where lambda
    can balance it."""
    assert a and b, "dtw needs non-empty curves"
    n: int = len(a)
    m: int = len(b)
    inf: float = float("inf")
    prev_row: list[float] = [inf] * (m + 1)
    prev_row[0] = 0.0
    # Cumulative matrix row by row (only two rows needed).
    cur_row: list[float] = [inf] * (m + 1)
    for i in range(1, n + 1):
        cur_row[0] = inf
        for j in range(1, m + 1):
            cost: float = abs(a[i - 1] - b[j - 1])
            cur_row[j] = cost + min(prev_row[j], cur_row[j - 1], prev_row[j - 1])
        prev_row, cur_row = cur_row, [inf] * (m + 1)
        prev_row[0] = inf
    # After the swap the completed last row is in prev_row.
    return prev_row[m]


def arc_cost(regions: tuple[ChordRegion, ...], planned: PlannedArc) -> float:
    """DTW between the realised harmonic-tension curve and the planned target.

    A derivation peaking remoteness at the planned climax fits (low cost); one
    that spends its trapdoor too early reads worse (Leak 1 from the
    exploration)."""
    realised: tuple[float, ...] = realised_tension(regions=regions)
    target: tuple[float, ...] = _resample(
        curve=planned.harmonic_tension, length=len(realised),
    )
    return dtw_distance(a=realised, b=target)
