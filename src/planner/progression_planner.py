"""Progression planner — composed functional progressions for the
non-imitative models (the through-composed harmonic engine).

A composition_model supplies the *shape* of a span's harmony; this module
is the shared shape library that turns a span length into a real,
goal-directed progression of root degrees. It is the engine the prelude,
the minuet and (later) the ground bass all draw on — the lift out of the
old four-chord bar-loop the operator's ear read as "a series of arpeggios,
not a prelude" (2026-06-22): a loop is not a progression.

The figuration (prelude) shape is the DESCENDING CIRCLE OF FIFTHS — the
canonical prelude backbone — anchored on the tonic at both ends so the
sequence resolves home before the cadence stamp takes over (no V -> IV
retrogression into a self-prepared cadence's pre-dominant, #0053).

Determinism (A005): a progression is a pure function of the span length —
no RNG, no piece state. The returned degrees are diatonic scale degrees in
the span's local key; chord quality per mode (and the leading tone where a
V resolves down a fifth into a tonic) is assigned downstream by
harmonic_planner._resolve, so the shape is mode-agnostic here.
"""

from common.constants import DESCENDING_FIFTHS_DEGREE_CYCLE


def plan_figuration_progression(
    span_bars: int,
    cycle: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE,
) -> tuple[int, ...]:
    """The root-degree progression for one figuration span: walk the given
    *cycle* of diatonic degrees (default a descending circle of fifths,
    I IV vii iii vi ii V), tonic-anchored at both ends.

    The cycle selects the harmonic flavour (the minuet draws one per piece from
    GAIT_PROGRESSION_CYCLES for harmonic variety; the prelude keeps the default).
    Whatever the cycle, the tail is resolved home so the sequence hands cleanly
    to the cadence — the variety lives in the phrase interior.

    One degree per bar. The walk opens on the tonic (cycle[0] == 1) and is
    resolved home at the close so the harmony hands cleanly to the cadence:

    - span_bars >= 2: the final bar is the tonic (T -> the cadence's own
      pre-dominant; never a span-ending V that would retrogress into it).
    - span_bars >= 3: the penultimate bar is the dominant, so the sequence
      closes with a real V -> I rather than an arbitrary mid-cycle chord.

    Interior V -> I arrivals fall out of the cycle for free (… ii V | I …),
    giving the leading tones a circle-of-fifths prelude colours through
    _resolve's dominant upgrade. Examples (degrees):

        span_bars=1  -> (1,)
        span_bars=2  -> (1, 1)
        span_bars=3  -> (1, 5, 1)
        span_bars=11 -> (1, 4, 7, 3, 6, 2, 5, 1, 4, 5, 1)
    """
    assert span_bars >= 1, (
        f"a figuration span must have >= 1 bar, got {span_bars}"
    )
    assert cycle and cycle[0] == 1, (
        f"a progression cycle must open on the tonic (degree 1), got {cycle}"
    )
    degrees: list[int] = [cycle[i % len(cycle)] for i in range(span_bars)]
    if span_bars >= 2:
        degrees[-1] = 1   # resolve the sequence home (T -> cadence PD)
    if span_bars >= 3:
        degrees[-2] = 5   # ... approached by its dominant (a real V -> I)
    return tuple(degrees)
