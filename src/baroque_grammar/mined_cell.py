"""MinedCell -- a mined gesture with its derived trait profile (doc SS3 cell_traits).

The per-piece invariant material the grammar spins: a signed diatonic-interval
shape, its coupled rhythm, and the CONJUNCTION trait clauses it satisfies (the
predicate the pool filters on). The traits are DERIVED from the mined gesture
(cell_vocab.derive_traits) -- the mining-honesty seam (doc SS7.3): a wrong
derivation makes the pool unsound in a way the formalism cannot detect.
"""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class MinedCell:
    id: str
    intervals: tuple[int, ...]
    durations: tuple[Fraction, ...]
    traits: frozenset[str]
