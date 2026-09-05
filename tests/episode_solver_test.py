"""Tests for episode_solver.py (section 9 of the spec)."""
from __future__ import annotations

import time
from dataclasses import replace
from fractions import Fraction

import pytest

from episode.solver_path import adjacent_neighbours
from episode.episode_solver import (
    PERFECT_INTERVAL_CLASSES,
    EpisodeKnot,
    ExistingVoiceGrid,
    FrozenNeighbour,
    PairVoiceInput,
    SolverConfig,
    solve_episode_pair,
    chord_tone_cost,
    contour_cost,
    direct_perfect_cost,
    dissonance_at_departure,
    hard_constraint_cost,
    interval_quality_cost,
    leap_recovery_cost,
    load_solver_config,
    motion_cost,
    phrase_position_cost,
    pitch_return_cost,
    run_penalty,
    solve_episode_voice,
    spacing_cost,
    step_cost,
    transition_cost,
    voice_crossing_cost,
    zigzag_cost,
)


# ---------------------------------------------------------------------------
# 9.1 Cost Function Unit Tests
# ---------------------------------------------------------------------------


class CheckStepCost:
    def check_step_cost_values(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert step_cost(prev_pl=0, curr_pl=0, config=cfg) == 15.0
        assert step_cost(prev_pl=0, curr_pl=1, config=cfg) == 0.0
        assert step_cost(prev_pl=0, curr_pl=-1, config=cfg) == 0.0
        assert step_cost(prev_pl=0, curr_pl=2, config=cfg) == 1.5
        assert step_cost(prev_pl=0, curr_pl=3, config=cfg) == 5.0
        assert step_cost(prev_pl=0, curr_pl=7, config=cfg) == 25.0
        assert step_cost(prev_pl=0, curr_pl=8, config=cfg) == 30.0


class CheckMotionCost:
    def check_motion_cost_contrary(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert motion_cost(0, 2, 0, -1, cfg) == cfg.contrary_bonus

    def check_motion_cost_similar(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert motion_cost(0, 2, 0, 3, cfg) == cfg.similar_penalty

    def check_motion_cost_oblique(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert motion_cost(0, 2, 5, 5, cfg) == cfg.oblique_bonus
        assert motion_cost(3, 3, 5, 5, cfg) == cfg.oblique_bonus


class CheckDirectPerfectCost:
    def check_direct_perfect_similar_into_fifth(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = direct_perfect_cost(
            prev_follower_pl=3, curr_follower_pl=4,
            prev_leader_pl=-1, curr_leader_pl=0,
            curr_follower_degree=5, curr_leader_degree=1,
            config=cfg,
        )
        assert cost == cfg.direct_perfect_cost

    def check_direct_perfect_contrary_into_fifth(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = direct_perfect_cost(
            prev_follower_pl=0, curr_follower_pl=2,
            prev_leader_pl=0, curr_leader_pl=-1,
            curr_follower_degree=3, curr_leader_degree=5,
            config=cfg,
        )
        assert cost == 0.0


class CheckDissonanceCost:
    def check_dissonance_passing_tone_weak_beat(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = dissonance_at_departure(
            follower_degree=2, leader_degree=1,
            beat_strength="weak",
            approach_pl=0, departure_pl=2, follower_pl=1,
            leader_pl=-7, mode="major", config=cfg,
        )
        assert cost == cfg.passing_tone_cost

    def check_dissonance_suspension_reward(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = dissonance_at_departure(
            follower_degree=6, leader_degree=5,
            beat_strength="strong",
            approach_pl=4, departure_pl=3, follower_pl=4,
            leader_pl=-3, mode="major", config=cfg,
        )
        assert cost == cfg.suspension_reward

    def check_dissonance_unprepared_strong(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = dissonance_at_departure(
            follower_degree=6, leader_degree=5,
            beat_strength="strong",
            approach_pl=2, departure_pl=6, follower_pl=4,
            leader_pl=-3, mode="major", config=cfg,
        )
        assert cost == cfg.unprepared_strong_dissonance


class CheckTritone:
    def check_tritone_surcharge(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = dissonance_at_departure(
            follower_degree=4, leader_degree=7,
            beat_strength="weak",
            approach_pl=2, departure_pl=4, follower_pl=3,
            leader_pl=-4, mode="major", config=cfg,
        )
        assert cost >= cfg.tritone_surcharge

    def check_tritone_treated_as_dissonant(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = dissonance_at_departure(
            follower_degree=4, leader_degree=7,
            beat_strength="strong",
            approach_pl=None, departure_pl=4,
            follower_pl=3, leader_pl=-4,
            mode="major", config=cfg,
        )
        assert cost > 0


class CheckSpacingCost:
    def check_spacing_ideal_zone(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert spacing_cost(follower_pl=0, leader_pl=-10, config=cfg) == 0.0

    def check_spacing_too_close(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = spacing_cost(follower_pl=0, leader_pl=-3, config=cfg)
        assert cost > 0


class CheckVoiceCrossing:
    def check_voice_crossing_penalised(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = voice_crossing_cost(
            follower_pl=5, leader_pl=3, is_above=True, config=cfg,
        )
        assert cost == cfg.voice_crossing_base + cfg.voice_crossing_per_step * 2

    def check_voice_crossing_no_crossing(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost: float = voice_crossing_cost(
            follower_pl=0, leader_pl=5, is_above=True, config=cfg,
        )
        assert cost == 0.0


class CheckLeapRecovery:
    def check_leap_recovery_after_third(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert leap_recovery_cost(prev_prev_pl=0, prev_pl=2, curr_pl=1, config=cfg) == 0.0
        assert leap_recovery_cost(prev_prev_pl=0, prev_pl=2, curr_pl=3, config=cfg) == cfg.leap_no_recovery


class CheckZigzag:
    def check_zigzag_detection(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert zigzag_cost(prev_prev_pl=0, prev_pl=1, curr_pl=0, config=cfg) == cfg.zigzag_cost
        assert zigzag_cost(prev_prev_pl=0, prev_pl=1, curr_pl=-1, config=cfg) == 0.0


class CheckRunPenalty:
    def check_run_penalty_under_threshold(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert run_penalty(run_count=3, config=cfg) == 0.0
        assert run_penalty(run_count=4, config=cfg) == 0.0

    def check_run_penalty_over_threshold(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert run_penalty(run_count=5, config=cfg) == cfg.run_penalty_per_step * 1
        assert run_penalty(run_count=6, config=cfg) == cfg.run_penalty_per_step * 2


class CheckChordTone:
    def check_chord_tone_on_strong_beat(self) -> None:
        cfg: SolverConfig = load_solver_config()
        assert chord_tone_cost(1, frozenset({1, 3, 5}), "strong", cfg) == 0.0
        assert chord_tone_cost(2, frozenset({1, 3, 5}), "strong", cfg) == cfg.non_chord_tone_cost
        assert chord_tone_cost(2, frozenset({1, 3, 5}), "weak", cfg) == 0.0


# ---------------------------------------------------------------------------
# 9.2 Hard Constraint Tests
# ---------------------------------------------------------------------------


class CheckHardConstraints:
    def check_hc1_stasis_blocks(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost, rule = hard_constraint_cost(
            prev_prev_pl=5, prev_pl=5, curr_pl=5,
            leader_prev_pl=0, leader_curr_pl=0,
            prev_degree=6, curr_degree=6,
            leader_prev_degree=1, leader_curr_degree=1,
            config=cfg,
        )
        assert cost == float("inf")
        assert "stasis" in rule

    def check_hc1_single_repeat_blocked(self) -> None:
        """HC1 as-built: ANY immediate pitch repetition is stasis (INF),
        not just three in a row. prev_prev_pl is kept in the signature
        for grid context but HC1 no longer consults it."""
        cfg: SolverConfig = load_solver_config()
        cost, rule = hard_constraint_cost(
            prev_prev_pl=4, prev_pl=5, curr_pl=5,
            leader_prev_pl=0, leader_curr_pl=0,
            prev_degree=6, curr_degree=6,
            leader_prev_degree=1, leader_curr_degree=1,
            config=cfg,
        )
        assert cost == float("inf")
        assert "stasis" in rule

    def check_hc3_parallel_fifths_blocked(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost, rule = hard_constraint_cost(
            prev_prev_pl=None, prev_pl=0, curr_pl=1,
            leader_prev_pl=-4, leader_curr_pl=-3,
            prev_degree=1, curr_degree=2,
            leader_prev_degree=4, leader_curr_degree=5,
            config=cfg,
        )
        assert cost == float("inf")
        assert "parallel" in rule

    def check_hc3_contrary_into_fifth_allowed(self) -> None:
        cfg: SolverConfig = load_solver_config()
        cost, rule = hard_constraint_cost(
            prev_prev_pl=None, prev_pl=0, curr_pl=1,
            leader_prev_pl=-3, leader_curr_pl=-4,
            prev_degree=1, curr_degree=2,
            leader_prev_degree=5, leader_curr_degree=4,
            config=cfg,
        )
        assert cost == 0.0


# ---------------------------------------------------------------------------
# 9.3 Solver Integration Tests
# ---------------------------------------------------------------------------


class CheckSolverIntegration:
    def check_solve_all_knots_returns_knots(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
            EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
            EpisodeKnot(onset=Fraction(3, 4), degree=1, pitch_level=0),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (k.onset, Fraction(1, 4)) for k in knots
        ]
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=None,
            pl_low=-7, pl_high=7,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
        )
        assert result.degrees == (1, 2, 3, 1)
        assert result.pitch_levels == (0, 1, 2, 0)
        assert result.total_cost < float("inf")

    def check_solve_prefers_stepwise(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(3, 4), degree=4, pitch_level=3),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
            (Fraction(3, 4), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=None,
            pl_low=-7, pl_high=7,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
        )
        assert result.pitch_levels == (0, 1, 2, 3)

    def check_solve_avoids_parallel_fifths(self) -> None:
        leader = ExistingVoiceGrid(
            degrees=(1, 2, 3, 4),
            pitch_levels=(0, 1, 2, 3),
            opening_degree=1,
            is_above=True,
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=0),
            EpisodeKnot(onset=Fraction(3, 4), degree=1, pitch_level=3),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
            (Fraction(3, 4), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=leader,
            pl_low=-7, pl_high=7,
            opening_degree=5,
            metre=(4, 4),
            mode="major",
        )
        for i in range(1, len(result.degrees)):
            prev_iv: int = (result.degrees[i - 1] - leader.degrees[i - 1]) % 7
            curr_iv: int = (result.degrees[i] - leader.degrees[i]) % 7
            if prev_iv in PERFECT_INTERVAL_CLASSES and curr_iv in PERFECT_INTERVAL_CLASSES:
                if prev_iv == curr_iv:
                    f_dir: int = result.pitch_levels[i] - result.pitch_levels[i - 1]
                    l_dir: int = leader.pitch_levels[i] - leader.pitch_levels[i - 1]
                    assert not (
                        f_dir != 0 and l_dir != 0 and (f_dir > 0) == (l_dir > 0)
                    ), f"Parallel perfect at position {i}"

    def check_solve_rejects_parallel_via_pre_attack_leader(self) -> None:
        """A leader move that lands between this voice's attacks (a figure
        or neighbour during its sustain) completes a realised D013 parallel
        the attack-sampled check cannot see (#0023). pre_pitch_levels carry
        the leader's value at the common offset just before each attack, so
        the parallel block fires.

        Setup: leader (above) reads (8,8,7) at the follower's three
        attacks — STATIC across the first transition, so the attack-sampled
        previous (8) never parallels. But the leader dipped to pl 7 between
        the first two attacks (pre=(8,7,8)); against the follower's
        sustained pl 0 that is an octave, and the follower's only
        non-stasis move (to pl 1, an octave against the sounding pl 8)
        completes parallel octaves at the pre-frame offsets. With the
        range stasis-locking every other option, that parallel IS the only
        path: without pre the solver takes it; with pre it is blocked."""
        sounding: tuple[int, ...] = (8, 8, 7)
        degrees: tuple[int, ...] = tuple(((p) % 7) + 1 for p in sounding)
        pre: tuple[int, ...] = (8, 7, 8)
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
        ]

        def _solve(pre_pls: tuple[int, ...] | None):
            leader = ExistingVoiceGrid(
                degrees=degrees, pitch_levels=sounding,
                opening_degree=1, is_above=True, pre_pitch_levels=pre_pls,
            )
            return solve_episode_voice(
                rhythm_grid=grid, knots=knots, existing_voice=leader,
                pl_low=0, pl_high=2, opening_degree=1,
                metre=(4, 4), mode="major",
            )

        # Control: the attack-sampled check is blind to the dip, so the
        # parallel path (0, 1, 2) is taken — this IS the leak.
        control = _solve(None)
        assert control is not None and control.pitch_levels == (0, 1, 2), (
            f"control should expose the leak, got "
            f"{None if control is None else control.pitch_levels}"
        )

        # Fix: pre_pitch_levels reveal the dip; the only path parallels and
        # is now hard-blocked, so the solve fails rather than emit it.
        fixed = _solve(pre)
        assert fixed is None or fixed.pitch_levels != (0, 1, 2), (
            f"pre-attack parallel was not prevented, got "
            f"{None if fixed is None else fixed.pitch_levels}"
        )

    def check_solve_suspension_preferred(self) -> None:
        leader = ExistingVoiceGrid(
            degrees=(4, 4, 4, 4),
            pitch_levels=(-4, -4, -4, -4),
            opening_degree=4,
            is_above=False,
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=4),
            EpisodeKnot(onset=Fraction(3, 4), degree=4, pitch_level=3),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
            (Fraction(3, 4), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=leader,
            pl_low=-7, pl_high=14,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
        )
        assert result.total_cost < float("inf")
        assert len(result.degrees) == 4

    def check_solve_no_existing_voice(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1), degree=5, pitch_level=-3),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
            (Fraction(3, 4), Fraction(1, 4)),
            (Fraction(1), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=None,
            pl_low=-7, pl_high=7,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
        )
        assert result.total_cost < float("inf")
        assert result.pitch_levels[0] == 0
        assert result.pitch_levels[-1] == -3

    def check_solve_fallback_on_infeasible(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(3, 4), degree=2, pitch_level=1),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(i, 4), Fraction(1, 4)) for i in range(4)
        ]
        leader = ExistingVoiceGrid(
            degrees=(5, 5, 5, 5),
            pitch_levels=(-4, -4, -4, -4),
            opening_degree=5,
            is_above=False,
        )
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=leader,
            pl_low=0, pl_high=1,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
        )
        assert result.total_cost < float("inf")

    def check_solve_contour_shapes_path(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(2), degree=1, pitch_level=0),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(i, 4), Fraction(1, 4)) for i in range(9)
        ]

        result_early = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major",
            contour_apex=4, contour_apex_pos=0.3,
        )
        result_late = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major",
            contour_apex=4, contour_apex_pos=0.7,
        )
        early_max_idx: int = result_early.pitch_levels.index(max(result_early.pitch_levels))
        late_max_idx: int = result_late.pitch_levels.index(max(result_late.pitch_levels))
        assert early_max_idx < late_max_idx

    def check_solve_chord_tone_preference(self) -> None:
        # Test that chord-tone cost breaks ties between otherwise equal
        # melodic paths. Setup: symmetric knots (pl=0 -> pl=0), free
        # position where upward step (degree 2, chord tone) and downward
        # step (degree 7, non-chord tone) have equal step costs.
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=0),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=None,
            pl_low=-7, pl_high=7,
            opening_degree=1,
            metre=(2, 4),
            mode="major",
            contour_apex=0,
            chord_tones_per_beat=[
                frozenset({1, 3, 5}),
                frozenset({2, 4, 6}),
                frozenset({1, 3, 5}),
            ],
        )
        # Degree 2 (pl=1) is a chord tone of ii; degree 7 (pl=-1) is not.
        # Both have equal step costs, so chord-tone cost breaks the tie.
        assert result.degrees[1] in {2, 4, 6}


# ---------------------------------------------------------------------------
# 9.4 Edge Case Tests
# ---------------------------------------------------------------------------


class CheckEdgeCases:
    def check_solve_two_positions_minimal(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major",
        )
        assert len(result.degrees) == 2
        assert result.total_cost < float("inf")

    def check_solve_single_free_position(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
        ]
        result = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major",
        )
        assert result.pitch_levels[0] == 0
        assert result.pitch_levels[2] == 2
        assert result.pitch_levels[1] == 1

    def check_solve_wide_range_prefers_centre(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(2), degree=1, pitch_level=0),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(i, 4), Fraction(1, 4)) for i in range(9)
        ]
        result = solve_episode_voice(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            pl_low=-14, pl_high=14, opening_degree=1,
            metre=(4, 4), mode="major",
        )
        for pl in result.pitch_levels:
            assert -8 <= pl <= 8

    def check_knots_outside_range_widen_it(self) -> None:
        """Knot PLs outside [pl_low, pl_high] do not assert: the range
        is widened to include them — the skeleton is authoritative."""
        result = solve_episode_voice(
            rhythm_grid=[
                (Fraction(0), Fraction(1, 4)),
                (Fraction(1, 4), Fraction(1, 4)),
            ],
            knots=[
                EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                EpisodeKnot(onset=Fraction(1, 4), degree=1, pitch_level=10),
            ],
            existing_voice=None,
            pl_low=-7, pl_high=7,
            opening_degree=1, metre=(4, 4), mode="major",
        )
        assert result.pitch_levels[0] == 0
        assert result.pitch_levels[-1] == 10

    def check_assertion_mismatched_grid_lengths(self) -> None:
        with pytest.raises(AssertionError):
            solve_episode_voice(
                rhythm_grid=[
                    (Fraction(0), Fraction(1, 4)),
                    (Fraction(1, 4), Fraction(1, 4)),
                ],
                knots=[
                    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                    EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
                ],
                existing_voice=ExistingVoiceGrid(
                    degrees=(1, 2, 3),
                    pitch_levels=(0, 1, 2),
                    opening_degree=1, is_above=True,
                ),
                pl_low=-7, pl_high=7,
                opening_degree=1, metre=(4, 4), mode="major",
            )


# ---------------------------------------------------------------------------
# 9.6 Performance Test
# ---------------------------------------------------------------------------


class CheckPerformance:
    def check_solve_12_position_under_100ms(self) -> None:
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(11, 4), degree=5, pitch_level=-3),
        ]
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(i, 4), Fraction(1, 4)) for i in range(12)
        ]
        leader = ExistingVoiceGrid(
            degrees=tuple(((i % 7) + 1) for i in range(12)),
            pitch_levels=tuple(range(-5, 7)),
            opening_degree=3,
            is_above=True,
        )
        start: float = time.perf_counter()
        result = solve_episode_voice(
            rhythm_grid=grid,
            knots=knots,
            existing_voice=leader,
            pl_low=-10, pl_high=10,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
        )
        elapsed: float = time.perf_counter() - start
        assert elapsed < 0.1
        assert result.total_cost < float("inf")


# ---------------------------------------------------------------------------
# v1.2 Phase R item 7: suspension zone gate + chain reward
# ---------------------------------------------------------------------------


class CheckSuspensionZoneAndChain:
    def _licensed_repeat_cost(
        self, phrase_position: float, prev_prev_pl: int | None,
    ) -> tuple[float, dict]:
        """transition_cost for a repeat into a strong-beat dissonance
        (degree 5 vs leader degree 4 = interval class 1)."""
        cfg = load_solver_config()
        # follower degree at pl 4 from opening 1 = 5; leader degree at
        # pl 0 from opening 4 = 4 -> interval class 1, dissonant.
        return transition_cost(
            prev_prev_pl=prev_prev_pl,
            prev_pl=4, curr_pl=4,
            leader_prev_pl=0, leader_curr_pl=0,
            prev_beat_strength="weak", curr_beat_strength="strong",
            prev_prev_beat_strength="strong" if prev_prev_pl is not None else None,
            run_count=0,
            phrase_position=phrase_position,
            target_pl=0, contour_target_pl=4,
            chord_tones=None, mode="major",
            opening_degree=1, leader_opening_degree=4,
            config=cfg,
        )

    def check_license_blocked_before_the_zone(self) -> None:
        cost, breakdown = self._licensed_repeat_cost(
            phrase_position=0.2, prev_prev_pl=None,
        )
        assert cost == float("inf")
        assert breakdown.get("rule") == "stasis"

    def check_license_open_inside_the_zone(self) -> None:
        cost, _ = self._licensed_repeat_cost(
            phrase_position=0.9, prev_prev_pl=None,
        )
        assert cost < float("inf")

    def check_chain_link_earns_the_reward(self) -> None:
        cfg = load_solver_config()
        # prev reached by a step DOWN (prev_prev = prev + 1): the
        # preparation is the previous resolution -> chain link.
        cost_chain, bd_chain = self._licensed_repeat_cost(
            phrase_position=0.9, prev_prev_pl=5,
        )
        cost_single, bd_single = self._licensed_repeat_cost(
            phrase_position=0.9, prev_prev_pl=6,
        )
        assert bd_chain.get("suspension_chain") == cfg.suspension_chain_reward
        assert "suspension_chain" not in bd_single
        assert cost_chain < cost_single


class CheckLeadingToneBonus:
    """Findings #0046/#0047: the leading_tone_bonus must be able to pull
    the solved voice onto a functioning dominant's leading-tone degree,
    and must be perfectly inert at its default weight 0 (the
    no-default-without-audition contract)."""

    # C major, opening_degree 1: degree = (pl % 7) + 1. So pl 1 -> deg 2
    # (stepwise filler) and pl -1 -> deg 7 (the leading tone). The free
    # interior position can take either; only the bonus distinguishes.
    _KNOTS: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
    ]
    _GRID: list[tuple[Fraction, Fraction]] = [
        (Fraction(0), Fraction(1, 4)),
        (Fraction(1, 4), Fraction(1, 4)),
        (Fraction(1, 2), Fraction(1, 4)),
    ]
    # Only the interior position warrants a leading tone (deg 7).
    _LT: list[int | None] = [None, 7, None]

    def _solve(self, bonus: float, lt: list[int | None] | None):
        cfg: SolverConfig = replace(
            load_solver_config(), leading_tone_bonus=bonus,
        )
        return solve_episode_voice(
            rhythm_grid=self._GRID,
            knots=self._KNOTS,
            existing_voice=None,
            pl_low=-7, pl_high=7,
            opening_degree=1,
            metre=(4, 4),
            mode="major",
            leading_tone_per_beat=lt,
            config=cfg,
        )

    def check_default_weight_does_not_reach_the_leading_tone(self) -> None:
        """At bonus 0 the stepwise filler (deg 2) wins; the leading tone
        is not sounded. This is the arm the bonus must overturn."""
        result = self._solve(bonus=0.0, lt=self._LT)
        assert result is not None
        assert result.degrees[1] != 7, (
            f"interior reached deg 7 at zero bonus: {result.degrees}"
        )

    def check_strong_bonus_pulls_onto_the_leading_tone(self) -> None:
        """A strong negative bonus flips the interior onto deg 7 -- the
        term shifts the argmin (it is not dead, the #0050 failure mode)."""
        result = self._solve(bonus=-100.0, lt=self._LT)
        assert result is not None
        assert result.degrees[1] == 7, (
            f"strong bonus failed to reach deg 7: {result.degrees}"
        )

    def check_zero_weight_is_byte_identical_with_or_without_targets(
        self,
    ) -> None:
        """Identity: at bonus 0 the solve is unchanged whether or not the
        leading-tone targets are supplied (wired-but-inert)."""
        with_lt = self._solve(bonus=0.0, lt=self._LT)
        without_lt = self._solve(bonus=0.0, lt=None)
        assert with_lt is not None and without_lt is not None
        assert with_lt.degrees == without_lt.degrees
        assert with_lt.pitch_levels == without_lt.pitch_levels
        assert with_lt.total_cost == without_lt.total_cost

    def check_bonus_only_fires_where_a_dominant_warrants_it(self) -> None:
        """A None position is never rewarded: with the leading tone
        warranted NOWHERE, even a strong bonus leaves the stepwise
        solution intact (the term is scoped to functioning dominants)."""
        result = self._solve(bonus=-100.0, lt=[None, None, None])
        assert result is not None
        assert result.degrees[1] != 7, (
            f"bonus fired without a warrant: {result.degrees}"
        )


# ---------------------------------------------------------------------------
# 9.x Joint pair solve (#0057 / #0054 / #0044 / #0050 / #0051 / #0052)
# ---------------------------------------------------------------------------


def _quarter_grid(n: int) -> list[tuple[Fraction, Fraction]]:
    return [(Fraction(i, 4), Fraction(1, 4)) for i in range(n)]


def _merged_parallels(
    leader,
    follower,
    l_grid: list[tuple[Fraction, Fraction]],
    f_grid: list[tuple[Fraction, Fraction]],
    l_od: int,
    f_od: int,
) -> list[Fraction]:
    """Onsets where the realised pair forms a parallel perfect across the
    previous merged common offset (the surface the checker would flag)."""
    def deg(pl: int, od: int) -> int:
        return ((od - 1 + pl) % 7) + 1

    l_at: dict[Fraction, int] = {
        o: leader.pitch_levels[i] for i, (o, _d) in enumerate(l_grid)
    }
    f_at: dict[Fraction, int] = {
        o: follower.pitch_levels[i] for i, (o, _d) in enumerate(f_grid)
    }
    merged: list[Fraction] = sorted(set(l_at) | set(f_at))
    l_sound: list[int] = []
    f_sound: list[int] = []
    lc: int = l_at[merged[0]]
    fc: int = f_at[merged[0]]
    for o in merged:
        lc = l_at.get(o, lc)
        fc = f_at.get(o, fc)
        l_sound.append(lc)
        f_sound.append(fc)
    bad: list[Fraction] = []
    for i in range(1, len(merged)):
        l_dir: int = l_sound[i] - l_sound[i - 1]
        f_dir: int = f_sound[i] - f_sound[i - 1]
        if l_dir == 0 or f_dir == 0:
            continue
        prev_iv: int = (deg(f_sound[i - 1], f_od) - deg(l_sound[i - 1], l_od)) % 7
        curr_iv: int = (deg(f_sound[i], f_od) - deg(l_sound[i], l_od)) % 7
        if (
            prev_iv in PERFECT_INTERVAL_CLASSES
            and curr_iv in PERFECT_INTERVAL_CLASSES
            and prev_iv == curr_iv
            and (l_dir > 0) == (f_dir > 0)
        ):
            bad.append(merged[i])
    return bad


class CheckSolveEpisodePair:
    def check_clean_pair_returns_knots(self) -> None:
        """A consonant, parallel-free all-knot pair solves to exactly its
        knots (the constraint must not distort a clean skeleton)."""
        grid = _quarter_grid(4)
        leader = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=o, degree=((2 + (i % 2)) % 7) + 1,
                               pitch_level=2 + (i % 2))
                   for i, (o, _d) in enumerate(grid)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
        )
        follower = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=o, degree=((i % 2)) + 1, pitch_level=i % 2)
                   for i, (o, _d) in enumerate(grid)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
        )
        out = solve_episode_pair(leader=leader, follower=follower,
                                 metre=(4, 4), mode="major")
        assert out is not None, "clean pair must be feasible"
        lr, fr = out
        assert lr.pitch_levels == (2, 3, 2, 3), lr.pitch_levels
        assert fr.pitch_levels == (0, 1, 0, 1), fr.pitch_levels

    def check_rejects_pinned_parallel_fifths(self) -> None:
        """Two all-knot voices pinned into ascending parallel fifths have no
        feasible realised path -> None (the residue the planner must fix,
        #0054). FALSIFIES the HC3 veto: drop it and this returns a result."""
        grid = _quarter_grid(2)
        leader = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                   EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
        )
        follower = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=4),
                   EpisodeKnot(onset=Fraction(1, 4), degree=6, pitch_level=5)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
        )
        out = solve_episode_pair(leader=leader, follower=follower,
                                 metre=(4, 4), mode="major")
        assert out is None, "pinned parallel fifths must be infeasible"

    # Three half-notes: onsets 0, 1/2, 1 are all strong beats (downbeat and
    # mid-bar in 4/4). The interior strong vertical (pos 1) is a leap-
    # approached fourth -- provably unprepared (neither suspension nor accented
    # passing) -- and all positions are pinned, so leaving it has no escape.
    _DISS_GRID = [
        (Fraction(0), Fraction(1, 2)),
        (Fraction(1, 2), Fraction(1, 2)),
        (Fraction(1), Fraction(1, 2)),
    ]

    def _diss_voices(self) -> tuple[PairVoiceInput, PairVoiceInput]:
        # Both voices LEAP into the interior fourth (pos 1) and leap away, so
        # it is neither a suspension nor an accented passing tone in either
        # voice -- a provably unprepared strong dissonance.
        leader = PairVoiceInput(
            rhythm_grid=self._DISS_GRID,
            knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                   EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
                   EpisodeKnot(onset=Fraction(1), degree=2, pitch_level=1)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
        )
        follower = PairVoiceInput(
            rhythm_grid=self._DISS_GRID,
            knots=[EpisodeKnot(onset=Fraction(0), degree=3, pitch_level=2),
                   EpisodeKnot(onset=Fraction(1, 2), degree=6, pitch_level=5),
                   EpisodeKnot(onset=Fraction(1), degree=5, pitch_level=4)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
        )
        return leader, follower

    def check_rejects_pinned_unprepared_strong_dissonance(self) -> None:
        """An interior strong-beat fourth, leap-approached (provably
        unprepared) and pinned, cannot be left in the CADENCE ZONE (where R015
        is an error, D012) -> None. FALSIFIES the cadence-scoped R015 veto."""
        leader, follower = self._diss_voices()
        out = solve_episode_pair(
            leader=leader, follower=follower, metre=(4, 4), mode="major",
            phrase_position_start=1.0, phrase_position_end=1.0,
        )
        assert out is None, "pinned unprepared strong dissonance must be infeasible"

    def check_noncadence_strong_dissonance_is_soft_not_hard(self) -> None:
        """D012: outside the cadence zone an unprepared strong dissonance is a
        WARNING, not an error -- the joint solve must NOT hard-veto it. The
        same pinned fourth solves fine at phrase position 0 (priced, not
        forbidden)."""
        leader, follower = self._diss_voices()
        out = solve_episode_pair(
            leader=leader, follower=follower, metre=(4, 4), mode="major",
            phrase_position_start=0.0, phrase_position_end=0.0,
        )
        assert out is not None, "non-cadence strong dissonance must stay soft"

    def check_free_follower_routes_around_parallel(self) -> None:
        """Endpoints pinned to fifths, the middle free: the organum path
        (stepwise parallel fifths) is forbidden, so the free middle position
        must break the parallel. The solve succeeds and is parallel-free."""
        grid = _quarter_grid(3)
        leader = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                   EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
                   EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
        )
        follower = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=4),
                   EpisodeKnot(onset=Fraction(1, 2), degree=7, pitch_level=6)],
            pl_low=0, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
        )
        out = solve_episode_pair(leader=leader, follower=follower,
                                 metre=(4, 4), mode="major")
        assert out is not None, "must be feasible by breaking the parallel"
        lr, fr = out
        bad = _merged_parallels(
            leader=lr, follower=fr, l_grid=grid, f_grid=grid,
            l_od=1, f_od=1,
        )
        assert not bad, f"realised parallel perfect at {bad}"
        assert fr.pitch_levels[1] != 5, fr.pitch_levels

    def check_subgrid_parallel_seen_across_sustain(self) -> None:
        """The #0057 mechanism: the leader runs on quavers (a diminution)
        while the follower sustains across them, then the follower MOVES at
        its next attack. The previous common offset is then a leader sub-grid
        note -- exactly the offset the attack-sampled per-voice solve resampled
        away. On the merged grid that offset is real, so a sub-grid parallel
        is prevented. Leader free interior, follower endpoints organum-fifths:
        the solve stays feasible and parallel-free on the full merged grid
        (sub-grid offsets included)."""
        l_grid = [(Fraction(i, 8), Fraction(1, 8)) for i in range(5)]
        f_grid = [(Fraction(0), Fraction(1, 4)),
                  (Fraction(1, 4), Fraction(1, 4)),
                  (Fraction(1, 2), Fraction(1, 4))]
        leader = PairVoiceInput(
            rhythm_grid=l_grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                   EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
        )
        follower = PairVoiceInput(
            rhythm_grid=f_grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=4),
                   EpisodeKnot(onset=Fraction(1, 2), degree=7, pitch_level=6)],
            pl_low=0, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
        )
        out = solve_episode_pair(leader=leader, follower=follower,
                                 metre=(4, 4), mode="major")
        assert out is not None, "must be feasible with a free leader interior"
        lr, fr = out
        bad = _merged_parallels(
            leader=lr, follower=fr, l_grid=l_grid, f_grid=f_grid,
            l_od=1, f_od=1,
        )
        assert not bad, f"realised sub-grid parallel at {bad}"

    # --- #0059: register costs in the realised (base_pos + pl) frame ---

    def _reg_frame_pair(self, follower_base_pos: int) -> tuple[
        PairVoiceInput, PairVoiceInput
    ]:
        """An all-knot pinned pair (no free positions, so the solve is forced
        to the exact realised surface). At onset 1/4 the leader sounds pl 1
        and the follower pl 2; the follower anchors `follower_base_pos`
        diatonic steps above the leader. Phrase position 0 keeps the strong-
        beat dissonance veto off, so the pair is always feasible and only the
        pairwise spacing/crossing costs depend on the frame."""
        grid = _quarter_grid(2)
        leader = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                   EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
        )
        follower = PairVoiceInput(
            rhythm_grid=grid,
            knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                   EpisodeKnot(onset=Fraction(1, 4), degree=3, pitch_level=2)],
            pl_low=-7, pl_high=7, opening_degree=1, is_above=False,
            base_pos=follower_base_pos,
        )
        return leader, follower

    def check_register_costs_use_realised_frame(self) -> None:
        """The pairwise spacing and crossing costs must be measured at
        `base_pos + pl`, not the raw pl. Two solves of the SAME pinned pls
        differing only in the follower's anchor (`reg_off`) must differ in
        total cost by exactly the realised-frame spacing+crossing delta.
        FALSIFIES the #0059 fix: drop the offset and both solves read the raw
        pl frame, the costs coincide, and this delta collapses to zero.

        The fixture pins the follower ABOVE the leader at the interior position
        (a crossing), so both solves run with `enforce_no_cross=False`: the hard
        temporal veto (L004/#0318) would otherwise make the crossed pair
        infeasible, and `voice_crossing_cost` is exactly the consort-path
        (enforce_no_cross=False) soft term this test measures in the realised
        frame."""
        cfg: SolverConfig = load_solver_config()
        reg_off: int = 5
        out_off = solve_episode_pair(
            *self._reg_frame_pair(follower_base_pos=reg_off),
            metre=(4, 4), mode="major",
            phrase_position_start=0.0, phrase_position_end=0.0,
            enforce_no_cross=False,
        )
        out_zero = solve_episode_pair(
            *self._reg_frame_pair(follower_base_pos=0),
            metre=(4, 4), mode="major",
            phrase_position_start=0.0, phrase_position_end=0.0,
            enforce_no_cross=False,
        )
        assert out_off is not None and out_zero is not None
        lr_off, _fr_off = out_off
        lr_zero, _fr_zero = out_zero
        # Same pinned pls under either anchor (the skeleton is authoritative).
        assert lr_off.pitch_levels == (0, 1)
        assert _fr_off.pitch_levels == (0, 2)
        assert lr_zero.pitch_levels == (0, 1)
        # The only frame-dependent terms are the pairwise spacing + crossing
        # at the single non-seed position (leader pl 1, follower pl 2).
        delta_expected: float = (
            spacing_cost(follower_pl=2 + reg_off, leader_pl=1, config=cfg)
            + voice_crossing_cost(
                follower_pl=2 + reg_off, leader_pl=1, is_above=True, config=cfg,
            )
        ) - (
            spacing_cost(follower_pl=2, leader_pl=1, config=cfg)
            + voice_crossing_cost(
                follower_pl=2, leader_pl=1, is_above=True, config=cfg,
            )
        )
        assert delta_expected != 0.0, "fixture must move the frame-dependent cost"
        assert lr_off.total_cost - lr_zero.total_cost == pytest.approx(
            delta_expected
        ), (lr_off.total_cost, lr_zero.total_cost, delta_expected)

    def check_equal_anchors_are_register_invariant(self) -> None:
        """The same-octave companion: when both voices share an anchor
        (`reg_off = 0`) the realised frame IS the raw-pl frame, so shifting
        both anchors together leaves the solve byte-identical -- only the
        difference between anchors matters."""
        grid = _quarter_grid(3)
        def _solve(base: int):
            leader = PairVoiceInput(
                rhythm_grid=grid,
                knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
                       EpisodeKnot(onset=Fraction(1, 2), degree=3,
                                   pitch_level=2)],
                pl_low=-7, pl_high=7, opening_degree=1, is_above=False,
                base_pos=base,
            )
            follower = PairVoiceInput(
                rhythm_grid=grid,
                knots=[EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=4),
                       EpisodeKnot(onset=Fraction(1, 2), degree=7,
                                   pitch_level=6)],
                pl_low=0, pl_high=7, opening_degree=1, is_above=True,
                base_pos=base,
            )
            return solve_episode_pair(leader=leader, follower=follower,
                                      metre=(4, 4), mode="major")
        out_a = _solve(0)
        out_b = _solve(10)
        assert out_a is not None and out_b is not None
        assert out_a[0].pitch_levels == out_b[0].pitch_levels
        assert out_a[1].pitch_levels == out_b[1].pitch_levels
        assert out_a[0].total_cost == out_b[0].total_cost


