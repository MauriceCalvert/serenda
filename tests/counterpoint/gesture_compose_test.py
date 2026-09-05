# Degree convention: 1-based (tonic=1, leading tone=7)

"""Gesture-first subject composer: falsifiers (E007) + construction guarantees.

Covers the single-line legality checker (gesture_legal -- its must-reject fixtures), the head-class
quota schedule (gesture_class), head selection per class (gesture_head), the shape classifier
(gesture_source), and the composer itself (gesture_compose: legal, ends on a broadened tonic,
truthful zones, budget-exact, deterministic).
"""
import random
from fractions import Fraction

from counterpoint.duration_window import default_window
from counterpoint.gesture_class import class_weights, schedule
from counterpoint.gesture_compose import compose_batch, compose_subject
from counterpoint.gesture_rhythm import RhythmSource
from counterpoint.gesture_head import draw_head
from counterpoint.gesture_legal import is_legal
from counterpoint.gesture_source import (
    ARPEGGIO, HAMMER, HEAD_CLASSES, NEIGHBOUR, OCTAVE_FRAME, RESOLVED_LEAP, SCALE, classify)

_EIGHTH = Fraction(1, 8)


def _degrees(pls: tuple[int, ...], start: int = 1) -> tuple[int, ...]:
    return tuple(((start - 1 + pl) % 7) + 1 for pl in pls)


def _durs(n: int) -> tuple[Fraction, ...]:
    return tuple(_EIGHTH for _ in range(n))


# ---- gesture_legal: must-reject fixtures (E007) ---------------------------------------------

def check_legal_rejects_four_note_oscillation() -> None:
    """A period-2 oscillation over four+ notes is refused (D006 asymmetry)."""
    pls = (0, 2, 0, 2, 0)
    assert not is_legal(_degrees(pls), pls, _durs(5), key="C", metre=(4, 4))


def check_legal_rejects_palindrome() -> None:
    """A contour that reads the same reversed is refused (D006 asymmetry)."""
    pls = (0, 2, 4, 2, 0)
    assert not is_legal(_degrees(pls), pls, _durs(5), key="C", metre=(4, 4))


def check_legal_rejects_over_ambitus() -> None:
    """A line spanning more than a twelfth is refused."""
    pls = (0, 3, 6, 9, 12)
    assert not is_legal(_degrees(pls), pls, _durs(5), key="C", metre=(4, 4))


def check_legal_rejects_over_leap() -> None:
    """A single melodic leap wider than an octave is refused."""
    pls = (0, 8, 0)
    assert not is_legal(_degrees(pls), pls, _durs(3), key="C", metre=(4, 4))


def check_legal_accepts_clean_line() -> None:
    """A compact, asymmetric, in-compass line passes."""
    pls = (0, 2, 4, 3, 2, 1)
    assert is_legal(_degrees(pls), pls, _durs(6), key="C", metre=(4, 4))


# ---- gesture_source: the classifier ----------------------------------------------------------

def check_classifier_sorts_the_named_shapes() -> None:
    """Each class's canonical corpus shape classifies to that class."""
    assert classify((0, 1, 2)) == SCALE
    assert classify((0, -1, 0)) == NEIGHBOUR
    assert classify((0, 0, 0)) == HAMMER
    assert classify((0, 2, 4)) == ARPEGGIO
    assert classify((0, 3, 2)) == RESOLVED_LEAP
    assert classify((0, 7, 8)) == OCTAVE_FRAME


# ---- gesture_class: the quota schedule -------------------------------------------------------

def check_schedule_is_exact_and_spread() -> None:
    """Over N draws each class lands within +-1 of its ideal share, the sum is exactly N, and no
    positive-weight class is dropped."""
    n, archetype = 120, "mixed"
    seq = schedule(n, archetype)
    assert len(seq) == n
    weights = class_weights(archetype)
    for cls, weight in weights.items():
        count = seq.count(cls)
        assert abs(count - weight * n) < 1.0, f"{cls}: {count} vs ideal {weight * n}"
        assert count >= 1, f"positive-weight class {cls} dropped"


# ---- gesture_head: selection per class -------------------------------------------------------

def check_draw_head_matches_the_class() -> None:
    """A drawn head is of the requested class, on a window-legal distinctive rhythm, seated at
    the opening degree."""
    window = default_window()
    for cls in HEAD_CLASSES:
        head = draw_head(cls=cls, window=window, start_degree=1, rng=random.Random(3))
        assert classify(head.pitch_levels) == cls
        assert all(d in window.legal_durations for d in head.durations)
        assert len(set(head.durations)) > 1                    # distinctive (non-uniform)
        assert head.degrees == _degrees(head.pitch_levels, start=1)


# ---- gesture_compose: the constructed subject ------------------------------------------------

def check_compose_subject_is_legal_and_arrives() -> None:
    """A composed subject is legal, ends on a broadened tonic, has truthful ordered zones, and
    fills the frame exactly."""
    subject = compose_subject(cls=RESOLVED_LEAP, metre=(4, 4), n_bars=2, home_key="C",
                              opening_degree=1, rng=random.Random(1000),
                              rhythm=RhythmSource(name="inventions", metre=(4, 4)))
    assert subject is not None
    assert is_legal(subject.degrees, subject.pitch_levels, subject.durations,
                    key="C", metre=(4, 4))
    assert subject.degrees[-1] == 1 and subject.durations[-1] >= Fraction(1, 8)
    zones = subject.zones
    assert 0 < zones.kopfmotiv_end <= zones.fortspinnung_end <= zones.kadenz_end
    assert zones.kadenz_end == len(subject.degrees)
    assert sum(subject.durations) == Fraction(2)


def check_compose_is_deterministic() -> None:
    """Same seed, same batch (A005/A008)."""
    kw = dict(n=12, metre=(4, 4), n_bars=1, home_key="C", opening_degree=1,
              archetype="mixed", seed=1,
              rhythm=RhythmSource(name="inventions", metre=(4, 4)))
    first = compose_batch(**kw)
    second = compose_batch(**kw)
    assert [s.pitch_levels for s in first] == [s.pitch_levels for s in second]
    assert [s.durations for s in first] == [s.durations for s in second]
