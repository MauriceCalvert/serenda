"""Pitch-level/degree, capability-filter, beat-classification and grid-building
helpers for the episode solver.

Split out of `episode.solver_types` for M008; that module re-exports every name
here, so external importers of `episode.solver_types.<name>` resolve unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from theory.metre import bar_length

from episode.solver_types_data import EpisodeKnot, GridPosition


# ---------------------------------------------------------------------------
# Pitch level / degree helpers (section 1)
# ---------------------------------------------------------------------------

def _pl_to_degree(pl: int, opening_degree: int) -> int:
    """Convert a pitch level to a 1-based diatonic degree."""
    return ((opening_degree - 1 + pl) % 7) + 1


# ---------------------------------------------------------------------------
# Capability bound (#0111 Stage 2.1/2.2): the per-voice instrument compass /
# playable-pitch set, expressed in the solver's own base_pos pitch-level frame
# (render_grids.capability_pl_bounds). The solver enumerates legal pls WITHIN
# this bound, so an out-of-capability pl is never produced (D010 prevent) -- the
# per-note analogue of the subject's #0098 span clamp. comp_low is None when no
# capability was threaded (a direct-solver fixture or a pre-#0111 caller), making
# every helper below inert so those callers stay byte-identical.
# ---------------------------------------------------------------------------


def cap_filter_pls(
    pls: "list[int] | range",
    comp_low: int | None,
    comp_high: int | None,
    allowed_pls: frozenset[int] | None,
) -> list[int]:
    """Keep only the pls inside the voice's capability: the compass band
    [comp_low, comp_high] (the contiguous range case -- every chromatic body and
    the keyboard) and, for a natural brass, the gapped `allowed_pls` set (#0111
    Phase 2). One call shape for range and set (the trumpet seam). Iterates the
    given order (a sorted range), so the result is deterministic (A005)."""
    if comp_low is None:
        return list(pls)
    assert comp_high is not None
    if allowed_pls is None:
        return [pl for pl in pls if comp_low <= pl <= comp_high]
    return [pl for pl in pls if comp_low <= pl <= comp_high and pl in allowed_pls]


# ---------------------------------------------------------------------------
# Beat classification (section 4.3)
# ---------------------------------------------------------------------------

def classify_beat(onset: Fraction, metre: tuple[int, int]) -> str:
    bl: Fraction = bar_length(metre=metre)
    bar_offset: Fraction = onset % bl
    if bar_offset == Fraction(0) or bar_offset == bl / 2:
        return "strong"
    beat_unit: Fraction = Fraction(1, metre[1])
    if bar_offset % beat_unit == Fraction(0):
        return "moderate"
    return "weak"


# ---------------------------------------------------------------------------
# Grid construction (section 7)
# ---------------------------------------------------------------------------

def _build_grid(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    metre: tuple[int, int],
    chord_tones_per_beat: list[frozenset[int]] | None,
    leading_tone_per_beat: list[int | None] | None = None,
) -> list[GridPosition]:
    assert knots[0].onset == rhythm_grid[0][0], (
        f"First knot onset {knots[0].onset} != first grid onset {rhythm_grid[0][0]}"
    )
    assert knots[-1].onset == rhythm_grid[-1][0], (
        f"Last knot onset {knots[-1].onset} != last grid onset {rhythm_grid[-1][0]}"
    )

    knot_map: dict[Fraction, EpisodeKnot] = {k.onset: k for k in knots}
    positions: list[GridPosition] = []

    for idx, (onset, duration) in enumerate(rhythm_grid):
        bs: str = classify_beat(onset=onset, metre=metre)
        knot: EpisodeKnot | None = knot_map.get(onset)
        ct: frozenset[int] | None = (
            chord_tones_per_beat[idx] if chord_tones_per_beat is not None else None
        )
        lt: int | None = (
            leading_tone_per_beat[idx] if leading_tone_per_beat is not None else None
        )
        positions.append(GridPosition(
            onset=onset,
            duration=duration,
            beat_strength=bs,
            is_knot=knot is not None,
            knot_pl=knot.pitch_level if knot is not None else None,
            chord_tones=ct,
            leading_tone_degree=lt,
        ))

    return positions


def _compute_contour_targets(
    grid: list[GridPosition],
    pl_low: int,
    pl_high: int,
    contour_apex: int,
    contour_apex_pos: float,
) -> list[int]:
    midpoint: float = (pl_low + pl_high) / 2.0
    n: int = len(grid)
    targets: list[int] = []

    for i in range(n):
        frac: float = i / max(n - 1, 1)
        if frac <= contour_apex_pos:
            t: float = frac / contour_apex_pos if contour_apex_pos > 0 else 0.0
            val: float = midpoint + contour_apex * t
        else:
            t = (frac - contour_apex_pos) / (1.0 - contour_apex_pos) if contour_apex_pos < 1.0 else 0.0
            val = midpoint + contour_apex * (1.0 - t)

        clamped: int = max(pl_low, min(pl_high, round(val)))
        targets.append(clamped)

    return targets
