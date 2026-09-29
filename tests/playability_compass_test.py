"""#0074 -- the per-voice compass clamp.

`Scoring.voice_compass()` gates each voice on the instrument actually
scored to it, instead of one piece-wide union band over all voices. The
falsifiable fixture is the consort-collapse hole: a bass-register pitch
on a soprano voice -- legal in the union, illegal in the soprano's own
compass -- must become a `range` fault. A keyboard's two hands share one
body, so the union survives there (hand redistribution is not a fault).
"""

from fractions import Fraction

from common.domain import Note
# Aliased so pytest (python_functions = check_*) does not collect the
# imported function as a test.
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
run_check = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from common.testing.scoring_builders import a_keyboard_scoring, a_lines_scoring


def _note(pitch: int, voice: int, onset_eighths: int = 0) -> Note:
    return Note(
        pitch=pitch,
        onset=Fraction(onset_eighths, 8),
        duration=Fraction(1, 8),
        voice=voice,
        degree=1,
    )


def check_consort_voice_compass_is_per_instrument_not_union() -> None:
    # Soprano recorder [72, 95], bass recorder [53, 76]. The old driver
    # gave EVERY voice the union [53, 95]; the per-voice clamp gives each
    # voice its own instrument's range.
    scoring = a_lines_scoring(stems=("recorder_soprano", "recorder_bass"))
    compass = scoring.voice_compass()
    assert compass[0] == (72, 95), compass
    assert compass[1] == (53, 76), compass


def check_consort_soprano_handed_a_bass_pitch_faults() -> None:
    # The hole: pitch 55 is legal in the bass compass (53-76) but a fifth
    # below the soprano's floor (72). Assigned to the soprano voice it must
    # fault under the per-voice clamp...
    scoring = a_lines_scoring(stems=("recorder_soprano", "recorder_bass"))
    compass = scoring.voice_compass()
    notes = [
        _note(pitch=55, voice=0, onset_eighths=0),  # soprano, bass-register
        _note(pitch=84, voice=0, onset_eighths=1),  # soprano, legal
        _note(pitch=60, voice=1, onset_eighths=0),  # bass, legal
    ]
    faults = run_check(notes=notes, metre=(4, 4), voice_ranges=compass)
    assert any(
        f.kind == "range" and 0 in f.voices for f in faults
    ), faults

    # ...and is FALSIFIABLE: under the old piece-wide union band the same
    # note is silent. If voice_compass ever regresses to a union this stops
    # discriminating, so pin that the union genuinely passes it.
    union = (
        min(lo for lo, _ in compass.values()),
        max(hi for _, hi in compass.values()),
    )
    union_ranges = {v: union for v in compass}
    union_faults = run_check(
        notes=notes, metre=(4, 4), voice_ranges=union_ranges,
    )
    assert not any(
        f.kind == "range" and 0 in f.voices for f in union_faults
    ), union_faults


def check_keyboard_hands_share_one_body_so_union_survives() -> None:
    # The two hands of one harpsichord share a body, so both voices clamp
    # to the same union compass -- a right-hand line dipping into left-hand
    # register is keyboard writing (S001), not a fault.
    scoring = a_keyboard_scoring()
    compass = scoring.voice_compass()
    assert compass[0] == compass[1], compass
    low, high = compass[0]
    # A right-hand (voice 0) note well down in the left hand's territory
    # stays clean; a note below the whole keyboard faults.
    notes = [
        _note(pitch=low + 5, voice=0),   # RH dipping low -- keyboard writing
        _note(pitch=low - 1, voice=1),   # below the keyboard -- a real fault
    ]
    faults = run_check(notes=notes, metre=(4, 4), voice_ranges=compass)
    assert not any(
        f.kind == "range" and 0 in f.voices for f in faults
    ), faults
    assert any(
        f.kind == "range" and 1 in f.voices for f in faults
    ), faults
