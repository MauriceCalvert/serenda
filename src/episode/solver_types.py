"""Shared foundation for the episode solver: domain constants, the solver
data types, the YAML config loader, and the grid/degree helpers every solver
path builds on.

This module holds no mutable module-level state. It is imported by every other
`solver_*` module and by the `episode_solver` facade, which re-exports the
public names so external importers resolve unchanged.

For M008 the data types, config loader and grid/degree helpers now live in the
cohesive sibling modules `solver_types_data`, `solver_types_config` and
`solver_types_grid`; this module re-imports every public name so external
importers of `episode.solver_types.<name>` resolve exactly as before.
"""
from __future__ import annotations

# The tritone pair sets are owned by the leaf `voice_leading` module (their
# canonical low-level home, #0090). They are re-exported here -- and onward by
# the `episode_solver` facade -- so every importer of
# `episode.solver_types.TRITONE_PAIRS_*` (and `episode.episode_solver`) resolves
# unchanged.
from episode.voice_leading import (
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
)

# Data types (section 2) and the config loader (section 6.2) and the
# grid/degree helpers (spans 1, 4.3, 7) live in cohesive siblings; re-import
# them so `episode.solver_types.<name>` stays the public path.
from episode.solver_types_data import (
    EpisodeKnot,
    ExistingVoiceGrid,
    FrozenNeighbour,
    GridPosition,
    SolverResult,
    _neighbour_from_existing,
)
from episode.solver_types_config import (
    SolverConfig,
    load_solver_config,
)
from episode.solver_types_grid import (
    _build_grid,
    _compute_contour_targets,
    _pl_to_degree,
    cap_filter_pls,
    classify_beat,
)

# ---------------------------------------------------------------------------
# Domain constants (section 1.4, 1.5)
# ---------------------------------------------------------------------------

PERFECT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 4})

INF: float = float("inf")


# State: (prev_pl, curr_pl)
# Run tracking is approximated from trajectory during the forward pass
# to keep state count manageable for beam search performance.
State = tuple[int, int]

# Joint state of the pair solve: (leader_pp, leader_pv, follower_pp, follower_pv) -- each
# voice's two most recent ATTACK pitch levels (pv = currently sounding). It lives here, beside
# `State`, rather than in `solver_pair`, so a cost term that reads the pair DP's states
# (`solver_costs_beat`) imports it without a solver_pair <-> solver_costs cycle.
PairState = tuple[int, int, int, int]
