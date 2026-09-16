"""Reading a consort's temperament probe back from its two renders (#0412).

Render-edge IO (A008): the two FLACs are opened by the caller and read here key by key -- a
consort's probe runs to hours, so no render is ever held whole. For each band of each voice this
returns the fit a certificate is judged on (``publisher.temperament_certificate``): per key, the
mean shift of the declared render over the equal one across the key's passes and its standard
error; across the band's 12 keys, the through-origin slope of those means on the declared
offsets, its standard error, and how far the means sit from that line. A full-size bend is slope
1; a bend that never arrives is 0; a patch whose wheel spans half what the render assumes is 0.5.

The reference pitch is read from the declared render alone, per voice, with the per-piece
measurement (``publisher.recording_pitch``): the differential cannot see it, because both renders
share it.
"""
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import soundfile as sf

from publisher.probe_shift import spectral_shifts
from publisher.recording_pitch import WINDOW_SAMPLES, a4_frequency, window_pitches
from publisher.temperament import Temperament
from publisher.temperament_probe import SETTLE_SECONDS, ProbeNote

_CHUNK: int = 32                  # windows per FFT batch
_REFERENCE_PASSES: int = 4        # passes per key the reference is read from
_A4_MIDI: int = 69
_SEMITONES: int = 12


@dataclass(frozen=True)
class BandReading:
    """One band of one voice: its lowest key, the slope of the declared-minus-equal shift on
    the declared offsets with its standard error, the RMS distance of the per-key means from
    that line, and how many note pairs were read."""
    low: int
    slope: float
    slope_se: float
    fit_rms_cents: float
    pairs: int


def _window(recording: sf.SoundFile, note: ProbeNote) -> np.ndarray:
    """One note's mono window, opening ``SETTLE_SECONDS`` after its onset, read on its own."""
    start: int = round((note.onset_seconds + SETTLE_SECONDS) * recording.samplerate)
    assert start + WINDOW_SAMPLES <= recording.frames, (
        f"{recording.name} ends at {recording.frames / recording.samplerate:.1f} s, before the "
        f"probe note at {note.onset_seconds:.1f} s has been read: the render is truncated or is "
        f"not this probe")
    recording.seek(start)
    return recording.read(WINDOW_SAMPLES, dtype="float64", always_2d=True).mean(axis=1)


def _windows(recording: sf.SoundFile, notes: Sequence[ProbeNote]) -> np.ndarray:
    return np.stack([_window(recording, n) for n in notes])


def _key_shifts(declared: sf.SoundFile, equal: sf.SoundFile, notes: Sequence[ProbeNote],
                reference_hz: float) -> np.ndarray:
    """The declared-minus-equal shift of every pass of one key, in cents."""
    moved, fixed = _windows(declared, notes), _windows(equal, notes)
    fundamentals: np.ndarray = np.array(
        [reference_hz * 2.0 ** ((n.key - _A4_MIDI) / _SEMITONES) for n in notes])
    shifts: np.ndarray = np.concatenate([
        spectral_shifts(moved=moved[i:i + _CHUNK], fixed=fixed[i:i + _CHUNK],
                        rate=declared.samplerate, fundamentals_hz=fundamentals[i:i + _CHUNK])
        for i in range(0, len(notes), _CHUNK)])
    unread: int = int(np.isnan(shifts).sum())
    assert unread == 0, (
        f"voice {notes[0].voice + 1}, key {notes[0].key}: {unread} of {len(notes)} probe notes "
        f"could not be read -- silent in a render, or moved further than a declared bend can "
        f"(a wheel spanning far more than reaper.yaml's bend_range_cents). Listen to the renders.")
    return shifts


def band_reading(*, declared: sf.SoundFile, equal: sf.SoundFile, notes: Sequence[ProbeNote],
                 temperament: Temperament, reference_hz: float) -> BandReading:
    """The fit of one band: *notes* are that band's probe notes, every key and pass."""
    keys: list[int] = sorted({n.key for n in notes})
    assert len(keys) == _SEMITONES, f"a band holds 12 keys, got {keys}"
    shifts: list[np.ndarray] = [
        _key_shifts(declared, equal, [n for n in notes if n.key == key], reference_hz)
        for key in keys]
    means: np.ndarray = np.array([s.mean() for s in shifts])
    errors: np.ndarray = np.array([s.std(ddof=1) / np.sqrt(len(s)) for s in shifts])
    offsets: np.ndarray = np.array([temperament.offsets_cents[k % _SEMITONES] for k in keys])
    leverage: float = float((offsets ** 2).sum())
    assert leverage > 0, "the declared temperament bends nothing, so there is no bend to certify"
    slope: float = float((offsets * means).sum() / leverage)
    return BandReading(
        low=keys[0], slope=slope,
        slope_se=float(np.sqrt((offsets ** 2 * errors ** 2).sum()) / leverage),
        fit_rms_cents=float(np.sqrt(np.mean((means - slope * offsets) ** 2))),
        pairs=sum(len(s) for s in shifts))


def voice_a4_hz(*, declared: sf.SoundFile, notes: Sequence[ProbeNote],
                temperament: Temperament) -> float:
    """The A4 one voice's declared render sounds, anchored on A as the temperament is: the
    reference the per-piece measurement finds, moved by the mean of each pitch class's median
    less its declared offset. *notes* are all that voice's probe notes."""
    read: list[ProbeNote] = [n for n in notes if 1 <= n.pass_index <= _REFERENCE_PASSES]
    pitches = window_pitches(windows=_windows(declared, read), rate=declared.samplerate,
                             notes=[n.key for n in read], label=f"voice {notes[0].voice + 1}")
    assert len(pitches.by_pitch_class) == _SEMITONES, (
        f"voice {notes[0].voice + 1}: only pitch classes {sorted(pitches.by_pitch_class)} sound "
        f"a readable fundamental in the declared render; the probe plays all 12")
    shift: float = float(np.mean([np.median(cents) - temperament.offsets_cents[pc]
                                  for pc, cents in pitches.by_pitch_class.items()]))
    return a4_frequency(pitches.reference_cents + shift)
