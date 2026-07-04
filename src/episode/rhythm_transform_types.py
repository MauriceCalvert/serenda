"""Data types for rhythm transforms: TransformedGrid and TransformSpec.

See docs/Tier4_Specs/rhythm_transform.md.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

_VALID_PATTERNS: frozenset[str] = frozenset({
    "equal", "dotted", "reverse_dotted",
})

_VALID_TYPES: frozenset[str] = frozenset({
    "original", "diminish", "augment",
})

_VALID_SCOPES: frozenset[str] = frozenset({
    "any", "short", "extended",
})


@dataclass(frozen=True)
class TransformedGrid:
    """Result of applying a rhythm transform to a base rhythm."""

    positions: tuple[tuple[Fraction, Fraction], ...]  # (onset, duration)
    knot_mask: tuple[bool, ...]                       # True = skeleton knot
    transform_name: str
    # #0019 (OD-5): True marks the SHORT of a dotted pair (the snap).
    # Grid post-processing must never stretch a marked position -- a
    # stretched snap degenerates the figure (3/16+1/16 -> 3/16+3/16, a
    # tresillo). None = the producer creates no dotted pairs.
    dotted_short_mask: tuple[bool, ...] | None = None

    def __post_init__(self) -> None:
        assert len(self.positions) == len(self.knot_mask), (
            f"positions length {len(self.positions)} != "
            f"knot_mask length {len(self.knot_mask)}"
        )
        assert len(self.positions) > 0, "TransformedGrid must have at least one position"
        assert (
            self.dotted_short_mask is None
            or len(self.dotted_short_mask) == len(self.positions)
        ), (
            f"dotted_short_mask length {len(self.dotted_short_mask)} != "
            f"positions length {len(self.positions)}"
        )

    def short_at(self, index: int) -> bool:
        """True iff position *index* is a marked dotted short."""
        if self.dotted_short_mask is None:
            return False
        return self.dotted_short_mask[index]


@dataclass(frozen=True)
class TransformSpec:
    """One named transform loaded from YAML."""

    name: str
    type: str
    subdivisions: tuple[int, ...]
    subdivision_pattern: str
    min_input_duration: Fraction
    weight: float
    scope: str

    def __post_init__(self) -> None:
        assert self.type in _VALID_TYPES, (
            f"TransformSpec '{self.name}': type '{self.type}' "
            f"not in {sorted(_VALID_TYPES)}"
        )
        assert self.subdivision_pattern in _VALID_PATTERNS, (
            f"TransformSpec '{self.name}': subdivision_pattern "
            f"'{self.subdivision_pattern}' not in {sorted(_VALID_PATTERNS)}"
        )
        assert self.scope in _VALID_SCOPES, (
            f"TransformSpec '{self.name}': scope '{self.scope}' "
            f"not in {sorted(_VALID_SCOPES)}"
        )
        assert self.weight > 0, (
            f"TransformSpec '{self.name}': weight must be > 0, got {self.weight}"
        )
        assert self.min_input_duration > Fraction(0), (
            f"TransformSpec '{self.name}': min_input_duration must be > 0"
        )
        assert all(s >= 1 for s in self.subdivisions), (
            f"TransformSpec '{self.name}': all subdivisions must be >= 1, "
            f"got {self.subdivisions}"
        )
