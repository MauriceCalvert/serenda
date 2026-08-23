# Degree convention: 1-based (tonic=1, leading tone=7)

"""The answer-type derivation the compose + sweep paths share (counterpoint.answer).

A subject calls for a TONAL answer when its head emphasises the dominant -- it opens on
the dominant (degree 5), or reaches the dominant region {5,6,7} within its first two
notes -- and a REAL answer otherwise. A dominant note reached later, in the body, does
NOT trigger tonal. The falsifier: an opening degree outside {1,5} is refused.
"""
import pytest

from counterpoint.answer import derive_answer_type


def check_dominant_opening_is_tonal() -> None:
    """A subject opening on the dominant is always answered tonally."""
    assert derive_answer_type(subject_degrees=[5, 4, 3, 2, 1], opening_degree=5) == "tonal"


def check_tonic_opening_with_dominant_in_head_is_tonal() -> None:
    """A tonic-opening subject whose SECOND note is in the dominant region takes a
    tonal answer (the classical tonic<->dominant opening gesture)."""
    assert derive_answer_type(subject_degrees=[1, 5, 4, 3], opening_degree=1) == "tonal"


def check_tonic_opening_plain_head_is_real() -> None:
    """A tonic-opening subject whose head stays in the tonic region takes a real answer."""
    assert derive_answer_type(subject_degrees=[1, 3, 2, 1], opening_degree=1) == "real"


def check_dominant_note_after_the_head_is_still_real() -> None:
    """A dominant note reached AFTER the two-note head does not trigger a tonal answer."""
    assert derive_answer_type(subject_degrees=[1, 2, 5, 3], opening_degree=1) == "real"


def check_opening_degree_outside_one_or_five_is_refused() -> None:
    """Only the tonic (1) and dominant (5) openings are legal; a third-opening is
    refused loudly rather than silently mis-answered (must-reject)."""
    with pytest.raises(AssertionError):
        derive_answer_type(subject_degrees=[3, 2, 1], opening_degree=3)
