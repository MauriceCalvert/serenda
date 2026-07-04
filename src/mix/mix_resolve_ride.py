"""The per-voice dB level ride (render_mix spec section 4.3).

Tile the piece into LEAD / DUCK role runs, step between the two levels along the
runs with a linear ramp centred on each boundary, and convert the tempo-
independent ramp width from milliseconds to whole-notes. The clamp to half of
each adjacent run keeps every run a flat plateau and never lets two ramps overlap.
"""
from fractions import Fraction

from common.constants import HUMANISATION_TICKS_PER_WHOLE
from mix.mix_resolve_types import LevelRide

# A degenerate (ramp_ms = 0) level step still needs two distinct breakpoint
# onsets to stay strictly increasing; one humanisation tick is the floor -- a
# near-instant step (the click the operator explicitly asked for with ramp 0),
# never an onset collision. Module-private: a single-module realisation concern.
_MIN_RAMP_WHOLE: Fraction = Fraction(1, HUMANISATION_TICKS_PER_WHOLE)


def _role_runs(
    lead_spans: tuple[tuple[Fraction, Fraction], ...],
    total: Fraction,
) -> list[tuple[Fraction, Fraction, bool]]:
    """Tile ``[0, total)`` into ``(lo, hi, is_lead)`` runs from the merged lead
    spans -- the gaps between (and around) them are DUCK."""
    runs: list[tuple[Fraction, Fraction, bool]] = []
    cursor: Fraction = Fraction(0)
    for lo, hi in lead_spans:
        if lo > cursor:
            runs.append((cursor, lo, False))
        runs.append((lo, hi, True))
        cursor = hi
    if cursor < total:
        runs.append((cursor, total, False))
    if not runs:
        runs.append((Fraction(0), total, False))
    return runs


def _build_ride(
    runs: list[tuple[Fraction, Fraction, bool]],
    *,
    lead_db: float,
    duck_db: float,
    ramp_whole: Fraction,
) -> LevelRide:
    """The dB level ride for one voice (spec section 4.3): step between the lead
    and duck levels along the role runs, each role change a linear ramp centred on
    the boundary with half-width ``h_eff = min(ramp_whole/2, dA/2, dB/2)``. The
    clamp to half of EACH adjacent run guarantees two ramps never overlap and every
    run keeps a flat plateau at its level (a fast handoff just gets a steeper ramp,
    never a click or an overshoot)."""
    levels: list[tuple[Fraction, Fraction, float]] = [
        (lo, hi, lead_db if is_lead else duck_db) for lo, hi, is_lead in runs
    ]
    merged: list[tuple[Fraction, Fraction, float]] = []
    for lo, hi, lv in levels:
        if merged and merged[-1][2] == lv and merged[-1][1] == lo:
            plo, _phi, plv = merged[-1]
            merged[-1] = (plo, hi, plv)
        else:
            merged.append((lo, hi, lv))
    points: list[tuple[Fraction, float]] = [(merged[0][0], merged[0][2])]
    for (lo_i, hi_i, lv_i), (lo_j, hi_j, lv_j) in zip(merged, merged[1:]):
        boundary: Fraction = hi_i   # == lo_j
        d_i: Fraction = hi_i - lo_i
        d_j: Fraction = hi_j - lo_j
        half: Fraction = min(d_i, d_j) / 2
        h: Fraction = min(ramp_whole / 2, half) if ramp_whole > 0 else Fraction(0)
        if h <= 0:
            h = min(_MIN_RAMP_WHOLE, half)   # ramp 0 -> a near-instant step
        points.append((boundary - h, lv_i))
        points.append((boundary + h, lv_j))
    points.append((merged[-1][1], merged[-1][2]))
    return LevelRide(points=_dedupe_increasing(points))


def _dedupe_increasing(
    points: list[tuple[Fraction, float]],
) -> tuple[tuple[Fraction, float], ...]:
    """Collapse points sharing an onset (a run consumed exactly by its two
    half-ramps lands its left/right ramp at the same midpoint, same level) so the
    breakpoints stay strictly increasing."""
    out: list[tuple[Fraction, float]] = []
    for onset, db in points:
        if out and out[-1][0] == onset:
            out[-1] = (onset, db)   # same onset: keep the later (post-boundary) level
        else:
            out.append((onset, db))
    return tuple(out)


def _ramp_whole(ramp_ms: float, tempo_bpm: int) -> Fraction:
    """Convert a tempo-independent ramp width in milliseconds to whole-notes at the
    piece tempo (spec section 4.3): ``ramp_ms/1000 * (tempo_bpm/60) / 4`` -- ms ->
    seconds -> quarter-notes (beats) -> whole-notes (4 quarters). Returns an exact
    Fraction so the ride breakpoints stay rational (determinism)."""
    assert tempo_bpm > 0, f"_ramp_whole: tempo_bpm must be > 0, got {tempo_bpm}"
    # ramp_ms is authored as a round number; carry it exactly as a Fraction.
    ms: Fraction = Fraction(str(ramp_ms)) if isinstance(ramp_ms, float) else Fraction(ramp_ms)
    return ms / 1000 * Fraction(tempo_bpm, 60) / 4
