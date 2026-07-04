"""The per-repetition phase of the episode renderer.

`_render_repetition` realises one episode repetition to a `RepetitionResult`
plus the accumulator updates the caller folds in. It owns the transform
back-off, the pedal/joint-3/pair/organum solve cascade and the seam contracts;
every leaf helper it calls lives in the sibling render_* modules.

FACADE (M008 split): the per-repetition pipeline -- frame / slice / boundary /
transform back-off loop / finalise -- lives in the cohesive sibling modules
`render_repetition_frame` / `_boundary` / `_lines` / `_solve` / `_store`. The
public entry point `_render_repetition` and the module `logger` stay here so
`episode.episode_renderer` (and the white-box test, which reads `rr.logger`)
resolve them from `episode.render_repetition` exactly as before. The pipeline is
a pure move of the original single function's blocks, so the realised music stays
byte-identical.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from episode.render_repetition_boundary import (  # noqa: F401
    _cross_rep_boundary,
)
from episode.render_repetition_frame import (  # noqa: F401
    _build_rep_frame,
    _build_rep_slice,
)
from episode.render_repetition_solve import (  # noqa: F401
    _run_transform_loop,
)
from episode.render_repetition_store import (  # noqa: F401
    _finalise_repetition,
)
from episode.render_types import (
    _EpisodeContext,
    _RepetitionOutput,
)
from tracer import NULL_TRACER, Tracer

logger: logging.Logger = logging.getLogger(__name__)


def _render_repetition(
    ctx: _EpisodeContext,
    r: int,
    cumulative_offset: Fraction,
    figure_history: dict[int, list[str]],
    tracer: Tracer = NULL_TRACER,
) -> _RepetitionOutput:
    """Render one episode repetition to a `RepetitionResult` plus the
    accumulator updates the caller folds in (the pure-core ruling): the
    resolved `leader_voice` and the cumulative-offset `advance`. Reads only
    the frozen `ctx`, the repetition index `r`, the running
    `cumulative_offset`, and the `figure_history` Rule-of-Three accumulator
    (mutated in place via the figure selectors, then carried forward by the
    caller). No episode-loop state is mutated through closure.

    The body is a thin pipeline over the `render_repetition_*` siblings: build
    the rep frame (roles + span + dominant-prep swap), fragment / transpose /
    range the skeleton, compute the cross-rep boundary veto, run the transform
    back-off loop to a resolved `_LoopWin`, then finalise it to the stored result
    and offset advance."""
    frame = _build_rep_frame(ctx=ctx, r=r, cumulative_offset=cumulative_offset)
    sl = _build_rep_slice(ctx=ctx, r=r, frame=frame)
    boundary = _cross_rep_boundary(ctx=ctx, frame=frame, sl=sl)
    win = _run_transform_loop(
        ctx=ctx, r=r, frame=frame, sl=sl, boundary=boundary,
        figure_history=figure_history, tracer=tracer,
    )
    return _finalise_repetition(ctx=ctx, frame=frame, sl=sl, win=win)
