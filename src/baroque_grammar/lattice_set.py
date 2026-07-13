"""The SET (powerset-intersection) lattice kind (doc SS2.2).

Values are ``frozenset``s of admissible tokens; the meet is intersection; a child
narrows by dropping tokens. Powers mode, forces, metre, cadence_inventory (a set
of (class, locus, finality) flag-tuples), currency, sequence_engine and
foreign_relaunch_key -- every dimension whose admissible set is an explicit
enumeration. Order over the lattice: subset is more-restrictive (a smaller set
admits fewer pieces).
"""


def meet(*, a: frozenset, b: frozenset) -> frozenset:
    """The intersection -- the admissible tokens both operands allow."""
    return a & b


def is_empty(*, value: frozenset) -> bool:
    """An empty set admits nothing: a contradiction the fold rejects."""
    return len(value) == 0
