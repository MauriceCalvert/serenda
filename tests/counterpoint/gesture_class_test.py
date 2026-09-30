"""The head-class quota cores (counterpoint.gesture_class; subject_quality_first.md P3): the canons' prior,
weights and schedule are the cores over head_source -- a within-run code-path identity, never a golden file
(E008) -- the library's schedule keeps every class its weights can seat, and an all-zero prior is refused."""
from __future__ import annotations

import math

import pytest

from counterpoint.gesture_class import (
    _ARCHETYPE_BIAS, class_weights, class_weights_over, corpus_prior, prior_of, schedule, schedule_over,
)
from counterpoint.gesture_source import HEAD_CLASSES, shapes_by_count
from counterpoint.subject_heads_library import library_prior, library_schedule

# Every archetype the bias table names, plus one it does not (which leaves the prior unscaled).
_ARCHETYPES: tuple[str, ...] = (*_ARCHETYPE_BIAS, "no_such_archetype")
_SLOTS_MAX: int = 48


def check_the_canon_schedule_is_the_cores_over_the_corpus_prior() -> None:
    assert corpus_prior() == prior_of(shapes_by_count())
    for archetype in _ARCHETYPES:
        assert class_weights(archetype) == class_weights_over(corpus_prior(), archetype)
        for n in range(1, 25):
            assert schedule(n, archetype) == schedule_over(n, class_weights_over(corpus_prior(), archetype))


def check_the_library_schedule_is_the_cores_over_the_library_prior() -> None:
    assert sum(library_prior().values()) == pytest.approx(1.0)
    for archetype in _ARCHETYPES:
        for n in range(1, 25):
            assert library_schedule(n, archetype) == schedule_over(
                n, class_weights_over(library_prior(), archetype))


def check_the_library_schedule_keeps_every_class_its_weights_can_seat() -> None:
    """Hamilton gives a class at least one slot once its ideal share reaches one (n >= 1 / weight); below
    that a small class can lose its remainder to a larger one, so the property starts there."""
    for archetype in _ARCHETYPES:
        weights = class_weights_over(library_prior(), archetype)
        assert set(weights) == set(HEAD_CLASSES)                  # every class is positive in Bach
        for n in range(math.ceil(1 / min(weights.values())), _SLOTS_MAX + 1):
            assert set(library_schedule(n, archetype)) == set(weights)


def check_an_all_zero_prior_is_refused() -> None:
    with pytest.raises(AssertionError):
        class_weights_over({c: 0.0 for c in HEAD_CLASSES}, "mixed")
    with pytest.raises(AssertionError):
        prior_of({3: (((0, 1, 2), 0),)})
    with pytest.raises(AssertionError):
        prior_of({})
