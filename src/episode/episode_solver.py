"""Diatonic second-order pathfinder for episode voice generation — FACADE.

Given a rhythm grid, structural knots (pinned degrees), an existing voice,
and a cost function encoding baroque voice-leading preferences, find the
optimal pitch at every grid position.

This module is the **preserved public import surface** for the episode solver.
The implementation is split across cohesive submodules; this facade re-exports
every name external code (the renderer, figure_select, joint_tractability, the
spike tools, and the tests) imports, so importers resolve unchanged:

* `solver_types`       — domain constants, the dataclasses (`EpisodeKnot`,
                         `ExistingVoiceGrid`, `FrozenNeighbour`, `GridPosition`,
                         `SolverResult`, `SolverConfig`), the YAML config
                         loader, and the grid / degree / beat helpers.
* `solver_costs`       — the named pure soft-cost term functions (the single
                         source of truth for the melodic and pairwise terms).
* `solver_constraints` — `hard_constraint_cost`, the tested composite
                         `transition_cost`, and the oriented dissonance helpers.
* `solver_path`        — `_find_path` + `solve_episode_voice` (single voice).
* `solver_pair`        — the joint pair / N-voice solves, `PairVoiceInput`,
                         `PairBoundary`, `_voice_melodic_cost`, and the
                         tractability-spike sink.

`PAIR_SPIKE_SINK` is runtime-mutable: the spike tools arm it as
`episode_solver.PAIR_SPIKE_SINK = sink`. The real binding lives in
`solver_pair` (where the pair solve reads it); this facade forwards both reads
(PEP 562 `__getattr__`) and writes (a `__setattr__`-forwarding module class) of
that one name to `solver_pair`, so arming through the facade reaches the solve.
"""
from __future__ import annotations

import sys
from types import ModuleType

from episode import solver_pair as _solver_pair
from episode.solver_constraints import (
    _dissonance_treated,
    _pair_dissonance_cost,
    _vertical_dissonant,
    hard_constraint_cost,
    transition_cost,
)
from episode.solver_costs import (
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
    JointState,
    PairBoundary,
    PairState,
    PairVoiceInput,
    _dbg,
    _joint_legal_anchor,
    _voice_melodic_cost,
    solve_episode_joint,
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

# `PAIR_SPIKE_SINK` is not bound on this module directly: the forwarding
# `__getattr__` / `__setattr__` below route it to `solver_pair`, so the live
# value is always the one the pair solve reads.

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
    "chord_tone_cost",
    "voice_crossing_cost",
    "phrase_position_cost",
    "contour_cost",
    "transition_cost",
    "hard_constraint_cost",
    # Solvers
    "solve_episode_voice",
    "solve_episode_pair",
    "solve_episode_joint",
    # Runtime-mutable spike sink (forwarded to solver_pair)
    "PAIR_SPIKE_SINK",
]


def __getattr__(name: str) -> object:
    """PEP 562 module getattr. `PAIR_SPIKE_SINK` is runtime-mutable state owned
    by `solver_pair`; reading it through the facade returns the live value the
    pair solve sees. Any other unknown name is a genuine AttributeError."""
    if name == "PAIR_SPIKE_SINK":
        return _solver_pair.PAIR_SPIKE_SINK
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


class _FacadeModule(ModuleType):
    """Module class that forwards writes to `PAIR_SPIKE_SINK` through to
    `solver_pair`, so `episode_solver.PAIR_SPIKE_SINK = sink` arms the sink the
    pair solve actually reads. All other attributes bind on the facade as
    usual."""

    def __setattr__(self, name: str, value: object) -> None:
        if name == "PAIR_SPIKE_SINK":
            _solver_pair.PAIR_SPIKE_SINK = value  # type: ignore[assignment]
            return
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = _FacadeModule
