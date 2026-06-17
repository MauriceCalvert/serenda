"""Tests for sg_solver: CP-SAT pitch sequence solver."""

from fractions import Fraction

from subject_generator.sg_constants import CHORD_TONES
from subject_generator.harmony import (
    combined_safe_intervals,
    degree_distance,
    safe_intervals_for_distance,
)
from subject_generator.solver import (
    FixedVoice,
    ObjectiveWeights,
    SolverContext,
    solve_pitch_sequence,
)


def _default_weights(
    figure_weight: int = 100,
    ascending_bonus: int = 10,
    contrary_motion_bonus: int = 30,
    oblique_motion_bonus: int = 20,
) -> ObjectiveWeights:
    return ObjectiveWeights(
        figure_weight=figure_weight,
        ascending_bonus=ascending_bonus,
        contrary_motion_bonus=contrary_motion_bonus,
        oblique_motion_bonus=oblique_motion_bonus,
    )


def _make_ctx(**overrides) -> SolverContext:
    """Build a minimal SolverContext with sensible defaults."""
    defaults: dict = dict(
        mode="major",
        metre=(4, 4),
        harmonic_slots=["I"],
        inversion_distances=[7],
        durations=[Fraction(1, 8)] * 4,
        zone_onset=Fraction(0),
        strong_indices=[0],
        weak_indices=[1, 2, 3],
        fixed_voices=[],
        kopfmotiv_intervals=None,
        zone_tag="fortspinnung",
        closing_degrees=None,
        tonic_max_recurrence=2,
        max_leap_diatonic=4,
        contour="mixed",
        ascending_bias=0.5,
        objective_weights=_default_weights(),
        time_limit_ms=2000,
    )
    defaults.update(overrides)
    return SolverContext(**defaults)


def check_solver_respects_chord_membership() -> None:
    """Solution degree at strong beat must be in CHORD_TONES['I']."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 4)],
        strong_indices=[0],
        weak_indices=[],
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None, "Expected a solution"
    degrees, _pls = result
    assert degrees[0] in CHORD_TONES["I"], (
        f"Degree {degrees[0]} not in CHORD_TONES['I']={CHORD_TONES['I']}"
    )


def check_solver_respects_step_resolution() -> None:
    """Weak beat must be within step distance of neighbours."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 3,
        strong_indices=[0, 2],
        weak_indices=[1],
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    # Check weak-beat degree is within 2 diatonic steps of both neighbours.
    assert abs(degree_distance(d1=degrees[1], d2=degrees[0])) <= 2
    assert abs(degree_distance(d1=degrees[1], d2=degrees[2])) <= 2


def check_solver_infeasible_returns_none() -> None:
    """Truly infeasible context: conflicting closing_degrees and chord membership."""
    # Force closing degree to 4, but only allow chord tones {1,3,5} at the
    # strong beat AND require step resolution with max_leap=1. If d[-1]=4
    # and d[0] must be in {1,3,5} and all adjacent pairs within 1 step,
    # this is impossible when the note sequence is just 1 note with
    # closing_degrees={4} but chord membership requires {1,3,5}.
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 4)],
        strong_indices=[0],
        weak_indices=[],
        harmonic_slots=["I"],
        inversion_distances=[],
        closing_degrees=frozenset({4}),
        zone_tag="kadenz",
        tonic_max_recurrence=99,
    )
    result = solve_pitch_sequence(ctx=ctx)
    # d[0] must be in CHORD_TONES["I"]={1,3,5} AND d[-1]=d[0] must be in {4}.
    # No overlap => infeasible.
    assert result is None, f"Expected None for conflicting constraints, got {result}"


