"""Tests for the temperament falsifier (publisher.temperament_measure, finding #0366).

A measurement is only evidence if it can lose. Each check synthesises a recording whose tuning
is KNOWN by construction and asserts the measurement reads it back -- including the must-reject
case, where a signal built in equal temperament must NOT be read as the declared temperament,
and a reference pitch other than 415 must be found rather than assumed.
"""
from pathlib import Path

import mido
import numpy as np
import pytest

from publisher.temperament import Temperament, load_temperament
from publisher.temperament_measure import measure_render, sounding_notes

_RATE: int = 44100
_NOTE_S: float = 0.45
_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
# The seven pitch classes of C major across two octaves; the melody plays the run eight times.
_PITCHES: tuple[int, ...] = (60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83)


def _werckmeister() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C", bend_range_cents=200.0)


def _separation(offsets: tuple[float, ...]) -> float:
    """How far this melody's pitch classes sit from equal temperament once the best common
    shift is removed: the residual a reading of the WRONG hypothesis must show. Derived from
    the temperament, not guessed -- for Werckmeister on the C-major set it is 3.97 cents."""
    values = np.array([offsets[pc] for pc in sorted({p % 12 for p in _PITCHES})])
    return float(np.sqrt(np.mean((values - values.mean()) ** 2)))


def _recording(*, offsets: tuple[float, ...], a4_hz: float) -> tuple[np.ndarray, list]:
    """A decaying-sine performance of the test melody at *a4_hz*, each note moved by its
    pitch class's offset. Returns the signal and its (onset seconds, note) list."""
    notes = [(i * _NOTE_S, _PITCHES[i % len(_PITCHES)]) for i in range(8 * len(_PITCHES))]
    signal = np.zeros(int((len(notes) + 1) * _NOTE_S * _RATE))
    t = np.arange(int(_NOTE_S * _RATE)) / _RATE
    for onset, note in notes:
        hz = a4_hz * 2.0 ** ((note - 69) / 12.0 + offsets[note % 12] / 1200.0)
        start = int(onset * _RATE)
        signal[start:start + len(t)] += np.exp(-3.0 * t) * np.sin(2 * np.pi * hz * t)
    return signal, notes


def check_a_werckmeister_recording_reads_werckmeister() -> None:
    offsets = _werckmeister().offsets_cents
    signal, notes = _recording(offsets=offsets, a4_hz=415.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert _separation(offsets) > 1.0   # the two hypotheses are distinguishable on this melody
    assert reading.is_tempered
    assert reading.rms_vs_temperament < 0.1
    assert reading.rms_vs_equal == pytest.approx(_separation(offsets), abs=0.1)
    assert reading.a4_hz == pytest.approx(415.0, abs=0.5)


def check_an_equal_tempered_recording_is_not_read_as_tempered() -> None:
    """FALSIFIABLE: the case that went unnoticed for six weeks must read EQUAL."""
    signal, notes = _recording(offsets=(0.0,) * 12, a4_hz=415.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert not reading.is_tempered
    assert reading.rms_vs_equal < 0.1
    assert reading.rms_vs_temperament == pytest.approx(
        _separation(_werckmeister().offsets_cents), abs=0.1)


def check_the_reference_pitch_is_found_not_assumed() -> None:
    signal, notes = _recording(offsets=_werckmeister().offsets_cents, a4_hz=440.0)
    reading = measure_render(signal=signal, rate=_RATE, notes=notes, temperament=_werckmeister())
    assert reading.is_tempered
    assert reading.a4_hz == pytest.approx(440.0, abs=0.5)


def check_silence_is_refused() -> None:
    """FALSIFIABLE: a silent render has no pitch to read and must not produce a verdict."""
    _signal, notes = _recording(offsets=(0.0,) * 12, a4_hz=415.0)
    silence = np.zeros(int((len(notes) + 1) * _NOTE_S * _RATE))
    with pytest.raises(AssertionError, match="silent"):
        measure_render(signal=silence, rate=_RATE, notes=notes, temperament=_werckmeister())


def check_sounding_notes_follow_the_tempo_map() -> None:
    """FALSIFIABLE: at 60 bpm a beat is one second, so a note 480 ticks in starts at 1.0 s --
    read at mido's default 120 bpm it would start at 0.5 s. A velocity-0 note_on is a release,
    not a note."""
    mid = mido.MidiFile(type=1, ticks_per_beat=480)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=1_000_000)]))
    mid.tracks.append(mido.MidiTrack([
        mido.Message("note_on", note=60, velocity=80, time=0),
        mido.Message("note_on", note=60, velocity=0, time=480),
        mido.Message("note_on", note=67, velocity=80, time=0),
        mido.Message("note_off", note=67, velocity=0, time=480),
    ]))
    assert sounding_notes(mid) == [(0.0, 60), (1.0, 67)]


def check_a_truncated_recording_is_refused() -> None:
    _signal, notes = _recording(offsets=(0.0,) * 12, a4_hz=415.0)
    with pytest.raises(AssertionError, match="truncated"):
        measure_render(signal=np.zeros(1000), rate=_RATE, notes=notes, temperament=_werckmeister())
