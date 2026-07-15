"""Diatonic scale + triad math for the Fortspinnung engines.

RE-HOMED to theory (finding 0162 / fortspinnung_circle_of_fifths.md step 1): the
definitions now live in ``theory.harmony_scale`` (pure, shared with the new
``spun_thread`` renderer) so no live code imports this doomed tower package. This
module re-exports them unchanged for the tower's own callers until the tower is
deleted (design section 8).
"""

from theory.harmony_scale import (  # noqa: F401
    chord_pcs,
    degree_pc,
    scale_pcs,
    step_below,
    triad,
)
