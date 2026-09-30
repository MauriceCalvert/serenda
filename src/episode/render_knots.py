"""Knot building, register-shifting, contour-lock decoupling and the per-grid
harmonic context for the episode renderer.

These helpers turn a sliced/transposed skeleton into solver knots, keep the
follower from photocopying the leader's contour (#0017), uncross the rep seed
vertical (#0060), and read the chord-tone / leading-tone / figure-target
context each grid position sounds against.

FACADE (M008): the implementations live in cohesive sibling modules of this
package -- `render_knots_build` (knot construction and register placement),
`render_knots_context` (per-grid harmonic context, figure targets, slot
root/third), and `render_knots_decouple` (+ `render_knots_decouple_rules`) for
the #0017 re-derivation. Every public name is re-imported here so external
callers of `episode.render_knots.<name>` resolve unchanged.
"""
from __future__ import annotations

from episode.render_knots_build import (  # noqa: F401
    PlannedSeed,
    _build_knots,
    _octave_shift_if_needed,
    _uncrossed_span_knots,
)
from episode.render_knots_context import (  # noqa: F401
    _figure_targets,
    _grid_chord_context,
    _grid_leading_tone_context,
    _slot_root_third_degrees,
    chord_resolving_tail,
)
from episode.render_knots_decouple import (  # noqa: F401
    _decouple_locked_knots,
)