def check_solver_bans_oscillation() -> None:
    """Oscillation (d[k] == d[k+2]) is a HARD ban, not a priced penalty
    (#0005): the solution has zero A-B-A triples with no oscillation knob
    in the objective at all."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 5,
        strong_indices=[0, 4],
        weak_indices=[1, 2, 3],
        objective_weights=_default_weights(
            ascending_bonus=0,
            figure_weight=0,
        ),
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    # Count A-B-A triples.
    osc_count: int = sum(
        1 for k in range(len(degrees) - 2) if degrees[k] == degrees[k + 2]
    )
    assert osc_count == 0, f"Expected 0 oscillations, got {osc_count}: {degrees}"


def check_solver_rewards_figure_placement() -> None:
    """With high figure weight, solution places Kopfmotiv cell."""
    km_intervals: tuple[int, ...] = (1, 1)  # ascending by step
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 6,
        strong_indices=[0, 4],
        weak_indices=[1, 2, 3, 5],
        kopfmotiv_intervals=km_intervals,
        objective_weights=_default_weights(
            figure_weight=10000,
            ascending_bonus=0,
        ),
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    # Check that at least one subsequence of 3 consecutive notes has intervals (1, 1).
    found: bool = False
    for i in range(len(degrees) - 2):
        i1: int = degree_distance(d1=degrees[i], d2=degrees[i + 1])
        i2: int = degree_distance(d1=degrees[i + 1], d2=degrees[i + 2])
        if i1 == 1 and i2 == 1:
            found = True
            break
        # Also check inverted
        if i1 == -1 and i2 == -1:
            found = True
            break
    assert found, f"No Kopfmotiv cell found in {degrees}"


def check_solver_cs_pairwise_consonance() -> None:
    """CS solution is consonant with fixed voice at strong beats."""
    fv: FixedVoice = FixedVoice(
        degrees=[1, 3, 5, 3],
        durations=[Fraction(1, 8)] * 4,
        onsets=[Fraction(0), Fraction(1, 8), Fraction(1, 4), Fraction(3, 8)],
        distance=7,
    )
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 4,
        strong_indices=[0],
        weak_indices=[1, 2, 3],
        fixed_voices=[fv],
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    safe: frozenset[int] = safe_intervals_for_distance(dist=7)
    for k in ctx.strong_indices:
        interval: int = (fv.degrees[k] - degrees[k]) % 7
        assert interval in safe, (
            f"Interval {interval} at index {k} not in safe set {safe}"
        )


def check_realised_parallel_constraint_forbids_pitch_level_parallel() -> None:
    """#0028 ask 1: the realised-pitch coupling forbids the solved voice's
    pitch-level moves that parallel a fixed voice carrying an explicit
    contour. Falsifiable: the parallel-fifth move is INFEASIBLE, the
    contrary move into a sixth is FEASIBLE. Without the constraint both
    would solve.

    Subject (anchor oct 5): degree 1 -> 2 (pl 0 -> 1), an ascending step.
    CS (anchor oct 4, opening degree 4): F3 -> G3 (pl 0 -> 1) sounds two
    perfect fifths in similar motion -> parallel fifths -> forbidden."""
    from ortools.sat.python import cp_model

    from subject_generator.solver import _add_realised_parallel_constraints

    fv: FixedVoice = FixedVoice(
        degrees=[1, 2],
        durations=[Fraction(1, 4), Fraction(1, 4)],
        onsets=[Fraction(0), Fraction(1, 4)],
        distance=7,
        pitch_levels=[0, 1],
    )

    def _feasible(cs_pl1: int) -> bool:
        model: cp_model.CpModel = cp_model.CpModel()
        d: list = [model.new_int_var(1, 7, f"d{i}") for i in range(2)]
        pl: list = [model.new_int_var(-7, 7, f"pl{i}") for i in range(2)]
        _add_realised_parallel_constraints(
            model=model, d=d, pl=pl,
            cs_onsets=[Fraction(0), Fraction(1, 4)],
            cs_durations=[Fraction(1, 4), Fraction(1, 4)],
            fv=fv, fv_anchor_oct=5, cs_anchor_oct=4,
            pl_lb=-7, pl_ub=7, pl0=0, mode="major", cs_deg0_options=[4],
        )
        model.add(d[0] == 4)
        model.add(pl[0] == 0)
        model.add(pl[1] == cs_pl1)
        solver: cp_model.CpSolver = cp_model.CpSolver()
        return solver.solve(model) in (cp_model.OPTIMAL, cp_model.FEASIBLE)

    assert not _feasible(cs_pl1=1), (
        "parallel-fifth pitch-level move was not forbidden (#0028 ask 1)"
    )
    assert _feasible(cs_pl1=-1), (
        "contrary move into a sixth was wrongly forbidden"
    )


def check_solver_deterministic() -> None:
    """Two identical calls produce the same result."""
    ctx: SolverContext = _make_ctx()
    r1 = solve_pitch_sequence(ctx=ctx)
    r2 = solve_pitch_sequence(ctx=ctx)
    assert r1 == r2, f"Non-deterministic: {r1} != {r2}"


def check_solver_closing_degree() -> None:
    """Kadenz solution ends on a closing degree."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 4,
        zone_tag="kadenz",
        closing_degrees=frozenset({2, 5}),
        tonic_max_recurrence=99,
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    degrees, _pls = result
    assert degrees[-1] in {2, 5}, f"Last degree {degrees[-1]} not in closing set"


def check_solver_contour_descending() -> None:
    """Descending contour (fortspinnung): endpoint constraint on pitch
    levels — pl[last] <= pl[0]. Interior motion is free; per-pair
    monotonicity is only enforced in the kadenz zone."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 6,
        strong_indices=[0, 4],
        weak_indices=[1, 2, 3, 5],
        contour="descending",
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    _degrees, pls = result
    assert pls[-1] <= pls[0], (
        f"Descending contour endpoint violated: pl[0]={pls[0]} -> "
        f"pl[-1]={pls[-1]}"
    )


def check_solver_contour_kadenz_monotone() -> None:
    """Kadenz zone: pitch levels are non-ascending at every pair."""
    ctx: SolverContext = _make_ctx(
        durations=[Fraction(1, 8)] * 4,
        zone_tag="kadenz",
        closing_degrees=frozenset({1, 2, 5}),
        tonic_max_recurrence=99,
    )
    result = solve_pitch_sequence(ctx=ctx)
    assert result is not None
    _degrees, pls = result
    for i in range(len(pls) - 1):
        assert pls[i + 1] <= pls[i], f"Kadenz ascent at {i}: {pls}"
