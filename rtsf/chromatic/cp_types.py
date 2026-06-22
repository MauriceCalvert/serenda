"""Typed data schemas for the chromatic harmonic planner (Appendix B.2).

Every type is a frozen dataclass (L022); no mutable state crosses a call
boundary. These are the contracts the four layers pass between each other:
the grammar emits a Derivation, the geometry voices it into a VoicedSkeleton,
the selector scores the tree, the arc scores the realised tension curve.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class KeyTransform:
    """A re-rooting move attached to a tonicization production.

    `kind` selects the arithmetic in keys.py; `param` is the single
    kind-specific argument (e.g. "up" for a fifth, "b6" for a chromatic
    mediant, "tritone" for an enharmonic pivot). Identity carries "".
    """
    kind:  str
    param: str


@dataclass(frozen=True)
class Production:
    """One grammar rule (Appendix B.1), loaded from YAML (A003).

    arity is len(rhs): 0 = terminal (emits a region), 1 = unary
    (tonicization / pivot, carries a key_transform + remoteness), 2 =
    binary (prolongation / cadence / pre-dominant, splits the budget).
    `emits` is the (numeral, function) of a terminal; None otherwise.
    """
    id:            str
    lhs:           str
    rhs:           tuple[str, ...]
    weight:        float
    key_transform: KeyTransform
    remoteness:    int
    emits:         tuple[str, str] | None  # (numeral, function) for terminals
    pivot_chord:   str | None              # e.g. "dim7" for the trapdoor
    max_budget:    int | None              # legal only at budget <= this (None = no ceiling)


@dataclass(frozen=True)
class ChordRegion:
    """One leaf of the derivation's yield: a functional chord in a (possibly
    tonicized) local key. Chromaticism lives in the key journey, so each
    region is diatonic within its own key."""
    numeral:    str   # Roman numeral in `key`, e.g. "I", "V", "IV"
    function:   str   # "T" | "PD" | "D"
    key:        str   # the local (tonicized) key string
    remoteness: int   # cumulative key-transform distance from home


@dataclass(frozen=True)
class ProductionNode:
    """A node of the retained derivation tree (s3.4: the tree, not just its
    yield, because reducibility is a property of the tree). A terminal node
    carries its emitted region and has no children."""
    symbol:        str
    key:           str
    production_id: str
    children:      tuple["ProductionNode", ...]
    region:        ChordRegion | None


@dataclass(frozen=True)
class Derivation:
    """A complete grammar draw under one seed."""
    tree:    ProductionNode
    regions: tuple[ChordRegion, ...]   # the yield, in time order
    logprob: float                     # sum of log P(production | legal set)


@dataclass(frozen=True)
class Voicing:
    """One region realised as a registral chord in the central band."""
    pitches: tuple[int, ...]   # sorted MIDI


@dataclass(frozen=True)
class VoicedSkeleton:
    """Layer 2 output: the voiced skeleton + the per-adjacency cost vector
    the selector reads. `regions` mirrors the derivation yield."""
    regions: tuple[ChordRegion, ...]
    voicing: tuple[Voicing, ...]
    vl_cost: tuple[float, ...]   # len == len(regions) - 1


@dataclass(frozen=True)
class PanelSpec:
    """The formal planner's request for one free panel (s8 input)."""
    home_key: str
    budget:   int   # termination-pressure scalar (PANEL_BUDGET_DEFAULT)


@dataclass(frozen=True)
class PlannedArc:
    """The dual-tension target (s6.3). The single genuine architectural
    extension the design flags: two independent tension dimensions. Kept
    local to this component rather than mutating the shipped DramaturgicArc
    (s8: widening FormalPlan is an architecture gap to file, not branch in
    place). Each curve is sampled at a normalised position in [0, 1]."""
    harmonic_tension:   tuple[float, ...]
    structural_tension: tuple[float, ...]


@dataclass(frozen=True)
class PanelResult:
    """The selected candidate plus the score components, for provenance
    (s3.5 / s10: every candidate carries a reproducible record)."""
    skeleton:  VoicedSkeleton
    derivation: Derivation
    seed:      int
    r_term:    float   # R(tree) = -logprob
    i_term:    float   # I(yield) information dynamics
    selector:  float   # -alpha*R + beta*I
    arc_cost:  float   # DTW(realised, planned)
    vl_term:   float   # mean orbifold voice-leading cost (smoothness)
    stasis:    int     # count of adjacent regions identical in (numeral, function, key)
    score:     float   # selector - lambda*arc_cost - gamma*vl_term - delta*stasis
