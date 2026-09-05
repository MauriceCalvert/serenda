# Candidate cost for the canon solver (spec section 9).

"""The cost that orders the candidates a span's window gate admits (design section 4.3):
soft clashes and unisons weighted against the register-arch excursion and a small
material-fidelity preference. Pure arithmetic; the weights are the genre's `canon.solver` data.

Design section 4.3 wrote the fidelity term as "a head cell over a tail", which was written before
the span schedule existed and is the DEGENERATE case of it: with one family for the whole body the
preference never varies with position, so it cannot break a walk out of a repeated cell. It is
therefore read here against the SPAN's own drawn family (spec section 7) -- head where the schedule
drew head, tail where it drew tail, cs where it drew cs -- which is the same term made
position-dependent, and the engine's only lever on WHICH material sounds WHERE.
"""

from common.domain_canon import SolverWeights


def candidate_cost(
    *, weights: SolverWeights, soft_clashes: int, unisons: int, seat_distance: int,
    in_family: bool,
) -> float:
    """`w_clash*(soft_clashes+unisons) + w_arch*seat_distance + w_fidelity*(0 if in_family else 1)`."""
    return (
        weights.w_clash * (soft_clashes + unisons)
        + candidate_bound(weights=weights, seat_distance=seat_distance, in_family=in_family)
    )


def candidate_bound(
    *, weights: SolverWeights, seat_distance: int, in_family: bool,
) -> float:
    """The part of the cost that needs no images -- and therefore a LOWER BOUND on the whole of it.

    The clash term is `w_clash * (soft_clashes + unisons)` with both counts at or above zero and
    `w_clash` likewise (`SolverWeights` asserts it), so the total can only rise from here. That is
    what lets a span's candidates be ordered without minting them all (`canon_span_order`): a
    candidate waits under this bound and is measured only when the bound alone brings it to the
    front, and the resulting order is the full sort's exactly."""
    return (
        weights.w_arch * seat_distance
        + weights.w_fidelity * (0.0 if in_family else 1.0)
    )
