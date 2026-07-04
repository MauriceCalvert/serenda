"""Cell catalogue value types and shared chain thresholds."""

import dataclasses
from fractions import Fraction

COMPLEMENTARITY_MIN_FRACTION: float = 0.7
BOUNDARY_SMOOTHNESS_MIN: float = 0.5


@dataclasses.dataclass(frozen=True)
class Cell:
    """A contiguous sub-sequence extracted from a voice.

    Identity is (intervals, durations) -- two cells with the same melodic
    shape at different pitch levels are the same cell.  Absolute degrees
    are kept for downstream consonance checks but are not part of the
    deduplication key.
    """
    intervals: tuple[int, ...]    # signed diatonic intervals (len = len(degrees) - 1)
    degrees: tuple[int, ...]      # absolute degrees (for consonance/placement)
    durations: tuple[Fraction, ...]
    source: str
    source_zone: str
    transform: str
    original_voice: int


@dataclasses.dataclass(frozen=True)
class CellChain:
    """A chain of cells spanning a zone duration."""
    cells: tuple[Cell, ...]
    total_duration: Fraction
    boundary_smoothness: float
    source_diversity: int


@dataclasses.dataclass(frozen=True)
class CellCatalogue:
    """The shared cell catalogue built from a subject pair."""
    cells: tuple[Cell, ...]
    chains: tuple[CellChain, ...] = ()
