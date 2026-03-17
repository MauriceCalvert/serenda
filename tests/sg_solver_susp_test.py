"""Diagnostic test: suspension feasibility in the CP-SAT solver.

DIAG-SUSP Step 3: Isolates suspension behaviour by setting
suspension_chain_bonus absurdly high and all other weights to 0.

Test A (1 bar): 4 crotchet positions, as specified in the task.
Test B (2 bars): 8 crotchet positions, giving enough strong beats
   for the chain bonus to fire.
"""

import logging
from fractions import Fraction

from src.subject_generator.sg_solver import (
    FixedVoice,
    ObjectiveWeights,
    SolverContext,
    solve_pitch_sequence,
)

logging.basicConfig(level=logging.INFO)
_logger: logging.Logger = logging.getLogger(__name__)


def _run_susp_test(
    label: str,
    n_positions: int,
    suspension_chain_bonus: int,
    figure_weight: int = 0,
    contrary_motion_bonus: int = 0,
    oscillation_penalty: int = 0,
    ascending_bonus: int = 0,
    oblique_motion_bonus: int = 0,
) -> list[int] | None:
    """Run the solver with the given weights and report results."""
    durations: list[Fraction] = [Fraction(1, 4)] * n_positions
    onsets: list[Fraction] = [Fraction(i, 4) for i in range(n_positions)]

    # Fixed voice: simple I-iii-V-I pattern, repeated if >4 positions
    base_degrees: list[int] = [1, 3, 5, 1]
    fixed_degrees: list[int] = (base_degrees * ((n_positions // 4) + 1))[:n_positions]
    fixed_durations: list[Fraction] = durations[:]
    fixed_onsets: list[Fraction] = onsets[:]

    fv: FixedVoice = FixedVoice(
        degrees=fixed_degrees,
        durations=fixed_durations,
        onsets=fixed_onsets,
        distance=7,
    )

    # Strong beats: positions 0, 2, 4, 6, ... (beat_pos % 2 == 0)
    strong: list[int] = [i for i in range(n_positions) if i % 2 == 0]
    weak: list[int] = [i for i in range(n_positions) if i % 2 != 0]

    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=figure_weight,
        oscillation_penalty=oscillation_penalty,
        ascending_bonus=ascending_bonus,
        contrary_motion_bonus=contrary_motion_bonus,
        oblique_motion_bonus=oblique_motion_bonus,
        suspension_chain_bonus=suspension_chain_bonus,
    )

    ctx: SolverContext = SolverContext(
        mode="major",
        metre=(4, 4),
        harmonic_slots=["I"],
        inversion_distances=[7],
        durations=durations,
        zone_onset=Fraction(0),
        strong_indices=strong,
        weak_indices=weak,
        fixed_voices=[fv],
        kopfmotiv_intervals=None,
        zone_tag="cs_fortspinnung",
        closing_degrees=None,
        tonic_max_recurrence=99,
        max_leap_diatonic=3,
        contour="mixed",
        ascending_bias=0.5,
        objective_weights=weights,
        time_limit_ms=5000,
        allow_suspensions=True,
        suspension_types=frozenset({"7-6", "2-3"}),
    )

    result: list[int] | None = solve_pitch_sequence(ctx=ctx)

    _logger.info("--- %s ---", label)
    _logger.info("  n_positions: %d", n_positions)
    _logger.info("  strong_indices: %s", strong)
    _logger.info("  weak_indices: %s", weak)
    _logger.info("  fixed_degrees: %s", fixed_degrees)
    _logger.info("  suspension_chain_bonus: %d", suspension_chain_bonus)
    _logger.info("  result: %s", result)

    if result is not None:
        held_at_strong: list[int] = []
        for k in strong:
            if k > 0 and result[k] == result[k - 1]:
                held_at_strong.append(k)
        _logger.info("  held notes at strong beats (d[k]==d[k-1]): %s", held_at_strong)
    else:
        _logger.info("  INFEASIBLE")

    return result


def check_susp_1bar_isolated() -> None:
    """Step 3: 1 bar, suspension_chain_bonus=1000, all else 0."""
    result: list[int] | None = _run_susp_test(
        label="1-bar isolated (bonus=1000, all else=0)",
        n_positions=4,
        suspension_chain_bonus=1000,
    )
    assert result is not None, "Solver should find a feasible solution"


def check_susp_2bar_isolated() -> None:
    """Extended: 2 bars, enough strong beats for chain bonus to fire."""
    result: list[int] | None = _run_susp_test(
        label="2-bar isolated (bonus=1000, all else=0)",
        n_positions=8,
        suspension_chain_bonus=1000,
    )
    assert result is not None, "Solver should find a feasible solution"


def check_susp_2bar_production_weights() -> None:
    """Step 4: 2 bars with production weights."""
    result: list[int] | None = _run_susp_test(
        label="2-bar production weights",
        n_positions=8,
        suspension_chain_bonus=40,
        figure_weight=100,
        contrary_motion_bonus=30,
        oscillation_penalty=50,
        ascending_bonus=10,
        oblique_motion_bonus=20,
    )
    assert result is not None, "Solver should find a feasible solution"