# ---------------------------------------------------------------------------
# 9.x Frozen multi-voice context (three_voice_texture.md T1b sub-step 2)
# ---------------------------------------------------------------------------


class CheckFrozenMultiVoiceContext:
    """The middle voice of a three-voice texture is solved against the frozen
    OUTER PAIR, so `_find_path` folds every PITCH-CLASS constraint over an
    ordered tuple of neighbours. The singular-context solver saw ONE
    neighbour, so a clash against the OTHER outer voice was its blind spot;
    the fold must close it. (The REGISTER facts do not fold -- they are
    measured against the adjacent neighbour on each side; every context in
    this class is one neighbour, or one per side, so all of them are adjacent
    and this class is unaffected. See
    `CheckRegisterFactsUseTheAdjacentNeighbourOnly`.)"""

    # A fully-pinned ascending middle line (degrees 1-2-3). Every grid
    # position is a knot, so the path is determined and the solve is purely a
    # feasibility check on the realised verticals.
    _GRID: list[tuple[Fraction, Fraction]] = [
        (Fraction(0), Fraction(1, 4)),
        (Fraction(1, 4), Fraction(1, 4)),
        (Fraction(1, 2), Fraction(1, 4)),
    ]
    _KNOTS: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
        EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
    ]
    # Oblique lower voice (holds degree 1): cannot parallel anything.
    _NB_OBLIQUE: FrozenNeighbour = FrozenNeighbour(
        degrees=(1, 1, 1), pitch_levels=(0, 0, 0),
        opening_degree=1, is_above=False, reg_off=-5,
    )
    # Upper voice a fifth above (degrees 4-5-6), ascending in lock-step with
    # the middle: a parallel fifth at every step. reg_off=0 keeps the realised
    # spacing (3 diatonic steps) well inside the ceiling, so the ONLY hard
    # veto is the parallel — not a spacing breach.
    _NB_PARALLEL: FrozenNeighbour = FrozenNeighbour(
        degrees=(4, 5, 6), pitch_levels=(3, 4, 5),
        opening_degree=1, is_above=True, reg_off=0,
    )

    def _solve(self, neighbours: tuple[FrozenNeighbour, ...]):
        return solve_episode_voice(
            rhythm_grid=self._GRID, knots=self._KNOTS, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major",
            frozen_neighbours=neighbours,
        )

    def check_oblique_neighbour_alone_is_feasible(self) -> None:
        # The middle line is clean against the oblique voice by itself.
        assert self._solve((self._NB_OBLIQUE,)) is not None

    def check_parallel_neighbour_alone_is_rejected(self) -> None:
        # The parallel fifth makes the line infeasible against that voice.
        assert self._solve((self._NB_PARALLEL,)) is None

    def check_fold_rejects_clash_with_the_second_neighbour(self) -> None:
        # THE falsifiable case: the line is fine against the oblique voice but
        # parallels the OTHER outer voice. A solver that consulted only the
        # first neighbour would wrongly accept it; the fold must reject it.
        # (A parallel is a PITCH-CLASS fact, so it folds over both neighbours
        # whether or not the line is adjacent to them.)
        assert self._solve((self._NB_OBLIQUE, self._NB_PARALLEL)) is None
        # Order independence: the clashing voice in either slot is caught.
        assert self._solve((self._NB_PARALLEL, self._NB_OBLIQUE)) is None

    def check_single_neighbour_byte_identical_to_existing_voice(self) -> None:
        # A one-element reg_off==0 context must reproduce the legacy single
        # `existing_voice` solve bit-for-bit (the two-voice invariant), soft
        # costs and all — so an interior-free line that actually optimises.
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
            (Fraction(3, 4), Fraction(1, 4)),
        ]
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=0),
            EpisodeKnot(onset=Fraction(3, 4), degree=1, pitch_level=3),
        ]
        leader = ExistingVoiceGrid(
            degrees=(1, 2, 3, 4), pitch_levels=(0, 1, 2, 3),
            opening_degree=1, is_above=True,
        )
        nb = FrozenNeighbour(
            degrees=(1, 2, 3, 4), pitch_levels=(0, 1, 2, 3),
            opening_degree=1, is_above=True, reg_off=0,
        )
        kwargs = dict(
            rhythm_grid=grid, knots=knots, pl_low=-7, pl_high=7,
            opening_degree=5, metre=(4, 4), mode="major",
        )
        r_legacy = solve_episode_voice(existing_voice=leader, **kwargs)
        r_frozen = solve_episode_voice(
            existing_voice=None, frozen_neighbours=(nb,), **kwargs,
        )
        assert r_legacy is not None and r_frozen is not None
        assert r_frozen.pitch_levels == r_legacy.pitch_levels
        assert r_frozen.degrees == r_legacy.degrees
        assert r_frozen.total_cost == r_legacy.total_cost

    def check_existing_voice_and_frozen_neighbours_are_mutually_exclusive(self) -> None:
        with pytest.raises(AssertionError):
            solve_episode_voice(
                rhythm_grid=self._GRID, knots=self._KNOTS,
                existing_voice=ExistingVoiceGrid(
                    degrees=(1, 1, 1), pitch_levels=(0, 0, 0),
                    opening_degree=1, is_above=False,
                ),
                frozen_neighbours=(self._NB_OBLIQUE,),
                pl_low=-7, pl_high=7, opening_degree=1,
                metre=(4, 4), mode="major",
            )


