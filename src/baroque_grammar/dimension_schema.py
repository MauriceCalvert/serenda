"""The fixed dimension schema Delta (doc SS2.1, build step 1).

Every grammar dimension is classified ONCE, here at the root, as exactly one of:
  * CONSTRAINT -- normative, narrow-only, meet-folded down the chain (SS2.2). A
    CONSTRAINT whose residual admissible set has cardinality > 1 at an
    instantiable leaf becomes a ``seed_surface`` draw -- "drawn" is NOT a third
    bucket (SS2.1).
  * DEFAULT -- non-normative, last-writer-wins cascade (SS2.3); never drawn.

A dimension is never a constraint in one node and a default in another, which
kills cross-stratum collision by construction. Each CONSTRAINT dimension names
the LATTICE KIND that supplies its meet (SS2.2); DEFAULT dimensions cascade and
carry no lattice. This module is pure data + lookups (A003 rules-are-data).
"""
from dataclasses import dataclass
from enum import Enum, auto


class Bucket(Enum):
    CONSTRAINT = auto()
    DEFAULT = auto()


class LatticeKind(Enum):
    SET = auto()            # powerset intersection (mode, forces, cadence_inventory, ...)
    INTERVAL = auto()       # closed integer interval intersection (voices, length_band)
    MIN = auto()            # min over N cup {unbounded} (panel_ceiling)
    CONJUNCTION = auto()    # clause-set union, order reversed (cell_traits)
    REFINES = auto()        # template poset, finer wins (tonal_plan)
    CASCADE = auto()        # no lattice -- DEFAULT dimensions only


@dataclass(frozen=True)
class DimensionSpec:
    bucket: Bucket
    kind: LatticeKind


# The closed schema. CONSTRAINT dims meet-fold; DEFAULT dims cascade. Adding a
# dimension is a schema edit here, never an ad-hoc field elsewhere (SS2.1).
DIMENSION_SCHEMA: dict[str, DimensionSpec] = {
    "mode": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "voices": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.INTERVAL),
    "forces": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "panel_ceiling": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.MIN),
    "metre": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "cadence_inventory": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "tonal_plan": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.REFINES),
    "cell_traits": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.CONJUNCTION),
    "currency": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "register": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.INTERVAL),
    "sequence_engine": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "foreign_relaunch_key": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.SET),
    "length_band": DimensionSpec(bucket=Bucket.CONSTRAINT, kind=LatticeKind.INTERVAL),
    "tempo": DimensionSpec(bucket=Bucket.DEFAULT, kind=LatticeKind.CASCADE),
    "harmonic_rhythm": DimensionSpec(bucket=Bucket.DEFAULT, kind=LatticeKind.CASCADE),
}


def spec_for(*, dimension: str) -> DimensionSpec:
    """The spec for a dimension name, or a located assert naming the closed set."""
    spec: DimensionSpec | None = DIMENSION_SCHEMA.get(dimension)
    assert spec is not None, (
        f"unknown dimension {dimension!r}; the closed schema is "
        f"{sorted(DIMENSION_SCHEMA)}"
    )
    return spec


def is_constraint(*, dimension: str) -> bool:
    return spec_for(dimension=dimension).bucket is Bucket.CONSTRAINT
