"""subject_source_exposition_seats: a two-line piece's lines must SEAT on both players in the home key and its dominant.

The fixture line C-F-C-F rises 17 semitones (degrees 1-4-1-4): inside the bass recorder's 23-semitone compass
(F3-E5) as a SPAN, so the span gate admits it in every key. As a SEAT: in G (G-C-G-C) it sits from G3; in D (D-G-D-G)
it starts on D3 (under F3) or D4 (its top G5 over E5) -- no seat. In Bb and F it seats on both recorders.

MUST REJECT: a line with no octave seat in the answer key admitted (the recorder_duo G/1000 class); a seat read off
the span; a consort of other than two players asked.
"""
from types import SimpleNamespace

import pytest

from subject_source_exposition_seats import exposition_seats, seats

_DUO: tuple[str, ...] = ("recorder_alto", "recorder_bass")
_PAIR = SimpleNamespace(subject_degrees=[1, 4, 1, 4], subject_pitch_levels=[0, 3, 7, 10], answer_degrees=[1, 4, 1, 4],
                        cs1_degrees=[3, 2, 1], cs1_pitch_levels=[0, -1, -2])


def check_a_seat_is_not_a_span() -> None:
    assert not seats(midis=[60, 65, 72, 77], compass=(53, 76)), "C4-F5: 17 semitones, yet over E5 at C4 and under F3 at C3"
    assert seats(midis=[55, 60, 67, 72], compass=(53, 76)), "G3-C5 seats"


def check_a_line_with_no_seat_in_the_answer_key_is_refused() -> None:
    reasons = exposition_seats(pair=_PAIR, instruments=_DUO, key="G", answer_key="D")
    assert reasons and all(" in D " in r and "recorder_bass" in r for r in reasons), reasons


def check_a_pair_that_seats_in_both_keys_is_admitted() -> None:
    assert exposition_seats(pair=_PAIR, instruments=_DUO, key="Bb", answer_key="F") == []


def check_only_a_two_player_consort_is_asked() -> None:
    with pytest.raises(AssertionError, match="two-part exposition"):
        exposition_seats(pair=_PAIR, instruments=("recorder_alto",), key="Bb", answer_key="F")
