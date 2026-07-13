"""The CONJUNCTION lattice kind for cell_traits (doc SS2.2).

cell_traits is a CONJUNCTION of trait clauses -- a mined cell is admissible iff
it satisfies EVERY clause. Adding a clause narrows the admissible set, so the
meet is clause-set UNION and the order is REVERSED relative to SET: a superset of
clauses is more-restrictive. This is the one lattice whose meet grows the stored
value; getting the direction wrong would silently invert narrow-only, so it lives
in its own module with its own reject-fixture (E007).

Clause-level emptiness is NOT decided here: two contradictory clauses
(minor-third AND major-third) are a legal conjunction whose UNSATISFIABILITY
surfaces as an empty mined-cell POOL at pool build (doc SS7.4), not as a lattice
error.
"""


def meet(*, a: frozenset, b: frozenset) -> frozenset:
    """The union of clauses -- a cell must satisfy the constraints of BOTH."""
    return a | b


def is_empty(*, value: frozenset) -> bool:
    """A clause conjunction is never lattice-empty (emptiness is a pool concern)."""
    return False
