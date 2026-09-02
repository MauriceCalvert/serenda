"""Optimal fugal answer for a catalogue subject.

Classical practice answers a subject either with a REAL answer (exact
transposition to the dominant, a fifth up) or a TONAL answer (the head adjusted
at the tonic<->dominant boundary so the answer does not over-tonicise the
dominant). This module derives BOTH via counterpoint.answer and marks
the optimal: the tonal answer whenever it actually deviates from the real one (a
mutation was required), else the real answer -- the two coincide when the subject
never crosses the boundary in a way that needs adjusting.

The answer is a deterministic function of the subject degrees, recomputed here
rather than stored per note; the catalogue records only the small verdict.
"""
from dataclasses import dataclass
from fractions import Fraction

from counterpoint.answer import derive_answer_type, generate_answer

# The default head when the kopfmotiv is unknown: the first two notes (the opening gesture).
_HEAD_LEN: int = 2


@dataclass(frozen=True)
class OptimalAnswer:
    """The chosen answer plus the rejected alternative's name."""
    optimal: str                        # "real" | "tonal"
    degrees: list[int]
    mutations: list[tuple[int, int]]    # (note index, tonal-minus-real degree delta)
    alternative: str                    # the other answer type


def optimal_answer(
    *, subject_degrees: list[int], subject_durations: list[Fraction],
    opening_degree: int, home_key: str, head_len: int = _HEAD_LEN,
) -> OptimalAnswer:
    """Derive the real answer and pick the optimal. The real answer stands unless the subject's
    HEAD calls for a tonal answer (counterpoint.answer.derive_answer_type: a dominant opening,
    or degree 5 in the head), in which case the tonal answer is optimal and *mutations* are the
    note positions where it departs from the real answer, with the degree delta. *home_key* is
    retained for the catalogue caller's signature (the answer is key-free)."""
    del home_key  # the answer transform is key-free; kept only for the caller's signature
    real: list[int] = generate_answer(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        answer_type="real", opening_degree=opening_degree, head_len=head_len,
    )[0]
    if derive_answer_type(subject_degrees, opening_degree, head_len) != "tonal":
        return OptimalAnswer(
            optimal="real", degrees=real, mutations=[], alternative="tonal",
        )
    tonal: list[int] = generate_answer(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        answer_type="tonal", opening_degree=opening_degree, head_len=head_len,
    )[0]
    mutations: list[tuple[int, int]] = [
        (i, t - r) for i, (r, t) in enumerate(zip(real, tonal)) if r != t
    ]
    # The head flagged a tonal answer, but if the tonal answer does not actually differ from
    # the real one (no dominant-region head note to mutate), the real answer stands.
    if not mutations:
        return OptimalAnswer(
            optimal="real", degrees=real, mutations=[], alternative="tonal",
        )
    return OptimalAnswer(
        optimal="tonal", degrees=tonal, mutations=mutations, alternative="real",
    )
