"""TransformResult dataclass shared across the transform catalogue."""

import dataclasses
from fractions import Fraction


@dataclasses.dataclass(frozen=True)
class TransformResult:
    """Result of applying a transformation to a degree/duration sequence."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    transform_name: str
    source: str
