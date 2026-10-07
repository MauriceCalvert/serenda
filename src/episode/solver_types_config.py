"""The solver's tuneable-parameter dataclass and its YAML loader.

Split out of `episode.solver_types` for M008; that module re-exports
`SolverConfig` and `load_solver_config`, so external importers of
`episode.solver_types.<name>` resolve unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class SolverConfig:
    """All tuneable parameters for the solver. Loaded from YAML (A003)."""
    step_costs: tuple[float, ...]
    step_beyond_octave_base: float
    step_beyond_octave_per: float

    contrary_bonus: float
    oblique_bonus: float
    similar_penalty: float
    direct_perfect_cost: float

    leap_no_recovery: float
    zigzag_cost: float
    pitch_return_cost: float
    run_penalty_per_step: float
    run_penalty_threshold: int

    passing_tone_cost: float
    half_resolved_cost: float
    unresolved_dissonance_cost: float
    suspension_reward: float
    suspension_zone_onset: float
    suspension_chain_reward: float
    accented_passing_cost: float
    unprepared_strong_dissonance: float
    moderate_beat_multiplier: float
    tritone_surcharge: float
    melodic_tritone_penalty: float

    spacing_critical: int
    spacing_tight: int
    ideal_spacing_low: int
    ideal_spacing_high: int
    spacing_wide: int
    cost_spacing_critical: float
    cost_spacing_tight: float
    cost_spacing_wide: float
    cost_spacing_extreme: float

    perfect_on_strong_cost: float
    beat_octave_cost: float
    non_chord_tone_cost: float
    leading_tone_bonus: float

    voice_crossing_base: float
    voice_crossing_per_step: float
    shared_crossing_cost: float
    part_collision_cost: float
    forbidden_degree_cost: float

    cadence_bonus: float
    cadence_onset: float

    contour_cost_per_step: float
    figure_target_cost: float
    anti_planing_pull: float

    beam_width: int
    max_run: int
    max_stasis: int
    max_spacing: int


_DEFAULT_CONFIG_PATH: Path = (
    Path(__file__).resolve().parent.parent.parent / "data" / "episode" / "solver_config.yaml"
)


def load_solver_config(path: Path | None = None) -> SolverConfig:
    """Load solver config from YAML. Default: data/episode/solver_config.yaml."""
    p: Path = path if path is not None else _DEFAULT_CONFIG_PATH
    assert p.exists(), f"Solver config not found: {p}"
    with open(p, encoding="utf-8") as f:
        raw: dict = yaml.safe_load(f)
    return SolverConfig(
        step_costs=tuple(float(x) for x in raw["step_costs"]),
        step_beyond_octave_base=float(raw["step_beyond_octave_base"]),
        step_beyond_octave_per=float(raw["step_beyond_octave_per"]),
        contrary_bonus=float(raw["contrary_bonus"]),
        oblique_bonus=float(raw["oblique_bonus"]),
        similar_penalty=float(raw["similar_penalty"]),
        direct_perfect_cost=float(raw["direct_perfect_cost"]),
        leap_no_recovery=float(raw["leap_no_recovery"]),
        zigzag_cost=float(raw["zigzag_cost"]),
        pitch_return_cost=float(raw["pitch_return_cost"]),
        run_penalty_per_step=float(raw["run_penalty_per_step"]),
        run_penalty_threshold=int(raw["run_penalty_threshold"]),
        passing_tone_cost=float(raw["passing_tone_cost"]),
        half_resolved_cost=float(raw["half_resolved_cost"]),
        unresolved_dissonance_cost=float(raw["unresolved_dissonance_cost"]),
        suspension_reward=float(raw["suspension_reward"]),
        suspension_zone_onset=float(raw["suspension_zone_onset"]),
        suspension_chain_reward=float(raw["suspension_chain_reward"]),
        accented_passing_cost=float(raw["accented_passing_cost"]),
        unprepared_strong_dissonance=float(raw["unprepared_strong_dissonance"]),
        moderate_beat_multiplier=float(raw["moderate_beat_multiplier"]),
        tritone_surcharge=float(raw["tritone_surcharge"]),
        melodic_tritone_penalty=float(raw["melodic_tritone_penalty"]),
        spacing_critical=int(raw["spacing_critical"]),
        spacing_tight=int(raw["spacing_tight"]),
        ideal_spacing_low=int(raw["ideal_spacing_low"]),
        ideal_spacing_high=int(raw["ideal_spacing_high"]),
        spacing_wide=int(raw["spacing_wide"]),
        cost_spacing_critical=float(raw["cost_spacing_critical"]),
        cost_spacing_tight=float(raw["cost_spacing_tight"]),
        cost_spacing_wide=float(raw["cost_spacing_wide"]),
        cost_spacing_extreme=float(raw["cost_spacing_extreme"]),
        perfect_on_strong_cost=float(raw["perfect_on_strong_cost"]),
        beat_octave_cost=float(raw["beat_octave_cost"]),
        non_chord_tone_cost=float(raw["non_chord_tone_cost"]),
        leading_tone_bonus=float(raw["leading_tone_bonus"]),
        voice_crossing_base=float(raw["voice_crossing_base"]),
        voice_crossing_per_step=float(raw["voice_crossing_per_step"]),
        shared_crossing_cost=float(raw["shared_crossing_cost"]),
        part_collision_cost=float(raw["part_collision_cost"]),
        forbidden_degree_cost=float(raw["forbidden_degree_cost"]),
        cadence_bonus=float(raw["cadence_bonus"]),
        cadence_onset=float(raw["cadence_onset"]),
        contour_cost_per_step=float(raw["contour_cost_per_step"]),
        figure_target_cost=float(raw["figure_target_cost"]),
        anti_planing_pull=float(raw["anti_planing_pull"]),
        beam_width=int(raw["beam_width"]),
        max_run=int(raw["max_run"]),
        max_stasis=int(raw["max_stasis"]),
        max_spacing=int(raw["max_spacing"]),
    )
