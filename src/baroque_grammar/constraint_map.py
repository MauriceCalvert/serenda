"""The immutable ConstraintMap -- a resolved point in the product lattice (doc SS3).

A ConstraintMap holds one value per DECLARED dimension (absent = inherited-as-top,
never widenable). It is stored as a key-sorted tuple of pairs so it is hashable,
frozen (L022) and value-equal irrespective of insertion order -- the resolution
theorem's order-independence (SS2.7) shows up as ConstraintMap equality.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class ConstraintMap:
    items: tuple[tuple[str, object], ...]

    def get(self, *, dimension: str) -> object:
        """The value for a dimension, or None if this map never constrained it."""
        for name, value in self.items:
            if name == dimension:
                return value
        return None

    def has(self, *, dimension: str) -> bool:
        return any(name == dimension for name, _ in self.items)

    def dimensions(self) -> tuple[str, ...]:
        return tuple(name for name, _ in self.items)


def constraint_map(*, mapping: dict) -> ConstraintMap:
    """Build a ConstraintMap from a dimension->value mapping (key-sorted)."""
    return ConstraintMap(items=tuple(sorted(mapping.items(), key=lambda kv: kv[0])))
