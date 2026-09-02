# Candidate cost for the canon solver (spec section 9).

"""The cost that orders the candidates a span's window gate admits (design section 4.3):
soft clashes and unisons weighted against the register-arch excursion and a small
head-fidelity preference (a head cell over a tail). Pure arithmetic; the weights are the
genre's `canon.solver` data.
"""

from common.domain_canon import SolverWeights


def candidate_cost(
    *, weights: SolverWeights, soft_clashes: int, unisons: int, seat_distance: int,
    is_head: bool,
) -> float:
    """`w_clash*(soft_clashes+unisons) + w_arch*seat_distance + w_fidelity*(0 if head else 1)`."""
    return (
        weights.w_clash * (soft_clashes + unisons)
        + weights.w_arch * seat_distance
        + weights.w_fidelity * (0.0 if is_head else 1.0)
    )