class CheckOrientedAndSoftLastKnot:
    """Two layering features (three_voice_texture.md T1b sub-step 3):
    oriented interval classes (a parallel with an ABOVE neighbour must read as
    the perfect class it is, not its complement) and a soft last knot (a free
    line's close may deviate within a window to clear a pinned conflict). Both
    are off by default — the two-voice path is byte-identical — so each ships
    with a fixture that FAILS without the flag."""

    _GRID3: list[tuple[Fraction, Fraction]] = [
        (Fraction(0), Fraction(1, 4)),
        (Fraction(1, 4), Fraction(1, 4)),
        (Fraction(1, 2), Fraction(1, 4)),
    ]
    _ASCEND_KNOTS: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
        EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
    ]
    # A neighbour a fifth ABOVE the line, ascending in lock-step: a parallel
    # fifth at every step. Measured (this - neighbour) it reads as class 3 (a
    # fourth) and slips the perfect-class veto; oriented (neighbour - this) it
    # is class 4 and is caught.
    _ABOVE_FIFTH: FrozenNeighbour = FrozenNeighbour(
        degrees=(5, 6, 7), pitch_levels=(0, 1, 2),
        opening_degree=5, is_above=True, reg_off=0,
    )

    def _solve(self, oriented: bool):
        return solve_episode_voice(
            rhythm_grid=self._GRID3, knots=self._ASCEND_KNOTS,
            existing_voice=None, frozen_neighbours=(self._ABOVE_FIFTH,),
            pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major", oriented_intervals=oriented,
        )

    def check_unoriented_misses_parallel_with_above_neighbour(self) -> None:
        # The bug the orientation flag exists to fix: measured the legacy way,
        # the parallel fifth with the upper voice is invisible and accepted.
        assert self._solve(oriented=False) is not None

    def check_oriented_rejects_parallel_with_above_neighbour(self) -> None:
        # Oriented, the same line is a parallel fifth and is rejected.
        assert self._solve(oriented=True) is None

    def check_soft_last_knot_clears_a_pinned_spacing_breach(self) -> None:
        # The final knot is pinned a 25th above the neighbour — beyond the
        # spacing ceiling, so every approach is hard-vetoed and the hard solve
        # is infeasible. A soft window lets the close drop to a reachable
        # level, so the line exists; the pull keeps it as near the anchor as
        # the ceiling permits.
        grid: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
        ]
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 4), degree=5, pitch_level=25),
        ]
        nb = FrozenNeighbour(
            degrees=(1, 1), pitch_levels=(0, 0),
            opening_degree=1, is_above=False, reg_off=0,
        )
        kwargs = dict(
            rhythm_grid=grid, knots=knots, existing_voice=None,
            frozen_neighbours=(nb,), pl_low=-7, pl_high=7, opening_degree=1,
            metre=(4, 4), mode="major",
        )
        assert solve_episode_voice(**kwargs) is None
        soft = solve_episode_voice(
            **kwargs, soft_last_window=10, soft_last_pull=2.0,
        )
        assert soft is not None
        # The close deviated from the pinned anchor to a level inside the
        # spacing ceiling (<= 21 above the neighbour at pl 0).
        assert soft.pitch_levels[-1] != 25
        assert soft.pitch_levels[-1] <= 21


