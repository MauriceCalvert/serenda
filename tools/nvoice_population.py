"""What a pinned N-voice population IS: the frozen types `data/selection/populations.yaml`
hydrates into.

Held apart from the loader (`nvoice_population_load`) the way `common.domain_register` is held
apart from `planner.register_frame_load`: one module says what the thing is, the other says how
a file becomes one, and neither grows past M008's cap by holding both.

A population carries its own `voices`. The FAMILY is how it is judged, not how many voices it
has -- which is what lets the same `lines` census read three, four or five lines without a code
edit, where the old `LINES4_VOICES = 4` silently ignored the count it was handed.

`voices` is ONE count for a `streams` or `lines` population (each reads a movement AT one count) and
may be a LIST for an `actuators` population (figure memory M1.0: m1_pilot and m1_carry mix 2-, 3- and
4-actuator movements, and narrowing either set would break its definition). The counts are held as
`voice_counts`; `voices` is the one count, and reading it on a multi-count population throws, so a
single-count reader can never silently take the first of several.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from nvoice_movement_key import MovementKey
from nvoice_selection_sets import Base, DuplicateSource, MovementSet, NumberSet

BAR_MEASURE_MOVEMENT = "movement_bars"          # floor(last onset / bar) + 1, per movement
BAR_MEASURE_CENSUS_FULL = "census_full_bars"    # bars in which every census line sounds
BAR_MEASURES = (BAR_MEASURE_MOVEMENT, BAR_MEASURE_CENSUS_FULL)
FROM_MEMBERS = "members"                        # judge the pinned members themselves, with no base


@dataclass(frozen=True)
class Recipe:
    """How a population's pinned list is REPRODUCED from the live corpus.

    `candidates` narrows the base BEFORE the reject list is taken, so a reject list stays about its own
    question: `lute`'s rejects are the figural non-lute movements, not every two-voice prelude.
    """
    base: str
    parent: str
    union: tuple[str, ...]
    plus: str
    candidates: str
    keep: str
    numbers_in: str
    numbers_not_in: str
    without: str

    def __post_init__(self) -> None:
        named = [bool(self.base), bool(self.parent), bool(self.union)]
        assert sum(named) == 1, (
            f"derive: name exactly one of `base:`, `from:` or `union:`, never two and never none "
            f"(keep={self.keep!r})")
        assert not self.plus or self.union, "derive: `plus:` adds members to a `union:`, so it needs one"


@dataclass(frozen=True)
class Population:
    """A pinned population: the members sec 3 measured, and the recipe that re-derives them."""
    name: str
    voice_counts: tuple[int, ...]   # strictly ascending; one count unless the family reads a list (module doc)
    family: str
    selection: str
    bar_measure: str
    design_bars: int | None
    cite: str
    also_report_under: str      # a second selection this population is also counted under; "" when none
    also_report_reading: str    # what that second count means, stated with it
    derive: Recipe
    gate_overrides: Mapping[str, float]
    members: tuple[MovementKey, ...]

    def __post_init__(self) -> None:
        counts = self.voice_counts
        assert isinstance(counts, tuple) and counts, f"population {self.name}: voices names no count, got {counts!r}"
        assert all(isinstance(n, int) and not isinstance(n, bool) and n >= 2 for n in counts), (
            f"population {self.name}: a texture needs at least two voices, and a count is an int; got {list(counts)}")
        assert list(counts) == sorted(set(counts)), (
            f"population {self.name}: list the voice counts once each, ascending, got {list(counts)}")
        assert self.bar_measure in BAR_MEASURES, (
            f"population {self.name}: bar_measure {self.bar_measure!r} is not one of {list(BAR_MEASURES)}")
        assert self.members and len(set(self.members)) == len(self.members), (
            f"population {self.name}: members empty or duplicated")
        assert bool(self.also_report_under) == bool(self.also_report_reading), (
            f"population {self.name}: a second count states BOTH `also_report_under` and what it means")

    @property
    def voices(self) -> int:
        """The ONE voice count a single-count reader reads. A multi-count population refuses it by name."""
        assert len(self.voice_counts) == 1, (
            f"population {self.name} sounds at {list(self.voice_counts)} voices, not one; read `voice_counts` "
            f"(a single-count reader cannot take one of several)")
        return self.voice_counts[0]


@dataclass(frozen=True)
class PopulationData:
    """`data/selection/populations.yaml`, hydrated and cross-checked."""
    number_sets: Mapping[str, NumberSet]
    movement_sets: Mapping[str, MovementSet]
    duplicate_sources: tuple[DuplicateSource, ...]
    bases: Mapping[str, Base]
    populations: Mapping[str, Population]

    def population(self, name: str) -> Population:
        assert name in self.populations, (
            f"no population {name!r} in data/selection/populations.yaml; declared {sorted(self.populations)}")
        return self.populations[name]

    def duplicates(self) -> Mapping[MovementKey, str]:
        return {d.movement: d.why for d in self.duplicate_sources}

    def at_voices(self, voices: int) -> tuple[Population, ...]:
        return tuple(p for p in self.populations.values() if voices in p.voice_counts)
