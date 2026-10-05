"""The pure classifiers behind `tools/fortspinnung/episode_texture_reads.py` (design_fortspinnung.md S8.5.7, S8.5.2):
the either-or recall class, the answer's interval class and direction, and the silence counted back from an entry.
Each admits its case and refuses its neighbour; no corpus is read."""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.device.extract_subject_openings import OpeningNote
from tools.fortspinnung.episode_texture_reads import direction, interval_class, recall_class, silent_beats_before

_BEAT = Fraction(1, 4)


def _note(onset: Fraction, length: Fraction) -> OpeningNote:
    return OpeningNote(onset=onset, end=onset + length, midi=60, pos=35, value=length)


def check_recall_class_admits_a_half_recalled_episode_as_a_return() -> None:
    assert recall_class(0.5) == "return"


def check_recall_class_refuses_just_under_half_as_a_return() -> None:
    assert recall_class(0.49) == "partial"


def check_recall_class_admits_a_tenth_as_new_and_refuses_more() -> None:
    assert recall_class(0.1) == "new"
    assert recall_class(0.11) == "partial"


def check_recall_class_refuses_a_share_outside_the_unit_interval() -> None:
    with pytest.raises(AssertionError):
        recall_class(1.2)


def check_interval_class_folds_a_fifth_below_into_the_fourth_fifth_class() -> None:
    assert interval_class(-3) == "4th/5th"
    assert interval_class(4) == "4th/5th"


def check_interval_class_refuses_a_third_as_a_fourth_fifth() -> None:
    assert interval_class(2) == "3rd/6th"
    assert interval_class(-7) == "unison/octave"


def check_direction_reads_the_answer_against_its_figure() -> None:
    assert direction(3) == "above"
    assert direction(-1) == "below"
    assert direction(0) == "same"


def check_silent_beats_before_counts_the_resting_beats_up_to_the_entry() -> None:
    line = (_note(Fraction(0), 2 * _BEAT),)            # sounds beats 1-2 of a 4-beat episode, rests beats 3-4
    assert silent_beats_before(line, Fraction(0), 4 * _BEAT, _BEAT) == 2


def check_silent_beats_before_refuses_a_part_sounding_into_the_entry() -> None:
    line = (_note(Fraction(0), _BEAT), _note(3 * _BEAT, _BEAT))   # rests beats 2-3, plays the last beat
    assert silent_beats_before(line, Fraction(0), 4 * _BEAT, _BEAT) == 0
