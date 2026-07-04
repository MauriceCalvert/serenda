"""Grid construction / resampling and pitch-level utilities for the episode
renderer.

Leaf helpers with no dependency on the seam, knot, middle-voice or phase
modules: rhythm-grid extension/tiling/truncation, leader->follower resampling,
transform lookup, pitch-level <-> MIDI conversion, the per-voice pitch-level
range, and the degree-snap primitives.

FACADE (M008 split): the helpers now live in cohesive sibling modules
(render_grids_extend / render_grids_tile / render_grids_resample /
render_grids_pitch / render_grids_register). They are re-imported here so every
external caller and white-box test resolves them from episode.render_grids
exactly as before.
"""
from __future__ import annotations

from episode.render_grids_extend import (  # noqa: F401
    _extend_grid,
    _follower_rep_grid,
    _snap_last_to_next_beat,
    _truncate_grid,
)
from episode.render_grids_pitch import (  # noqa: F401
    _nearest_pl_for_degrees,
    _pl_to_midi,
    _snap_pl_to_degree,
    _transpose_voice,
)
from episode.render_grids_register import (  # noqa: F401
    _compute_pl_range,
    _pl_range_and_octave,
    best_octave_shift_into_compass,
    capability_pl_bounds,
    seat_voice,
)
from episode.render_grids_resample import (  # noqa: F401
    _resample_pre_attack_pls,
    _resample_to_grid,
)
from episode.render_grids_tile import (  # noqa: F401
    _get_transform,
    _slice_lower_to_span,
    _tiled_tail_grid,
)