# ---------------------------------------------------------------------------
# 9.x Adjacent-neighbour register facts (canon_breathing_solution.md Stop 3's
#     ruling): spacing, the spacing ceiling and voice crossing are measured
#     against the nearest neighbour on each side, never folded over the lot.
# ---------------------------------------------------------------------------


class CheckAdjacentNeighbourSelection:
    """`adjacent_neighbours` picks, per grid position, the lowest neighbour
    flagged above and the highest flagged below. One neighbour per side is
    trivially adjacent, which is the byte-identity guarantee for the two-voice
    solve and for the three-voice middle voice between its outer pair."""

    def check_single_neighbour_is_adjacent(self) -> None:
        assert adjacent_neighbours([9], [True]) == [True]
        assert adjacent_neighbours([-9], [False]) == [True]

    def check_one_neighbour_each_side_are_both_adjacent(self) -> None:
        # The three-voice middle voice: nothing is skipped, so its path is
        # exactly the path the full fold gave.
        assert adjacent_neighbours([7, -5], [True, False]) == [True, True]

    def check_two_above_keeps_only_the_lower(self) -> None:
        assert adjacent_neighbours([10, 19], [True, True]) == [True, False]
        # Tuple order does not decide it; the realised level does.
        assert adjacent_neighbours([19, 10], [True, True]) == [False, True]

    def check_two_below_keeps_only_the_higher(self) -> None:
        assert adjacent_neighbours([-10, -19], [False, False]) == [True, False]
        assert adjacent_neighbours([-19, -10], [False, False]) == [False, True]

    def check_adjacency_follows_the_realised_levels_where_a_pair_crosses(self) -> None:
        # An inverted canon's voices swap places; the neighbour the solved line
        # is adjacent to swaps with them, position by position.
        before: list[bool] = adjacent_neighbours([8, 15], [True, True])
        after: list[bool] = adjacent_neighbours([15, 8], [True, True])
        assert before == [True, False]
        assert after == [False, True]

    def check_a_tie_takes_the_earlier_tuple_position(self) -> None:
        # Two voices in unison on one side: the choice must be deterministic.
        assert adjacent_neighbours([12, 12], [True, True]) == [True, False]

    def check_sides_are_read_from_the_flag_not_the_sign(self) -> None:
        # `is_above` is the neighbour's declared side; the level only orders
        # the neighbours within a side.
        assert adjacent_neighbours([4, 6], [False, False]) == [False, True]


