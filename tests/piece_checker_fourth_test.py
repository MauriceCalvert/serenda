"""The chord-context fourth (R2.6(a), #0100, design S8 sec 4.3).

A perfect fourth is dissonant between a BARE pair, but consonant when it is the upper two
notes of a first-inversion (6/3) triad -- some other voice a third below its lower member.
Must-reject boundaries: a 6/3 ACCEPTS the fourth; a bare two-voice fourth and a 6/4 chord
(a fifth below the lower member, not a third) STAY flagged. The masked-resolution detector
reads the same rule, so a 6/3 fourth that leaps is not a phantom cross-voice resolution.
"""
from fractions import Fraction

from common.domain import Note
from checker.piece_checker_dissonance import _check_strong_beat_dissonance
from checker.piece_checker_proximity import _check_masked_resolutions

_M: tuple[int, int] = (4, 4)


def _n(pitch: int, voice: int, *, onset: Fraction = Fraction(0), dur: Fraction = Fraction(1, 2)) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def check_six_three_fourth_is_consonant() -> None:
    """C4 over G3 is a fourth, but E3 sounds a third below G3 -- a 6/3 triad, so the fourth
    is spared. Every other pair is a plain consonance, so the sonority carries no fault."""
    by_voice = {0: [_n(60, 0)], 1: [_n(55, 1)], 2: [_n(52, 2)]}
    faults = _check_strong_beat_dissonance(by_voice=by_voice, metre=_M)
    assert faults == [], faults


def check_bare_two_voice_fourth_is_flagged() -> None:
    """A bare C4/G3 fourth with no third below it stays an unprepared dissonance -- the
    two-voice checker is unchanged by the chord-context relaxation."""
    by_voice = {0: [_n(60, 0)], 1: [_n(55, 1)]}
    faults = _check_strong_beat_dissonance(by_voice=by_voice, metre=_M)
    assert any(f.kind == "unprepared_dissonance" for f in faults), faults


def check_six_four_fourth_is_flagged() -> None:
    """C4/G3 over C3 -- a FIFTH below G3, not a third (a 6/4, not a 6/3) -- keeps the fourth
    dissonant: the relaxation fires only for a third below the lower member."""
    by_voice = {0: [_n(60, 0)], 1: [_n(55, 1)], 2: [_n(48, 2)]}
    faults = _check_strong_beat_dissonance(by_voice=by_voice, metre=_M)
    assert any(
        f.kind == "unprepared_dissonance" and set(f.voices) == {0, 1} for f in faults
    ), faults


def check_six_three_fourth_does_not_mask_a_leap() -> None:
    """C4 (a chord-supported fourth over G3, third E3 below) leaps up to G4. Because the
    fourth is consonant in the 6/3, C4 is not a dissonance the ear resolves away, so its leap
    is not a masked resolution -- the proximity detector honours the same chord context."""
    by_voice = {
        0: [_n(60, 0, onset=Fraction(0), dur=Fraction(1, 4)),
            _n(67, 0, onset=Fraction(1, 4), dur=Fraction(1, 4))],  # C4 then leaps to G4
        1: [_n(55, 1)],   # G3 held
        2: [_n(52, 2)],   # E3 held -- a third below G3
    }
    faults = _check_masked_resolutions(by_voice=by_voice)
    assert not any(f.kind == "masked_resolution" for f in faults), faults
