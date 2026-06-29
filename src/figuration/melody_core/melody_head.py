"""Head-gesture choice for the melody core (stage 1).

``choose_head`` draws the phrase's opening motif from the curated Bach
head-gesture vocabulary, filtered to the brief's metre (the 3/4 pool for a
minuet) by reusing ``gesture_seeds`` (A007). It is called in the PLANNER
(``PeriodicModel.build_sections``), where the seeded ``content_rng`` lives, so
the executor stays RNG-free (A005); the chosen head is carried to the renderer
on the ``GaitVariant``.

The empty pool throws at source (L021: a degrading fallback is a sin) -- it never
falls through to enumeration. The non-empty assert is the only safety net.
"""

import random
from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.gestures import GestureSeed, gesture_seeds


def choose_head(
    *,
    brief: ResolvedBrief,
    span_bars: int,
    bl: Fraction,
    rng: random.Random,
) -> GestureSeed:
    """One curated head gesture compatible with the brief's metre. The budget
    horizon is the whole phrase span, so the longer curated 3/4 heads survive
    ``gesture_seeds``' note-count/duration filters. ``gesture_seeds`` draws each
    direction-free gesture's direction off ``rng`` (a planner draw); the
    selection index is one more planner draw, so the head is deterministic per
    seed and varies across seeds (A005)."""
    total_dur: Fraction = span_bars * bl
    seeds: list[GestureSeed] = gesture_seeds(
        brief=brief, total_dur=total_dur, length_bars=span_bars, bl=bl, rng=rng,
    )
    assert seeds, (
        f"curated {brief.metre[0]}/{brief.metre[1]} head pool exhausted for "
        f"affect {brief.affect!r} -- a brief bug, not a fallback (L021); mine "
        f"more metre-compatible heads or widen the gesture budget, never fall "
        f"through to enumeration"
    )
    # Pick a GESTURE uniformly, then one of its instantiations -- so the opening
    # head varies by seed across the curated vocabulary rather than collapsing
    # onto whichever gesture happens to instantiate the most ways (a leap gesture
    # fans out into many interval combos; a scalar gesture into one).
    names: list[str] = sorted({s.name for s in seeds})
    chosen: str = names[rng.randrange(len(names))]
    instantiations: list[GestureSeed] = [s for s in seeds if s.name == chosen]
    return instantiations[rng.randrange(len(instantiations))]
