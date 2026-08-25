"""``GestureSeed`` -- one concrete head gesture: a signed interval tuple + coupled rhythm.

The head-gesture VOCABULARY instantiation (``gesture_seeds``, which turned the curated
``head_gestures.yaml`` into kopfmotiv seeds) was retired with the kopfmotiv engine
(retirement Phase 4). ``GestureSeed`` itself STAYS -- the live surface engine
(``surface.arioso_fill`` / ``melody_fill`` / ``surface_deploy`` / ``surface_render``,
``analysis.proof.opening_cell_pin``) uses it as its contour+rhythm carrier. Re-exported through
the ``theory.gestures`` facade so those callers are unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class GestureSeed:
    """One concrete instantiation of a head gesture: a signed interval
    tuple plus its coupled rhythm, ready for the kopfmotiv gates."""
    name:           str
    intervals:      tuple[int, ...]
    durations:      tuple[Fraction, ...]
    #: Mode preference mined from the gesture's habitat (0 = always major,
    #: 1 = always minor); ``None`` when the source carries no habitat. Used by
    #: the melody-core head selector to bias seed choice toward the target mode.
    minor_affinity: float | None = None