class CheckRegisterFactsUseTheAdjacentNeighbourOnly:
    """The canon free bass's case: TWO frozen neighbours, both above it, a
    tenth or an octave apart. The register facts must be charged by the lower
    one alone -- the voice the bass actually stands under. Every line here is
    fully pinned (each grid position is a knot), so the path is determined and
    the solve reports only what the costs and the hard vetoes did."""

    _GRID: list[tuple[Fraction, Fraction]] = [
        (Fraction(0), Fraction(1, 4)),
        (Fraction(1, 4), Fraction(1, 4)),
        (Fraction(1, 2), Fraction(1, 4)),
    ]
    _KNOTS: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
        EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
    ]

    @staticmethod
    def _above(reg_off: int) -> FrozenNeighbour:
        """An oblique voice sounding `reg_off` diatonic steps above the solved
        line's anchor. Oblique so it can neither parallel nor direct-perfect:
        the only thing its distance can change is a REGISTER fact."""
        return FrozenNeighbour(
            degrees=(1, 1, 1), pitch_levels=(0, 0, 0),
            opening_degree=1, is_above=True, reg_off=reg_off,
        )

    def _solve(self, neighbours: tuple[FrozenNeighbour, ...]):
        return solve_episode_voice(
            rhythm_grid=self._GRID, knots=self._KNOTS, existing_voice=None,
            pl_low=-7, pl_high=7, opening_degree=1, metre=(4, 4), mode="major",
            frozen_neighbours=neighbours,
        )

    def check_spacing_ignores_the_far_neighbour(self) -> None:
        # Same adjacent voice (a tenth above), the FAR voice moved from 19 to
        # 21 steps up. Its pitch-class contribution is identical either way
        # (same degrees, same motion), so a fold over both would price the two
        # solves differently -- the summed spacing well is 24.0 deeper at 21
        # than at 19. Adjacent-only, they are the same solve.
        near = self._above(10)
        a = self._solve((near, self._above(19)))
        b = self._solve((near, self._above(21)))
        assert a is not None and b is not None
        assert a.pitch_levels == b.pitch_levels
        assert a.total_cost == b.total_cost

    def check_the_far_neighbour_does_not_veto_on_the_spacing_ceiling(self) -> None:
        # THE falsifiable case. The line sits 16-18 steps under the near voice
        # -- inside the ceiling -- and 25-27 under the far one, outside it. A
        # fold applies the ceiling against the far voice and the line does not
        # exist at all; that is the bound that stopped the accompanied canon's
        # bass sinking under its pair.
        near = self._above(18)
        far = self._above(27)
        assert self._solve((near, far)) is not None
        # Order-independent: the far voice is far whichever slot it occupies.
        assert self._solve((far, near)) is not None
        # The control that keeps this honest -- the ceiling itself is intact.
        # With the far voice ALONE it is the adjacent one, and it vetoes.
        assert self._solve((far,)) is None
        assert self._solve((near,)) is not None

    def check_a_neighbour_on_each_side_stays_charged(self) -> None:
        # The guard against over-pruning, and the three-voice invariant read
        # from the other end: with one voice above and one below, BOTH are
        # adjacent, so moving the lower one still moves the cost. A gate that
        # silently dropped it would make these two solves equal.
        above = self._above(10)
        below_near = FrozenNeighbour(
            degrees=(1, 1, 1), pitch_levels=(0, 0, 0),
            opening_degree=1, is_above=False, reg_off=-16,
        )
        below_far = FrozenNeighbour(
            degrees=(1, 1, 1), pitch_levels=(0, 0, 0),
            opening_degree=1, is_above=False, reg_off=-18,
        )
        a = self._solve((above, below_near))
        b = self._solve((above, below_far))
        assert a is not None and b is not None
        assert a.total_cost != b.total_cost
