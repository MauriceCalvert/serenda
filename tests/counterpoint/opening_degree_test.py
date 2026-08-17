# Degree convention: 1-based (tonic=1, leading tone=7)

"""The opening-degree contract: when the frame sets it, every subject opens on it; when
it does not, the opening is free (the pure legal set is unchanged)."""

from fractions import Fraction

from counterpoint.solve import enumerate_pairs
from tests.counterpoint.support import make_frame, tonic_slot


def _frame(opening):
    slots = (tonic_slot("C", 0, Fraction(0), Fraction(2)),)
    frame = make_frame(slots=slots, n_bars=2)
    return frame.__class__(**{**frame.__dict__, "opening_degree": opening})


def check_pinned_opening_is_honoured() -> None:
    for opening in (1, 5):
        pairs = enumerate_pairs(frame=_frame(opening), limit=60)
        assert pairs, f"opening_degree {opening}: no solutions"
        assert all(p.voices[0].degrees[0] == opening for p in pairs), (
            f"a subject opened off degree {opening}"
        )


def check_non_tonic_openings_are_legal() -> None:
    # The free model is not secretly tonic-only: pinning a non-tonic opening is feasible,
    # so those subjects are in the legal set (enumerate merely surfaces degree 1 first).
    for opening in (2, 3, 4, 6):
        pairs = enumerate_pairs(frame=_frame(opening), limit=5)
        assert pairs, f"a subject opening on degree {opening} should be legal"
        assert all(p.voices[0].degrees[0] == opening for p in pairs)
