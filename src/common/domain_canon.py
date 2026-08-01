# Degree convention: 1-based. Duration convention: whole-note units.

"""The canon LOCK -- the dux/comes derivation a strict canon is (see common.domain facade).

A canon is not a treatment the composer chooses bar by bar; it is a standing
equation over the whole piece: comes(t) == dux(t - distance) + interval. Those two
numbers are the genre's DATA (A003, the `canon:` block of a genre YAML), so the
declaration lives in the DOMAIN and rides the brief -- exactly as `SurfaceRecipe`
does -- while its validation and its feasibility gate live in `canon.canon_lock`
(a domain type may not depend on the machinery that reads it, A009).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CanonLock:
    """The dux/comes lock: comes(t) == dux(t - distance_bars) + interval_semitones,
    EVERYWHERE. Frozen (hashable) so it rides the frozen ResolvedBrief."""

    distance_bars: int
    interval_semitones: int
