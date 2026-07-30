"""Opening-window value types + grid helpers, shared by the loaders and the miner.

Relocated out of fastload so the analysis path (notesload) never drags in the DB.
Frozen: an opening is built once at load and never mutated afterwards (L022).
"""
from dataclasses import dataclass, field
from typing import List, Optional

from vendor.barok.diatonic.core.key import Key

from corpus.pipeline.constants import RHYTHM_GRID

_GRID_TOL: float = 1e-6


@dataclass(frozen=True)
class OpeningNote:
    midi: int
    bar: int                # 1-based, derived from a snapped offset
    coarse_duration: float  # quantise_duration -- power of 2, for discovery
    fine_duration: float    # snapped to 1/32 -- for emission
    on_grid: bool           # duration exact on 1/32 (notated, triplet-free)


@dataclass(frozen=True)
class PieceOpening:
    piece_id: int
    source_file: str
    key: Optional[Key]
    notes: List[OpeningNote] = field(default_factory=list)


def snap_to_grid(value: float, grid: int = RHYTHM_GRID) -> float:
    """Snap to the nearest 1/grid."""
    return round(value * grid) / grid


def is_on_grid(value: float, grid: int = RHYTHM_GRID) -> bool:
    """True if value is (within tolerance) an exact multiple of 1/grid."""
    return abs(value * grid - round(value * grid)) < _GRID_TOL
