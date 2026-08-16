"""`_score_melodic_quality` measures PITCH LEVELS, not wrapped degrees.

The five pitch-shape components (span, interval variety, contour changes, characteristic
leap, contour alignment) were reading the wrapped `degrees` representation, which cannot
answer any of the questions they ask. The sharpest symptom: from the tonic, a rising
fourth and a falling fifth wrap to the SAME degrees, so they scored identically and the
choice between them fell through to enumeration order -- every generated prelude figure
opened by dropping a fifth.

Each test below pairs the case the fix must now distinguish with the invariant it must
NOT disturb (components 6 and 7 stay on degrees, which is the right frame for them).
"""

from subject_generator.objective_kopfmotiv_score import (
    _contour_alignment,
    _contour_change_ratio,
    _interval_variety,
    _max_leap_norm,
    _score_melodic_quality,
)

# The two heads at the heart of the bug. Both start on the tonic and move to degree 4;
# one rises a fourth, the other falls a fifth. Wrapped degrees cannot tell them apart.
_DEGREES_TO_FOURTH: tuple[int, ...] = (1, 4, 3, 2)
_RISING_FOURTH: tuple[int, ...] = (0, 3, 2, 1)     # pitch levels: up a 4th, then down
_FALLING_FIFTH: tuple[int, ...] = (0, -4, -5, -6)  # pitch levels: down a 5th, then down


def _melodic(levels: tuple[int, ...], contour: str = "mixed") -> float:
    return _score_melodic_quality(
        degrees=_DEGREES_TO_FOURTH, pitch_levels=levels,
        span_limit=9, mode="major", contour=contour)


def check_rising_fourth_and_falling_fifth_no_longer_score_alike() -> None:
    """THE REGRESSION. Identical wrapped degrees, opposite gestures: the score must now
    separate them. Equality here is the defect that made enumeration order decide."""
    assert _melodic(_RISING_FOURTH) != _melodic(_FALLING_FIFTH)


def check_span_is_measured_on_the_unwrapped_line() -> None:
    """A head spanning more than an octave must out-score a compact one on span.

    Under wrapped degrees this was impossible: degrees live in 1..7, so the widest
    measurable span was 6 against a span_limit of 9, and a two-octave head and a
    third-wide one could report the same width."""
    wide: float = _melodic((0, 7, 14, 7))     # two octaves
    narrow: float = _melodic((0, 1, 2, 1))    # a third
    assert wide > narrow


def check_contour_direction_reads_the_real_line() -> None:
    """A descending line must match a `descending` contour and fail an `ascending` one.

    On wrapped degrees the falling fifth reads as degrees 1 -> 4, i.e. ASCENDING, so the
    contour steer was inverted for every interval that crossed the octave."""
    assert _contour_alignment(
        contour="descending", levels=_FALLING_FIFTH, n=4) == 1.0
    assert _contour_alignment(
        contour="ascending", levels=_FALLING_FIFTH, n=4) == 0.3
    assert _contour_alignment(
        contour="ascending", levels=_RISING_FOURTH, n=4) == 1.0


def check_interval_variety_does_not_fold_an_octave_onto_a_unison() -> None:
    """The mod-7 fold is gone. An octave and a second are DIFFERENT interval sizes; the
    fold mapped 7 -> 0 and 6 -> 1, calling a seventh a second."""
    # levels 0, 7, 8: an octave then a second -- two distinct sizes out of two intervals.
    assert _interval_variety(levels=(0, 7, 8), n=3) == 1.0
    # levels 0, 1, 2: two seconds -- one distinct size out of two.
    assert _interval_variety(levels=(0, 1, 2), n=3) == 0.5


def check_max_leap_is_the_real_interval() -> None:
    """A falling fifth is a leap of 4 steps and saturates the fourth-normalised bonus;
    a stepwise line does not."""
    assert _max_leap_norm(levels=_FALLING_FIFTH, n=4) == 1.0
    assert _max_leap_norm(levels=(0, 1, 2, 3), n=4) == 1 / 3


def check_contour_changes_count_real_reversals() -> None:
    """Up-then-down is one reversal; a monotone run is none."""
    assert _contour_change_ratio(levels=(0, 3, 2, 1), n=4) == 0.5
    assert _contour_change_ratio(levels=(0, 1, 2, 3), n=4) == 0.0


def check_tonic_economy_and_closing_still_read_degrees() -> None:
    """The two harmonic-function components must be UNMOVED by pitch level: transposing
    the whole line by an octave changes every level and no degree, so a head whose
    degrees are unchanged keeps the same tonic count and the same closing tone.

    Held here because moving these to pitch levels would be the obvious over-reach --
    'which scale degree' is exactly what a degree is for."""
    base: float = _melodic((0, 3, 2, 1))
    octave_up: float = _melodic((7, 10, 9, 8))
    # Same shape an octave up: span, variety, contour and leap are all identical, and
    # degrees are untouched -- so the total must be identical too.
    assert base == octave_up
