"""Diminution-figure value type and the figure-table provider protocol.

`Figure` is one diminution figure (melodic or bass); `FigureSource` is the
injected table-provider port behind gap-fill / tiling / anti-planing (Phase 3
service port). Split out of `figure_select` for M008; re-exported there so the
public import path `episode.figure_select.Figure` is unchanged.
"""
from __future__ import annotations

import typing
from dataclasses import dataclass
from fractions import Fraction

_DENSITY_RANK: dict[str, int] = {"low": 0, "medium": 1, "high": 2}

# Rhythm-transform class -> preferred figure density. The planner
# selects transforms from the tension curve (v1_1 item 3a), so this
# table is the tension coupling.
DENSITY_BY_TRANSFORM_TYPE: dict[str, str] = {
    "diminish": "high",
    "original": "medium",
    "augment": "low",
}


@dataclass(frozen=True)
class Figure:
    """One diminution figure, melodic or bass."""
    name: str
    degrees: tuple[int, ...]          # relative diatonic offsets; [0] == 0
    weight: float
    cadential_safe: bool
    minor_safe: bool
    requires_leading_tone: bool
    max_density: str                  # "low" | "medium" | "high"
    durations: tuple[Fraction, ...] | None  # bass figures only
    repeatable: bool = True           # may this figure sequence?

    def __post_init__(self) -> None:
        assert len(self.degrees) >= 2, f"{self.name}: needs >= 2 notes"
        assert self.degrees[0] == 0, f"{self.name}: degrees[0] must be 0"
        assert self.max_density in _DENSITY_RANK, (
            f"{self.name}: max_density {self.max_density!r}"
        )
        assert self.durations is None or (
            len(self.durations) == len(self.degrees)
        ), f"{self.name}: durations/degrees length mismatch"

    @property
    def delta(self) -> int:
        return self.degrees[-1]

    @property
    def is_smooth(self) -> bool:
        """True when every internal move is a step or a third -- the
        passing-motion shapes the leap census wants. Arpeggiated and
        broken figures rank below these (the vocabulary exists to
        fill leaps with steps, not to add more leaps)."""
        return all(
            abs(b - a) <= 2
            for a, b in zip(self.degrees, self.degrees[1:])
        )

    @property
    def contour_signs(self) -> tuple[int, ...]:
        """The per-step direction signs of the realised contour: +1 up,
        -1 down, 0 a repeat. Two figures fused into organum (#0095) iff
        they span the same number of grid positions AND share this
        sequence -- same attack grid, same direction at every attack."""
        return tuple(
            (b > a) - (b < a)
            for a, b in zip(self.degrees, self.degrees[1:])
        )


class FigureSource(typing.Protocol):
    """The diminution-figure table provider behind the gap-fill / tiling /
    anti-planing engine (Phase 3 service port). `figure_targets_for_voice`
    takes one as a keyword parameter defaulting to `DEFAULT_FIGURE_SOURCE`, so
    the pure selection logic no longer reaches the module-global YAML caches
    (`_melodic_cache`/`_bass_cache`): the tables are an injected dependency, and
    a test drives selection on a small known figure set. Both methods return
    the per-interval table keyed by figure span (`Figure.delta`)."""

    def melodic_figures(self) -> dict[int, tuple[Figure, ...]]: ...

    def bass_figures(self) -> dict[int, tuple[Figure, ...]]: ...
