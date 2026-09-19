"""Falsifiable checks for the two subject-length instruments (`analysis.form.subject_span`).

The four SKIP tests are the population's definition, so each has a fixture that must fire
it: an accompanied opening states no subject length, and a number invented for one would
enter the `bars:` map `brief_resolver_subject_length` draws from. The answer instrument's
one guard is the overlap: an answer beginning inside the head states no length either.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.form.subject_span import (SKIP_REASONS, SubjectSpan, answer_span, subject_span)

_ORDINALS: dict[str, int] = {"a": 1, "b": 2}


def _run(start: Fraction, count: int, *, step: Fraction = Fraction(1, 8),
         midi: int = 60) -> list[tuple[Fraction, Fraction, int]]:
    """A voice sounding `count` quavers from `start`, so it is never silent inside them."""
    return [(start + step * n, step, midi + n % 5) for n in range(count)]


def check_a_clean_imitative_opening_measures_its_subject() -> None:
    """Voice A runs a bar of quavers, voice B enters after it: L is one whole note."""
    span = subject_span(voices={"a": _run(Fraction(0), 16), "b": _run(Fraction(1), 8)},
                        metre=(4, 4), ordinal_of=_ORDINALS)
    assert isinstance(span, SubjectSpan)
    assert span.whole_notes == Fraction(1)
    assert span.bars_own_metre == Fraction(1)
    assert span.frame_bars_4_4 == 1


def check_a_subject_longer_than_a_whole_note_needs_two_frame_bars() -> None:
    span = subject_span(voices={"a": _run(Fraction(0), 24), "b": _run(Fraction(3, 2), 8)},
                        metre=(4, 4), ordinal_of=_ORDINALS)
    assert isinstance(span, SubjectSpan) and span.frame_bars_4_4 == 2


def check_one_voice_states_no_length() -> None:
    assert subject_span(voices={"a": _run(Fraction(0), 8)}, metre=(4, 4),
                        ordinal_of={"a": 1}) == "one_voice"


def check_an_accompanied_opening_is_short_not_measured() -> None:
    """Both hands from the downbeat: the gap is under one beat."""
    assert subject_span(voices={"a": _run(Fraction(0), 16), "b": _run(Fraction(1, 8), 16)},
                        metre=(4, 4), ordinal_of=_ORDINALS) == "short"


def check_a_solo_handover_is_a_silent() -> None:
    """Voice A stops when voice B starts: there is no counterpoint under the entry."""
    assert subject_span(voices={"a": _run(Fraction(0), 8), "b": _run(Fraction(1), 16)},
                        metre=(4, 4), ordinal_of=_ORDINALS) == "a_silent"


def check_too_few_attacks_under_the_entry_is_thin_cs() -> None:
    """Voice A holds one long note under the answer: sounding, but not a line."""
    voices = {"a": _run(Fraction(0), 8) + [(Fraction(1), Fraction(1), 72)],
              "b": _run(Fraction(1), 16)}
    assert subject_span(voices=voices, metre=(4, 4), ordinal_of=_ORDINALS) == "thin_cs"


def check_every_skip_reason_is_in_the_closed_set() -> None:
    for voices in ({"a": _run(Fraction(0), 8)},
                   {"a": _run(Fraction(0), 16), "b": _run(Fraction(1, 8), 16)},
                   {"a": _run(Fraction(0), 8), "b": _run(Fraction(1), 16)}):
        got = subject_span(voices=voices, metre=(4, 4),
                           ordinal_of={"a": 1, "b": 2})
        assert not isinstance(got, str) or got in SKIP_REASONS


def check_a_tie_on_first_attack_is_broken_by_the_actuator_ordinal() -> None:
    voices = {"b": _run(Fraction(0), 16, midi=70), "a": _run(Fraction(0), 16)}
    assert subject_span(voices=voices, metre=(4, 4), ordinal_of=_ORDINALS) == "short"


def check_unsorted_rows_and_a_numerator_of_one_are_refused() -> None:
    with pytest.raises(AssertionError):
        subject_span(voices={"a": list(reversed(_run(Fraction(0), 8))),
                             "b": _run(Fraction(1), 8)},
                     metre=(4, 4), ordinal_of=_ORDINALS)
    with pytest.raises(AssertionError):
        subject_span(voices={"a": _run(Fraction(0), 8), "b": _run(Fraction(1), 8)},
                     metre=(1, 4), ordinal_of=_ORDINALS)


def check_the_answer_instrument_states_the_head_to_answer_distance() -> None:
    """BWV 802 as the corpus states it: head at 0, answer at 4.5 -- six bars of 3/4."""
    span = answer_span(head=(Fraction(0), Fraction(5, 16)),
                       answer_off_lo=Fraction(9, 2), metre=(3, 4))
    assert span.whole_notes == Fraction(9, 2)
    assert span.bars_own_metre == Fraction(6)
    assert not span.overlaps_head


def check_an_answer_inside_the_head_is_flagged_and_states_no_length() -> None:
    span = answer_span(head=(Fraction(0), Fraction(5, 8)),
                       answer_off_lo=Fraction(3, 8), metre=(4, 4))
    assert span.overlaps_head


def check_the_answer_instrument_refuses_an_empty_head_or_a_numerator_of_one() -> None:
    with pytest.raises(AssertionError):
        answer_span(head=(Fraction(1), Fraction(1)), answer_off_lo=Fraction(2), metre=(4, 4))
    with pytest.raises(AssertionError):
        answer_span(head=(Fraction(0), Fraction(1, 4)), answer_off_lo=Fraction(1),
                    metre=(1, 8))
