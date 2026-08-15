"""Fill a planned journey's phases with a per-bar root-degree progression -- the spine's
harmonic content (S4 wiring item 4). Bridge to `plan_harmonic_grid`, which consumes the
body's per-bar root degrees.

**v1 FILL POLICY (provisional -- the taste piece the operator shapes, S1.3).** Each phase is
walked in its OWN local key by the existing, tested `plan_grammar_progression`, opening on the
local tonic and resolving `(5, 1)`. So a tonicising phase establishes its key area and a
functional home phase walks in home. This reuses existing machinery (A007, no new note-maker)
and gives real intra-phase harmonic motion; the corpus-grounded quality-to-goal shaping
(applied dominants concentrated on IV, oblique tonicisation -- S1.3) replaces it once auditioned.
Nothing calls this yet (S4 wiring item 4 is unbuilt), so it changes no output; the spine plans
only the KEY journey today, and this per-bar progression fill is adopted separately.
"""
from __future__ import annotations

from planner.harmonic_grammar import plan_grammar_progression
from planner.journey_plan import HarmonicJourney
from rng import RngSource


def journey_to_progression(*, journey: HarmonicJourney, rng: RngSource) -> tuple[int, ...]:
    """Per-bar root degrees for the whole journey (one degree per bar, each phase walked in its
    own local key). `len(...) == journey.total_bars` -- the grid re-keys each phase to its goal
    key, so the degrees are read against the phase's local key, not the home key."""
    roots: list[int] = []
    for phase in journey.phases:
        span: tuple[int, ...] = plan_grammar_progression(
            bars=phase.bars, key=phase.goal.key, rng=rng,
        )
        assert len(span) == phase.bars, (
            f"grammar walk returned {len(span)} degrees for a {phase.bars}-bar phase at "
            f"bar {phase.start_bar} -- the per-phase fill must be exactly one degree per bar"
        )
        roots.extend(span)
    assert len(roots) == journey.total_bars, (
        f"progression length {len(roots)} != journey bars {journey.total_bars}"
    )
    return tuple(roots)
