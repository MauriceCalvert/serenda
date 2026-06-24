"""Regression for #0025: the CS solver honours a hold in its fixed prefix.

Affect-owned gesture admission (#0027) admits repeated-note (hold) heads
-- the enumerator's interest gates no longer judge a curated gesture, so
an allow-listed hold head reaches the pool; the transformed CS kopfmotiv
then carries that hold into the solver's fixed prefix. The generative
ADJACENT repeated-degree
ban (solver.py) must not contradict the fixed prefix data, or a hold-based
head's CS goes infeasible and the head is silently dropped (D015). The k+2
OSCILLATION ban stays unconditional: _adjust_for_consonance can leave a
k+2 oscillation in a v8 CS prefix and the solver's rejection of it is
load-bearing for byte-identity, so an oscillating prefix is still rejected
by design. These tests drive the solver directly with both shapes.
"""

from fractions import Fraction

from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
    solve_pitch_sequence,
)


def _weights() -> ObjectiveWeights:
    return ObjectiveWeights(
        figure_weight=100,
        ascending_bonus=10,
    )


def _cp_weights() -> CounterpointWeights:
    return CounterpointWeights(contrary_motion_bonus=30)


def _cs_ctx(
    prefix_degrees: list[int],
    n_notes: int,
) -> SolverContext:
    """A CS-zone solver context with a fixed (possibly repeating) prefix."""
    return SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"],
            inversion_distances=[7],
            durations=[Fraction(1, 4)] * n_notes,
            zone_onset=Fraction(0),
            strong_indices=[0, 2],
            weak_indices=[i for i in range(n_notes) if i not in (0, 2)],
            kopfmotiv_intervals=None,
            zone_tag="cs",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=4,
            contour="mixed",
            prefix_degrees=prefix_degrees,
        ),
        register=RegisterBounds(),
        counterpoint=CounterpointSpec(fixed_voices=[]),
        objective_weights=_weights(),
        counterpoint_weights=_cp_weights(),
        time_limit_ms=2000,
    )


def _degree_consistent(degrees: list[int], pitch_levels: list[int]) -> bool:
    """L025 invariant: pitch level tracks the degree mod the diatonic scale."""
    base: int = degrees[0] - 1
    return all(
        (base + pl) % 7 + 1 == deg
        for deg, pl in zip(degrees, pitch_levels)
    )


def check_cs_solver_preserves_single_hold_prefix() -> None:
    """An adjacent-hold prefix [1, 1] solves and keeps the repeated degree."""
    result = solve_pitch_sequence(ctx=_cs_ctx(prefix_degrees=[1, 1], n_notes=4))
    assert result is not None, "hold prefix [1, 1] must be feasible (#0025)"
    degrees, pitch_levels = result
    assert degrees[0] == 1 and degrees[1] == 1, (
        f"prefix hold not preserved: {degrees}"
    )
    assert pitch_levels[0] == pitch_levels[1], (
        f"hold pitch levels diverge: {pitch_levels}"
    )
    assert _degree_consistent(degrees=degrees, pitch_levels=pitch_levels), (
        f"degrees {degrees} desync from pitch levels {pitch_levels}"
    )


def check_cs_solver_rejects_oscillating_prefix() -> None:
    """A k+2 oscillation prefix [1, 3, 1] stays rejected (load-bearing ban).

    Only the ADJACENT repeat ban is carved out for the prefix; the k+2
    oscillation ban is unconditional because _adjust_for_consonance can
    produce such a prefix in the v8 path and the solver's rejection of it
    is load-bearing for byte-identity (#0025).
    """
    result = solve_pitch_sequence(ctx=_cs_ctx(prefix_degrees=[1, 3, 1], n_notes=4))
    assert result is None, (
        "oscillating prefix [1, 3, 1] must stay infeasible: the k+2 ban is "
        "retained for byte-identity (#0025)"
    )
