# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Exordium recipe and event dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class ExordiumEventSpec:
    voice:    int     # 0-based voice index
    material: str     # from VALID_MATERIALS
    onset:    str     # symbolic onset string

@dataclass(frozen=True)
class ExordiumRecipe:
    name:        str
    voice_count: tuple[int, int]          # (min, max) supported
    events:      tuple[ExordiumEventSpec, ...]

@dataclass(frozen=True)
class ExordiumEvent:
    voice:        int              # 0-based voice index
    material:     str              # from VALID_MATERIALS
    onset:        Fraction         # resolved whole-note offset
    degrees:      list[int]        # 1-based diatonic degrees
    durations:    list[Fraction]   # whole-note units
    pitch_levels: list[int]        # cumulative diatonic offsets
    alteration:   list[int] | None = None  # per-note semitone alteration; None = diatonic
