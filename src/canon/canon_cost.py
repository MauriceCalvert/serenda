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
        + weights.w_arch * seat_distance
        + weights.w_fidelity * (0.0 if in_family else 1.0)
    )
