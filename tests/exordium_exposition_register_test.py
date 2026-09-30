"""#0464: the exposition's register is ONE decision.

Invention Em/1105 refused in its exposition: the first voice took its in-band octave on its own
(subject E4-E5), the answer a key-octave under it (B3-B4, holding its top B4 over beat 4), and the
counter-subject, which descends onto B at that beat, then had no octave above the answer inside the
harpsichord -- B4-G5 meets the held B4, B5-G6 leaves the compass. The fixtures are that exposition's
own lines. Seated as one decision, the subject keeps its treble octave and the answer takes Bach's
lower seat, an octave and a fourth under it, so the counter-subject clears it near where the subject
ended. Lowering the whole exposition instead seated a tenor subject and a tenth leap into the
counter-subject (blind Bob).

Falsifiable: the first check proves the old per-voice choice (the in-band octave alone) refuses, so
the second passes only because the register is chosen for the whole exposition.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import ExordiumEvent, Scoring
from common.testing.scoring_builders import a_keyboard_scoring
from exordium.exordium_octave import (
    _exposition_octaves,
    shared_body_frame,
)
from exordium.exordium_span import _seat_at_octave, seat_exposition
from exordium.exordium_span_register import shares_body

_KEY: str = "Em"
_END: Fraction = Fraction(2)
_DEFAULT_OCTAVE: int = 4
_S: Fraction = Fraction(1, 16)
_Q: Fraction = Fraction(1, 4)
_E: Fraction = Fraction(1, 8)
_LEVELS: list[int] = [0, 2, 0, 4, 0, 0, 2, 4, 7]
_DURATIONS: list[Fraction] = [_S, _S, _S, _S, _S, _Q, _E, _S, _Q]

_SUBJECT: ExordiumEvent = ExordiumEvent(
    voice=0, material="subject", onset=Fraction(0),
    degrees=[1, 3, 1, 5, 1, 1, 3, 5, 1], durations=_DURATIONS, pitch_levels=_LEVELS)
_ANSWER: ExordiumEvent = ExordiumEvent(
    voice=1, material="answer", onset=Fraction(1),
    degrees=[5, 7, 5, 2, 5, 5, 7, 2, 5], durations=_DURATIONS, pitch_levels=_LEVELS)
_COUNTER: ExordiumEvent = ExordiumEvent(
    voice=0, material="counter_subject_with_answer", onset=Fraction(1),
    degrees=[3, 2, 1, 7, 6, 5, 7], durations=[_Q, _Q, _Q, _S, _S, _S, _S],
    pitch_levels=[0, -1, -2, -3, -4, -5, -3])
_EXPOSITION: list[ExordiumEvent] = [_SUBJECT, _ANSWER, _COUNTER]


def _scoring() -> Scoring:
    return a_keyboard_scoring(voice_count=2)


def _band_octave() -> int:
    """The octave the first voice took on its own: its band's nearest (the shared-body frame)."""
    floor, ceiling = shared_body_frame()
    return _exposition_octaves(
        degrees=_SUBJECT.degrees, pitch_levels=_SUBJECT.pitch_levels, home_key=_KEY,
        default_octave=_DEFAULT_OCTAVE, floor=floor, ceiling=ceiling,
        compass=_scoring().voice_compass()[0], alteration=None,
    )[0]


def check_the_first_voices_own_octave_leaves_no_seat() -> None:
    """Precondition with teeth: at the subject's in-band octave the counter-subject cannot seat."""
    assert _band_octave() == _DEFAULT_OCTAVE
    refusal = _seat_at_octave(
        sounding=_EXPOSITION, first_octave=_band_octave(), stack_drop=0, key=_KEY,
        shares=shares_body(scoring=_scoring()), exposition_end=_END, scoring=_scoring())
    assert isinstance(refusal, str) and "counter_subject_with_answer" in refusal, refusal


def check_the_exposition_seats_as_one_register() -> None:
    """Seated as one decision, the subject keeps its band octave, the answer takes Bach's seat an
    octave and a fourth under it, and the counter-subject stays above every answer note it sounds
    against."""
    raw = seat_exposition(
        sounding=_EXPOSITION, key=_KEY, default_octave=_DEFAULT_OCTAVE, exposition_end=_END,
        scoring=_scoring())
    alone = _seat_at_octave(
        sounding=[_SUBJECT], first_octave=_band_octave(), stack_drop=0, key=_KEY,
        shares=shares_body(scoring=_scoring()), exposition_end=_END, scoring=_scoring())
    assert not isinstance(alone, str), alone
    subject_head: int = raw[0][0][3]
    assert subject_head == alone[0][0][3], "the subject left its band octave"
    answer: list[tuple[Fraction, Fraction, int, int]] = raw[1]
    assert subject_head - answer[0][3] == 17, (
        f"the answer is not an octave and a fourth under the subject: {subject_head} vs {answer[0][3]}")
    counter = [n for n in raw[0] if n[0] >= _COUNTER.onset]
    for on, dur, _, pitch in counter:
        under = [a[3] for a in answer if a[0] < on + dur and on < a[0] + a[1]]
        assert all(pitch > a for a in under), f"counter-subject {pitch} at {on} meets or crosses {under}"
    lo, hi = _scoring().voice_compass()[0]
    assert all(lo <= n[3] <= hi for v in raw for n in raw[v]), "a note left the compass"


def check_a_seated_exposition_keeps_its_first_octave() -> None:
    """A piece whose own octave already seats is unchanged: without the counter-subject the subject
    opens at its band octave."""
    raw = seat_exposition(
        sounding=[_SUBJECT, _ANSWER], key=_KEY, default_octave=_DEFAULT_OCTAVE, exposition_end=_END,
        scoring=_scoring())
    alone = _seat_at_octave(
        sounding=[_SUBJECT], first_octave=_band_octave(), stack_drop=0, key=_KEY,
        shares=shares_body(scoring=_scoring()), exposition_end=_END, scoring=_scoring())
    assert not isinstance(alone, str), alone
    assert raw[0][0][3] == alone[0][0][3]
