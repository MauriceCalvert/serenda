"""Test: suspension feasibility in the CP-SAT solver.

Verifies that the solver can produce true suspensions: a note held from
a weak beat into a strong beat, forming a dissonance with the fixed voice,
then resolving downward by step to a consonance.
"""

import logging
from fractions import Fraction

import pytest

from subject_generator.sg_constants import CONSONANT_INTERVAL_CLASSES
from subject_generator.solver import (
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
    suspension_individual_bonus: int = 0,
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
        suspension_individual_bonus=suspension_individual_bonus,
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
        suspension_types=frozenset({"7-6", "2-3"}),
    )

    solved: tuple[list[int], list[int]] | None = solve_pitch_sequence(ctx=ctx)
    result: list[int] | None = None if solved is None else solved[0]

    _logger.info("--- %s ---", label)
    _logger.info("  n_positions: %d", n_positions)
    _logger.info("  strong_indices: %s", strong)
    _logger.info("  fixed_degrees: %s", fixed_degrees)
    _logger.info("  result: %s", result)

    if result is not None:
        for k in strong:
            if k > 0 and result[k] == result[k - 1]:
                fv_deg: int = fixed_degrees[k]
                interval: int = (fv_deg - result[k]) % 7
                is_dissonant: bool = interval not in CONSONANT_INTERVAL_CLASSES
                _logger.info(
                    "  pos %d: held=%d, fv=%d, interval_class=%d, dissonant=%s",
                    k, result[k], fv_deg, interval, is_dissonant,
                )
    else:
        _logger.info("  INFEASIBLE")

    return result


def check_susp_1bar_isolated() -> None:
    """1 bar, individual bonus=1000, all else 0. Feasibility check."""
    result: list[int] | None = _run_susp_test(
        label="1-bar isolated (individual_bonus=1000, all else=0)",
        n_positions=4,
        suspension_chain_bonus=0,
        suspension_individual_bonus=1000,
    )
    assert result is not None, "Solver should find a feasible solution"


@pytest.mark.xfail(
    reason="Finding #0003: suspension weights are dead fields — "
    "solve_pitch_sequence never reads suspension_types or the bonuses. "
    "Parked by v1_plan ruling 3 (wire-but-zeroed). Flips to pass when wired.",
    strict=False,
)
def check_susp_2bar_isolated() -> None:
    """2 bars, bonus=1000. Must produce at least one TRUE suspension."""
    result: list[int] | None = _run_susp_test(
        label="2-bar isolated (bonus=1000, all else=0)",
        n_positions=8,
        suspension_chain_bonus=1000,
        suspension_individual_bonus=1000,
    )
    assert result is not None, "Solver should find a feasible solution"

    # Fixed voice pattern: [1, 3, 5, 1, 1, 3, 5, 1]
    base_degrees: list[int] = [1, 3, 5, 1]
    fixed_degrees: list[int] = (base_degrees * 3)[:8]
    strong: list[int] = [i for i in range(8) if i % 2 == 0]

    # Verify at least one true suspension exists
    true_suspensions: int = 0
    for k in strong:
        if k == 0 or k >= 7:
            continue
        if result[k] == result[k - 1]:
            fv_deg: int = fixed_degrees[k]
            interval: int = (fv_deg - result[k]) % 7
            if interval not in CONSONANT_INTERVAL_CLASSES:
                # Verify resolution is consonant
                fv_deg_next: int = fixed_degrees[k + 1]
                res_interval: int = (fv_deg_next - result[k + 1]) % 7
                assert res_interval in CONSONANT_INTERVAL_CLASSES, (
                    f"Suspension at pos {k} resolves to dissonance: "
                    f"d[{k+1}]={result[k+1]}, fv={fv_deg_next}, "
                    f"interval_class={res_interval}"
                )
                true_suspensions += 1

    assert true_suspensions > 0, (
        f"No true suspensions found in result {result}. "
        f"All held notes at strong beats are consonant with the fixed voice."
    )


def check_susp_2bar_production_weights() -> None:
    """2 bars with production weights. Suspensions possible but not guaranteed."""
    result: list[int] | None = _run_susp_test(
        label="2-bar production weights",
        n_positions=8,
        suspension_chain_bonus=40,
        suspension_individual_bonus=20,
        figure_weight=100,
        contrary_motion_bonus=30,
        oscillation_penalty=50,
        ascending_bonus=10,
        oblique_motion_bonus=20,
    )
    assert result is not None, "Solver should find a feasible solution"

    # Verify no suspension resolves to dissonance
    base_degrees: list[int] = [1, 3, 5, 1]
    fixed_degrees: list[int] = (base_degrees * 3)[:8]
    strong: list[int] = [i for i in range(8) if i % 2 == 0]

    for k in strong:
        if k == 0 or k >= 7:
            continue
        if result[k] == result[k - 1]:
            fv_deg: int = fixed_degrees[k]
            interval: int = (fv_deg - result[k]) % 7
            if interval not in CONSONANT_INTERVAL_CLASSES:
                fv_deg_next: int = fixed_degrees[k + 1]
                res_interval: int = (fv_deg_next - result[k + 1]) % 7
                assert res_interval in CONSONANT_INTERVAL_CLASSES, (
                    f"Suspension at pos {k} resolves to dissonance: "
                    f"d[{k+1}]={result[k+1]}, fv={fv_deg_next}, "
                    f"interval_class={res_interval}"
                )
