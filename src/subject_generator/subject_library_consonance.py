"""Consonance tables and validation constants for the subject library.

Holds the invariant tables and interval-consonance predicates shared by the
subject-pair validator. Kept separate from the library facade so both the
validation helpers and the facade import from one authoritative source.
"""


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

VALID_INVERSION_INTERVALS: frozenset[int] = frozenset({7, 9, 11})
VALID_ANSWER_TYPES: frozenset[str] = frozenset({"tonal", "real"})
DEGREE_MIN: int = 1
DEGREE_MAX: int = 7

CANONICAL_KEYS: list[str] = [
    "C", "G", "D", "A", "E", "F",
    "Am", "Em", "Bm", "Dm", "Gm",
]

# Consonance tables per inversion distance (diatonic interval mod 7).
_CONSONANCE_TABLE: dict[int, frozenset[int]] = {
    7:  frozenset({0, 2, 4, 5}),
    9:  frozenset({0, 2, 4, 5}),
    11: frozenset({0, 2, 4}),
}


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def consonance_set(inversion_interval: int) -> frozenset[int]:
    """Return the set of valid vertical intervals (mod 7) for *inversion_interval*."""
    assert inversion_interval in _CONSONANCE_TABLE, (
        f"inversion_interval must be one of {sorted(_CONSONANCE_TABLE)}; "
        f"got {inversion_interval}"
    )
    return _CONSONANCE_TABLE[inversion_interval]


def inversion_check(vertical: int, inversion_distance: int) -> bool:
    """Return True if both *vertical* and its inversion are consonant."""
    cset: frozenset[int] = consonance_set(inversion_interval=inversion_distance)
    return (vertical % 7 in cset) and ((inversion_distance - vertical) % 7 in cset)
