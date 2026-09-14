"""The planned harmonic journey -- the prelude's organizing spine.

Design: docs/Tier3_Design/harmonic_journey_spine.md. A `HarmonicJourney` is an ordered
list of `Phase`s; each phase dwells on / travels to one `HarmonicGoal` for a contiguous
bar span, and the phases tile the journey from bar 1 with no gap, so sum phase bars ==
`total_bars`. That total is the journey's OWN budget, NOT the piece length: the design's
"the journey sets the length" (harmonic_journey_spine.md S4 wiring item 3) is UNBUILT, and
the live consumer `device_schedule_spine.spine_phase_keys` rescales these boundaries onto a
piece length `piece_total_bars` decides independently from the body and the appended close.

This module is pure data + structural validation. The itinerary/bar-budget PLANNERS that
COMPOSE a journey from the mined vocabulary are separate and BUILT: `journey_planner.py`
over the mined alphabet in `journey_vocabulary.py`. Here we fix only the shape the planner
must produce and the invariants the rest of the engine may rely on.
"""
from __future__ import annotations

from dataclasses import dataclass

# The home key opens and closes the journey (a prelude begins and ends in its tonic).
_TONIC_DEGREE: int = 1


@dataclass(frozen=True)
class HarmonicGoal:
    """A harmonic destination the music travels to and articulates.

    `degree` is the scale-degree station (1..7) the goal targets. `key` is the local
    key it lives in -- the home key for a functional station, or a tonicised area's own
    key. `tonicises` distinguishes the two: True means a real key AREA is entered (its
    onset is where the elided pivot fires, harmonic_journey_spine.md S1.3); False means a
    functional station within the current key (a dwelt-on V, a pre-dominant ii)."""
    degree: int
    key: str
    tonicises: bool

    def __post_init__(self) -> None:
        assert 1 <= self.degree <= 7, (
            f"harmonic goal degree must be a diatonic station 1..7; got {self.degree}"
        )
        assert self.key, "harmonic goal must name its local key"


@dataclass(frozen=True)
class Phase:
    """One goal's contiguous bar span. `start_bar` is 1-based inclusive; `bars` > 0."""
    goal: HarmonicGoal
    start_bar: int
    bars: int

    def __post_init__(self) -> None:
        assert self.start_bar >= 1, f"phase start_bar is 1-based; got {self.start_bar}"
        assert self.bars >= 1, (
            f"phase at bar {self.start_bar} must span >= 1 bar; got {self.bars}"
        )

    @property
    def end_bar(self) -> int:
        """The last bar of the phase, inclusive."""
        return self.start_bar + self.bars - 1


@dataclass(frozen=True)
class HarmonicJourney:
    """The whole piece's spine: an ordered, gap-free tiling of phases in one home key."""
    home_key: str
    phases: tuple[Phase, ...]

    @property
    def total_bars(self) -> int:
        return sum(p.bars for p in self.phases)


def validate_journey(journey: HarmonicJourney) -> None:
    """Assert the structural invariants every planned journey must hold. Falsifiable;
    the itinerary/bar-budget planners are checked against it.

    - non-empty;
    - the phases tile the piece contiguously from bar 1 (no gap, no overlap);
    - the journey opens and closes on the home tonic (a prelude begins and ends home).

    It does NOT judge the itinerary's musicality -- that is the mined vocabulary's job
    and the operator's ear; this only guarantees the tiling and the endpoints."""
    assert journey.phases, "a journey must have at least one phase"
    assert journey.home_key, "a journey must name its home key"

    assert journey.phases[0].start_bar == 1, (
        f"the journey must open at bar 1; first phase starts at "
        f"{journey.phases[0].start_bar}"
    )
    for prev, nxt in zip(journey.phases, journey.phases[1:]):
        assert nxt.start_bar == prev.end_bar + 1, (
            f"phases must tile contiguously: phase ending at bar {prev.end_bar} is "
            f"followed by one starting at {nxt.start_bar} (gap or overlap)"
        )

    opening: HarmonicGoal = journey.phases[0].goal
    closing: HarmonicGoal = journey.phases[-1].goal
    assert opening.degree == _TONIC_DEGREE and opening.key == journey.home_key, (
        f"the journey must open on the home tonic ({journey.home_key} I); opens on "
        f"{opening.key} degree {opening.degree}"
    )
    assert closing.degree == _TONIC_DEGREE and closing.key == journey.home_key, (
        f"the journey must close on the home tonic ({journey.home_key} I); closes on "
        f"{closing.key} degree {closing.degree}"
    )


def as_key_journey(journey: HarmonicJourney) -> list[tuple[int, str]]:
    """The journey as the pipeline's KEY JOURNEY: `(bar, local_key)` at each key ARRIVAL,
    starting at bar 1. Consecutive phases in the same key coalesce -- the existing
    `plan_cadences` / `plan_harmonic_grid` expect one entry per key change, not per phase
    (a functional station in the home key is not a new key arrival). This is the bridge from
    the spine to the current harmonic pipeline (device-schedule subordination, S4); it changes
    nothing until a caller adopts it."""
    arrivals: list[tuple[int, str]] = []
    for phase in journey.phases:
        key: str = phase.goal.key
        if not arrivals or arrivals[-1][1] != key:
            arrivals.append((phase.start_bar, key))
    return arrivals
