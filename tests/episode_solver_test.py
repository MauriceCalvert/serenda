"""Tests for episode_solver.py (section 9 of the spec)."""
from __future__ import annotations

import time
from dataclasses import replace
from fractions import Fraction

import pytest

from episode.episode_solver import (
    PERFECT_INTERVAL_CLASSES,
    EpisodeKnot,
    ExistingVoiceGrid,
    SolverConfig,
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
