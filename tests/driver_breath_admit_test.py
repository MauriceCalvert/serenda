"""The wind breaths' admission (driver_breath_admit, plan_execute.md S7.3.3): a breath that adds a checker ERROR is
refused. The must-reject fixture is sinfonia D/1016 bar 7: two flutes strike G4 against F#4, each stepping on (A4,
E4); with the first flute already breathed, the second's breath leaves NEITHER resolving -- an
``unresolved_struck_second``. The must-pass: the same breath where the other flute still steps on."""
from fractions import Fraction as F

from common.domain import Note
from common.testing.scoring_builders import a_consort_scoring
from driver_breath_admit import breath_admits
from playability.breath import _release_early


def _line(voice: int, *pitches: int, first: F = F(1, 8)) -> list[Note]:
    out: list[Note] = [Note(pitch=pitches[0], onset=F(0), duration=first, voice=voice, degree=1)]
    for k, p in enumerate(pitches[1:], start=1):
        out.append(Note(pitch=p, onset=F(k, 8), duration=F(1, 8), voice=voice, degree=1))
    return out


def _admits():
    return breath_admits(scoring=a_consort_scoring(consort="flute_pair_cello"), metre=(4, 4), spans=[], retrieved=())


def check_a_breath_that_leaves_a_struck_second_unresolved_is_refused() -> None:
    upper = _line(0, 67, 69, 71, first=F(1, 16))         # G4 already breathed: a rest before A4
    lower = _line(1, 66, 64, 62)                          # F#4 steps on to E4
    stream = upper + lower
    assert not _admits()(stream, lower[0], _release_early(lower[0]))


def check_a_breath_the_other_voice_still_resolves_is_admitted() -> None:
    upper = _line(0, 67, 69, 71)                          # G4 steps on to A4
    lower = _line(1, 66, 64, 62)
    assert _admits()(upper + lower, lower[0], _release_early(lower[0]))
