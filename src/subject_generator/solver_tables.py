"""Module-level derived lookup tables + the ``_both_directions`` helper shared
by the core solver contributors (M008 module-size split of ``solver``).

Every table here is computed once at import time from ``degree_distance`` and is
READ-ONLY infrastructure the core contributor blocks consult. The five tables
and ``_both_directions`` were relocated VERBATIM out of ``solver.py`` -- same
comprehensions, same values -- so the built CP-SAT model is byte-identical.
``solver`` and its structural/objective sibling modules import these names from
here; this module imports ONLY the leaf ``harmony`` module, so the import DAG
stays acyclic.
"""

from theory.harmony import degree_distance


# ---------------------------------------------------------------------------
# Module-level derived lookup tables
# ---------------------------------------------------------------------------

_WEAK_COST_TUPLES: list[tuple[int, int, int]] = [
    (a, b, abs(degree_distance(d1=a, d2=b)))
    for a in range(1, 8) for b in range(1, 8)
]

_NON_ASCENDING_PAIRS: list[tuple[int, int]] = [
    (a, b)
    for a in range(1, 8) for b in range(1, 8)
    if degree_distance(d1=a, d2=b) <= 0
]

_STEP_PAIRS: frozenset[tuple[int, int]] = frozenset(
    (a, b) for a in range(1, 8) for b in range(1, 8)
    if abs(degree_distance(d1=a, d2=b)) == 1
)

_NON_STEP_PAIRS: list[tuple[int, int]] = [
    (a, b) for a in range(1, 8) for b in range(1, 8)
    if (a, b) not in _STEP_PAIRS
]

_VALID_PAIRS_BY_INTERVAL: dict[int, list[tuple[int, int]]] = {
    interval: [
        (a, b) for a in range(1, 8) for b in range(1, 8)
        if (b - a) == interval or (b - a + 7) == interval or (b - a - 7) == interval
    ]
    for interval in range(-6, 7)
}


# ---------------------------------------------------------------------------
# Shared helper
# ---------------------------------------------------------------------------


def _both_directions(raw: int) -> tuple[int, int]:
    """Return both diatonic interval options for a raw degree difference.

    E.g. raw=4 (1->5) returns (+4, -3): ascending fourth or descending third.
    raw=-3 (5->2) returns (-3, +4): descending third or ascending fourth.
    raw=0 returns (0, 0) but same-degree pairs are excluded upstream.
    """
    if raw > 0:
        return (raw, raw - 7)
    if raw < 0:
        return (raw, raw + 7)
    return (0, 0)
