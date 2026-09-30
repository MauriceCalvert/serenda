"""Interval quality (theory.melodic_leap; subject_quality_first.md addendum A3): which intervals are altered, which
seams are clean, and the within-run identity with gesture_legal's augmented-second refusal (A007)."""
import random
from fractions import Fraction

import pytest

from counterpoint import gesture_legal
from counterpoint.gesture_legal import FAULT_AUGMENTED_SECOND, legality_faults
from theory.melodic_leap import (
    CLEAN_LEAPS, FIFTH, FOURTH, OCTAVE, SEVENTH, SIXTH, THIRD, altered, altered_by_letters, clean)

# (diatonic steps, semitones) of every clean interval, rising.
_CLEAN: tuple[tuple[int, int], ...] = (
    (1, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 7), (5, 8), (5, 9), (7, 12))


def check_clean_leaps_are_third_fourth_fifth_sixth_octave() -> None:
    """The set is the addendum's words: no seventh, nothing wider than an octave, no step (a step is clean on its
    own)."""
    assert CLEAN_LEAPS == frozenset({THIRD, FOURTH, FIFTH, SIXTH, OCTAVE})
    assert SEVENTH not in CLEAN_LEAPS


def check_every_step_and_clean_leap_is_clean_both_ways() -> None:
    for steps, semitones in _CLEAN:
        assert clean(levels=steps, semitones=semitones) and clean(levels=-steps, semitones=-semitones)
        assert not altered(levels=steps, semitones=semitones)


def check_clean_must_reject() -> None:
    """MUST-REJECT: the unison, both sevenths, the augmented fourth and diminished fifth (the tritone), the
    augmented second, the diminished fourth, the ninth, a diminished octave, and a step against its letters."""
    for steps, semitones in ((0, 0), (6, 10), (6, 11), (3, 6), (4, 6), (1, 3), (3, 4), (8, 14), (7, 11), (1, -1)):
        assert not clean(levels=steps, semitones=semitones), (steps, semitones)
        assert not clean(levels=-steps, semitones=-semitones), (steps, semitones)


def check_altered_reads_the_generic_interval() -> None:
    """Augmented and diminished intervals, simple and compound, and a chromatic unison, are altered; an
    unaltered seventh or tenth is not (altered is quality, not size)."""
    for steps, semitones in ((3, 6), (4, 6), (1, 3), (0, 1), (7, 11), (4, 8), (9, 15 + 3)):
        assert altered(levels=steps, semitones=semitones), (steps, semitones)
    for steps, semitones in ((6, 10), (6, 11), (9, 15), (9, 16), (14, 24), (0, 0)):
        assert not altered(levels=steps, semitones=semitones), (steps, semitones)
        assert not altered(levels=-steps, semitones=-semitones), (steps, semitones)


def check_altered_is_the_augmented_second_test_of_gesture_legal(monkeypatch: pytest.MonkeyPatch) -> None:
    """IDENTITY within one run: on every step a realised line can take -- one to three semitones in the step's
    direction -- gesture_legal's augmented-second refusal fires exactly when `altered` does. The realisation is
    stubbed so its check reads the chosen semitones (the canon's realise never spells an augmented second)."""
    for steps in (1, -1):
        for size in (1, 2, 3):
            midi: list[int] = [60, 60 + steps * size]
            monkeypatch.setattr(gesture_legal, "realise", lambda *args, sounded=midi, **kwargs: (sounded, [0, 0]))
            faults = legality_faults((1, 2), (0, steps), (Fraction(1, 4),) * 2, "C", (4, 4))
            assert (FAULT_AUGMENTED_SECOND in faults) == altered(levels=steps, semitones=steps * size) == (size == 3)


def check_realised_lines_never_disagree_with_gesture_legal() -> None:
    """Over random realised minor and major lines, no step is altered and gesture_legal reports no augmented
    second: the two readings agree on the canon's own realisation."""
    rng = random.Random(20260929)
    for key in ("C", "Am", "G", "Dm"):
        for _ in range(200):
            levels = [0]
            for _ in range(rng.randint(5, 14)):
                levels.append(levels[-1] + rng.choice((-3, -2, -1, 1, 2, 3)))
            opening = rng.choice((1, 5))
            degrees = tuple((opening - 1 + level) % 7 + 1 for level in levels)
            durations = (Fraction(1, 8),) * len(levels)
            midi, _alt = gesture_legal.realise(degrees, tuple(levels), durations, key, (4, 4))
            stepped = any(altered(levels=b - a, semitones=mb - ma)
                          for a, b, ma, mb in zip(levels, levels[1:], midi, midi[1:]) if abs(b - a) == 1)
            faults = legality_faults(degrees, tuple(levels), durations, key, (4, 4))
            assert not stepped and FAULT_AUGMENTED_SECOND not in faults


def check_a_leap_read_by_its_letters_is_altered_off_its_unaltered_sizes() -> None:
    """MUST-REJECT: by letters mod 7 within an octave -- agreeing letters are a unison or an octave, unaltered
    only at 0 and 12 semitones (an augmented unison, a diminished octave refused); the tritone refused both ways;
    a perfect fifth, a minor third and a major seventh admitted (the entry seam law reads leaps this way)."""
    assert not altered_by_letters(steps=0, semitones=12) and not altered_by_letters(steps=0, semitones=0)
    assert altered_by_letters(steps=0, semitones=1) and altered_by_letters(steps=0, semitones=11)
    assert altered_by_letters(steps=3, semitones=6) and altered_by_letters(steps=4, semitones=6)
    assert not altered_by_letters(steps=4, semitones=7) and not altered_by_letters(steps=2, semitones=3)
    assert not altered_by_letters(steps=6, semitones=11)
