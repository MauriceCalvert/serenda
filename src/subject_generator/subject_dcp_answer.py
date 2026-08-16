"""Optimal fugal answer for a catalogue subject.

Classical practice answers a subject either with a REAL answer (exact
transposition to the dominant, a fifth up) or a TONAL answer (the head adjusted
at the tonic<->dominant boundary so the answer does not over-tonicise the
dominant). This module derives BOTH via the engine's answer_generator and marks
the optimal: the tonal answer whenever it actually deviates from the real one (a
mutation was required), else the real answer -- the two coincide when the subject
never crosses the boundary in a way that needs adjusting.

The answer is a deterministic function of the subject degrees, recomputed here
rather than stored per note; the catalogue records only the small verdict.
"""
from dataclasses import dataclass
from fractions import Fraction

from subject_generator.answer_generator import generate_answer

# A tonic-opening subject takes a REAL answer unless it emphasises the dominant
# in its HEAD -- opening on the dominant, or reaching it in the first notes (the
# classical tonic<->dominant opening gesture). A dominant note reached later, in
# the body of the subject, does NOT call for a tonal answer. The head is the
# opening gesture: the first two notes.
_HEAD_LEN: int = 2
_DOMINANT_REGION: frozenset[int] = frozenset({5, 6, 7})


@dataclass(frozen=True)
class OptimalAnswer:
    """The chosen answer plus the rejected alternative's name."""
    optimal: str                        # "real" | "tonal"
    degrees: list[int]
    mutations: list[tuple[int, int]]    # (note index, tonal-minus-real degree delta)
    alternative: str                    # the other answer type


def _head_emphasises_dominant(subject_degrees: list[int], opening_degree: int) -> bool:
    """True when the subject calls for a tonal answer: it opens on the dominant,
    or reaches the dominant region within its head (the opening gesture)."""
    if opening_degree == 5:
        return True
    return any(d in _DOMINANT_REGION for d in subject_degrees[:_HEAD_LEN])


def optimal_answer(
    *, subject_degrees: list[int], subject_durations: list[Fraction],
    opening_degree: int, home_key: str,
) -> OptimalAnswer:
    """Derive the real answer and pick the optimal. The real answer stands unless
    the subject's HEAD emphasises the dominant (classical tonal-answer trigger),
    in which case the tonal answer is optimal and *mutations* are the note
    positions where it departs from the real answer, with the degree delta."""
    real: list[int] = generate_answer(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        answer_type="real", opening_degree=opening_degree,
        subject_modulates=False, answer_key_path=None, home_key=home_key,
    )[0]
    if not _head_emphasises_dominant(subject_degrees, opening_degree):
        return OptimalAnswer(
            optimal="real", degrees=real, mutations=[], alternative="tonal",
        )
    tonal: list[int] = generate_answer(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        answer_type="tonal", opening_degree=opening_degree,
        subject_modulates=False, answer_key_path=None, home_key=home_key,
    )[0]
    mutations: list[tuple[int, int]] = [
        (i, t - r) for i, (r, t) in enumerate(zip(real, tonal)) if r != t
    ]
    # The head flagged a tonal answer, but if the engine's tonal answer does not
    # actually differ from the real one, the real answer stands.
    if not mutations:
        return OptimalAnswer(
            optimal="real", degrees=real, mutations=[], alternative="tonal",
        )
    return OptimalAnswer(
        optimal="tonal", degrees=tonal, mutations=mutations, alternative="real",
    )
