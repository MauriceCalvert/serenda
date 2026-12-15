# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The pair answers at the brief's interval (counterpoint.answer_interval, subject_source_answer; ruling 2026-12-15).

Must-reject: before the binding, an invention declaring `answer_interval: 8` played the library row's derived answer
at the fifth -- publish 025's bar 2 answered in C, sounding B natural before any B flat. On that very subject
(CD25WB6L, the re-solved CCOCNDXG), at the octave the played answer is the subject itself, of kind "octave", its
second entry re-judged, and keyed in the home key; at the fifth the pair is the row's own, untouched, keyed in the
dominant. An interval the genre model does not hold is refused.
"""
import dataclasses

import pytest

from common.testing.dto_builders import a_brief
from counterpoint.answer_interval import answered_at
from subject_generator.subject_dcp_flat_library import flat_subject
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_source_answer import answer_key, played_pair

_FRAME_DIR: str = "4-4_1bar_bar_3v"


def _row() -> tuple[dict, dict]:
    found = flat_subject("CD25WB6L", _FRAME_DIR)
    assert found is not None, "the re-solved publish 025 subject is in the committed catalogue"
    _name, frame, row = found
    return row, frame


def check_the_fifth_plays_the_rows_derived_answer() -> None:
    row, frame = _row()
    derived = pair_from_survivor(row, frame)[0]
    assert derived.answer_type in ("real", "tonal") and derived.answer_degrees != derived.subject_degrees, (
        "the fixture must answer at the fifth when derived, else the octave binding proves nothing")
    assert played_pair(row, frame, brief=a_brief(answer_interval=5)) == derived


def check_the_octave_plays_the_subject_itself() -> None:
    row, frame = _row()
    played = played_pair(row, frame, brief=a_brief(answer_interval=8))
    assert played.answer_type == "octave"
    assert played.answer_degrees == played.subject_degrees
    assert played.answer_durations == played.subject_durations
    assert played.answer_alteration == played.subject_alteration
    derived = pair_from_survivor(row, frame)[0]
    assert dataclasses.replace(played, answer_degrees=derived.answer_degrees, answer_durations=derived.answer_durations,
                               answer_type=derived.answer_type, answer_alteration=derived.answer_alteration,
                               answer_clean=derived.answer_clean) == derived, "only the answer moved"


def check_the_answer_key_follows_the_interval() -> None:
    assert answer_key(a_brief(home_key="F", answer_interval=8)) == "F"
    assert answer_key(a_brief(home_key="F", answer_interval=5)) == "C"


def check_an_interval_outside_the_model_is_refused() -> None:
    row, frame = _row()
    with pytest.raises(AssertionError):
        answered_at(pair_from_survivor(row, frame)[0], answer_interval=4)
