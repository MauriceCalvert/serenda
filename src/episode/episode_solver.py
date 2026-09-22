"""Diatonic second-order pathfinder for episode voice generation -- FACADE.

Given a rhythm grid, structural knots (pinned degrees), an existing voice,
and a cost function encoding baroque voice-leading preferences, find the
optimal pitch at every grid position.

This module is the **preserved public import surface** for the episode solver.
The implementation is split across cohesive submodules; this facade re-exports
every name external code (the renderer, figure_select, and the tests) imports,
so importers resolve unchanged:

* `solver_types`       -- domain constants, the dataclasses (`EpisodeKnot`,
                         `ExistingVoiceGrid`, `FrozenNeighbour`, `GridPosition`,
                         `SolverResult`, `SolverConfig`), the YAML config
                         loader, and the grid / degree / beat helpers.
* `solver_costs`       -- the named pure soft-cost term functions (the single
                         source of truth for the melodic and pairwise terms,
                         and the pair solve's `beat_octave_term`, W4).
* `solver_constraints` -- `hard_constraint_cost`, the tested composite
                         `transition_cost`, and the oriented dissonance helpers.
* `solver_path`        -- `_find_path` + `solve_episode_voice` (single voice).
* `solver_pair`        -- the joint pair / N-voice solves, `PairVoiceInput`,
                         `PairBoundary`, and `_voice_melodic_cost`.
"""
from __future__ import annotations

from episode.solver_constraints import (
    _dissonance_treated,
    _pair_dissonance_cost,
    _vertical_dissonant,
    hard_constraint_cost,
    transition_cost,
)
from episode.solver_costs import (
    beat_octave_term,
    chord_tone_cost,
    contour_cost,
    direct_perfect_cost,
    dissonance_at_departure,
    interval_quality_cost,
    leap_recovery_cost,
    melodic_tritone_penalty,
    motion_cost,
    phrase_position_cost,
    pitch_return_cost,
    run_penalty,
    spacing_cost,
    step_cost,
    voice_crossing_cost,
    zigzag_cost,
)
from episode.solver_pair import (
    PairBoundary,
    PairVoiceInput,
    _voice_melodic_cost,
    solve_episode_pair,
)
from episode.solver_path import _find_path, solve_episode_voice
from episode.solver_types import (
    INF,
    PERFECT_INTERVAL_CLASSES,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    EpisodeKnot,
    ExistingVoiceGrid,
    FrozenNeighbour,
    GridPosition,
    PairState,
    SolverConfig,
    SolverResult,
    State,
    _build_grid,
    _compute_contour_targets,
    _neighbour_from_existing,
    _pl_to_degree,
    classify_beat,
    load_solver_config,
)

__all__ = [
    # Domain constants
    "PERFECT_INTERVAL_CLASSES",
    "TRITONE_PAIRS_MAJOR",
    "TRITONE_PAIRS_MINOR",
    # Data types
    "EpisodeKnot",
    "ExistingVoiceGrid",
    "FrozenNeighbour",
    "GridPosition",
    "SolverResult",
    "SolverConfig",
    "PairVoiceInput",
    "PairBoundary",
    # Config / helpers
    "load_solver_config",
    "classify_beat",
    # Cost terms (single-voice reference surface)
    "step_cost",
    "motion_cost",
    "direct_perfect_cost",
    "leap_recovery_cost",
    "zigzag_cost",
    "melodic_tritone_penalty",
    "pitch_return_cost",
    "run_penalty",
    "dissonance_at_departure",
    "spacing_cost",
    "interval_quality_cost",
    "beat_octave_term",
    "chord_tone_cost",
    "voice_crossing_cost",
    "phrase_position_cost",
    "contour_cost",
    "transition_cost",
    "hard_constraint_cost",
    # Solvers
    "solve_episode_voice",
    "solve_episode_pair",
]
