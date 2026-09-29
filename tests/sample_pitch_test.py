"""Checks for measuring what a sample sounds (`publisher.sample_pitch`) against the key its
file name gives it (`publisher.sample_note_name`).

A sample whose name and sound disagree is silent trouble -- mapped as named, it plays a
semitone wrong, and the error only ever surfaces as an out-of-tune render -- so both halves
ship the input they must refuse: a name that is not one note, and a sound a semitone off."""
import numpy as np
import pytest

from publisher.sample_note_name import midi_of
from publisher.sample_pitch import pitch_cents

_RATE: int = 22050


def _note(hz: float, seconds: float, partials: int = 5) -> np.ndarray:
    """A harmonic tone with a fast attack, like a bowed note."""
    t: np.ndarray = np.arange(int(seconds * _RATE)) / _RATE
    wave: np.ndarray = sum(np.sin(2 * np.pi * hz * h * t) / h for h in range(1, partials + 1))
    return (wave / partials).astype(np.float32)


def check_note_names_read_as_midi_keys() -> None:
    assert midi_of("C2") == 36 and midi_of("A3") == 57 and midi_of("C4") == 60
    assert midi_of("Ab4") == 68 and midi_of("Gb3") == 54 and midi_of("A#2") == 46


def check_a_name_that_is_not_one_note_is_refused() -> None:
    # FALSIFIABLE: the name is what the measured pitch is checked against, so a name that is
    # not exactly one note -- no octave, a letter outside A-G, two notes, off the MIDI range
    # -- is a file this reader does not understand, never a guess.
    for bad in ("C", "H2", "C2B2", "G#9"):
        with pytest.raises(AssertionError):
            midi_of(bad)


def check_pitch_is_measured_without_bias() -> None:
    # The bias this pins cost a whole build: the window each partial is read through makes
    # the best score a PLATEAU, and taking either end of it put every note 40 cents sharp.
    for cents in (-30.0, 0.0, 25.0):
        tone: np.ndarray = _note(220.0 * 2 ** (cents / 1200.0), 2.6)
        found: float = pitch_cents(tone, _RATE, 220.0)
        assert abs(found - cents) <= 6.0, f"{cents:+.0f} cents read as {found:+.0f}"


def check_a_sample_a_semitone_off_is_seen_as_such() -> None:
    # The check that catches a sample that is not the note its name says: it reads as a
    # semitone away, not as a small intonation.
    tone: np.ndarray = _note(233.08, 2.6)   # A#3 where A3 is expected
    assert pitch_cents(tone, _RATE, 220.0) > 80.0
