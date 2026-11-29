"""Where each note of a recording actually sounds, in cents from equal temperament (#0366).

The signal-processing half of the temperament falsifier. Per note: a Hann window just past the
attack, zero-padded, the fundamental's peak located by parabolic interpolation. The reference
pitch is FOUND, not assumed, from the summed spectral energy at every note's fundamental over a
band of candidate offsets.

This module knows nothing of temperaments. It reports where the notes are;
``publisher.temperament_measure`` decides what tuning they are in, and whether the reading is
strong enough to say (#0409). Split out of that module when the per-voice reading took it past
M008's cap, along the seam between measuring a pitch and judging one.
"""
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

# Samples; ~0.37 s at 44.1 kHz resolves ~1-cent peaks. Public: the temperament probe cuts its
# windows to this length, so a probe note and a piece note are read over the same span (#0412).
WINDOW_SAMPLES: int = 16384
_PAD: int = 8                     # zero-padding factor on each FFT
_ATTACK_SKIP_S: float = 0.04      # the window opens past the attack transient
_REFERENCE_SEARCH: tuple[int, int] = (-150, 60)   # candidate offsets from A4 = 440, cents
_FINE_BAND_CENTS: float = 40.0    # per-note peak search half-width about the found reference
_MIN_PROMINENCE: float = 0.05     # a peak below this share of the spectrum's maximum is noise
_A4_HZ: float = 440.0
_A4_MIDI: int = 69
_SEMITONES: int = 12
_OCTAVE_CENTS: float = 1200.0


@dataclass(frozen=True)
class NotePitches:
    """The reference the notes were found around (cents from A4 = 440), and, per pitch class,
    each measured note's cents from equal temperament at that reference."""
    reference_cents: float
    by_pitch_class: dict[int, list[float]]


def _equal_hz(note: int, offset_cents: float) -> float:
    return _A4_HZ * 2.0 ** ((note - _A4_MIDI) / _SEMITONES + offset_cents / _OCTAVE_CENTS)


def a4_frequency(offset_cents: float) -> float:
    """The frequency of A4 at *offset_cents* from A4 = 440."""
    return _equal_hz(_A4_MIDI, offset_cents)


def _magnitude(window: np.ndarray) -> np.ndarray:
    """The zero-padded, Hann-windowed magnitude spectrum of one note's window."""
    return np.abs(np.fft.rfft(window * np.hanning(WINDOW_SAMPLES), WINDOW_SAMPLES * _PAD))


def _spectra(signal: np.ndarray, rate: int,
             notes: Sequence[tuple[float, int]]) -> list[tuple[int, np.ndarray]]:
    """(MIDI note, magnitude spectrum) for each note whose window lies inside the recording and
    carries signal. A silent window is skipped, not measured: it has no pitch, and its zero
    maximum would put a NaN into the reference search, where argmax returns the first NaN."""
    out: list[tuple[int, np.ndarray]] = []
    for onset_s, note in notes:
        start: int = int((onset_s + _ATTACK_SKIP_S) * rate)
        if start + WINDOW_SAMPLES > len(signal):
            continue   # the recording ends before this note's window does
        magnitude: np.ndarray = _magnitude(signal[start:start + WINDOW_SAMPLES])
        if magnitude.max() > 0:
            out.append((note, magnitude))
    return out


def _reference_cents(spectra: list[tuple[int, np.ndarray]], rate: int) -> float:
    """The offset from A4 = 440 at which the notes' fundamentals carry the most energy."""
    candidates: np.ndarray = np.arange(_REFERENCE_SEARCH[0], _REFERENCE_SEARCH[1] + 1)
    energy: np.ndarray = np.zeros(len(candidates))
    for note, spectrum in spectra:
        hz: np.ndarray = _equal_hz(note, 0.0) * 2.0 ** (candidates / _OCTAVE_CENTS)
        bins: np.ndarray = np.rint(hz * WINDOW_SAMPLES * _PAD / rate).astype(int)
        assert bins.max() < len(spectrum), f"note {note} sounds above the recording's Nyquist"
        energy += spectrum[bins] / spectrum.max()
    return float(candidates[int(np.argmax(energy))])


def _peak(spectrum: np.ndarray, rate: int, expect_hz: float,
          band_cents: float) -> tuple[float, float] | None:
    """(height, cents from *expect_hz*) of the strongest interior peak within *band_cents*, or
    None."""
    scale: float = WINDOW_SAMPLES * _PAD / rate
    low: int = int(expect_hz * 2.0 ** (-band_cents / _OCTAVE_CENTS) * scale)
    high: int = int(np.ceil(expect_hz * 2.0 ** (band_cents / _OCTAVE_CENTS) * scale))
    k: int = low + int(np.argmax(spectrum[low:high + 1]))
    if k in (low, high) or spectrum[k] < _MIN_PROMINENCE * spectrum.max():
        return None   # the band's maximum is its edge, or too weak: no partial here
    a, b, c = spectrum[k - 1], spectrum[k], spectrum[k + 1]
    frequency: float = (k + 0.5 * (a - c) / (a - 2.0 * b + c)) / scale
    return float(b), float(_OCTAVE_CENTS * np.log2(frequency / expect_hz))


def _peak_cents(spectrum: np.ndarray, rate: int, expect_hz: float) -> float | None:
    """Cents from *expect_hz* of the fundamental's peak in the fine band, or None."""
    found: tuple[float, float] | None = _peak(spectrum, rate, expect_hz, _FINE_BAND_CENTS)
    return None if found is None else found[1]


def note_cents(window: np.ndarray, rate: int, expect_hz: float, *, band_cents: float,
               partials: int) -> float | None:
    """How far ONE note sounds from *expect_hz*, in cents, read in *window* (``WINDOW_SAMPLES``
    of mono, opening past the attack) on the LOWEST of its first *partials* harmonics that
    stands out, each searched within *band_cents*; None where not one does. For a caller that
    already knows the pitch each note should sound -- the render probe of a generated patch
    (``tools/research/probe_patch_intonation.py``), which reads absolute pitch, not a found reference.

    The fundamental where it stands out, exactly as a piece's notes are read; a higher partial
    only where it does not, as on the cello's lowest fifth (measured 2026-09-29: 28 of the 40
    regions on keys 36-40 of the Philharmonia cello have no fundamental within 5% of the
    spectrum's peak). The LOWEST, never the strongest: vibrato swings every partial by the same
    cents but the higher ones by more hertz, so their spectrum breaks into sidebands a peak
    reading can land on -- read on the strongest partial, 19 of 299 regions moved 10 to 34
    cents from their fundamental's reading."""
    assert window.shape == (WINDOW_SAMPLES,), (
        f"a note window is {WINDOW_SAMPLES} mono samples, not {window.shape}")
    spectrum: np.ndarray = _magnitude(window)
    for partial in range(1, partials + 1):
        found: tuple[float, float] | None = _peak(spectrum, rate, expect_hz * partial, band_cents)
        if found is not None:
            return found[1]
    return None


def note_pitches(*, signal: np.ndarray, rate: int, notes: Sequence[tuple[float, int]],
                 label: str) -> NotePitches:
    """Where each of *notes* (onset seconds, MIDI note) sounds in mono *signal*. *label* names
    what is being read, so a refusal says which voice had nothing to measure."""
    return _pitches(_spectra(signal, rate, notes), rate, label)


def window_pitches(*, windows: np.ndarray, rate: int, notes: Sequence[int],
                   label: str) -> NotePitches:
    """Where each MIDI note of *notes* sounds, read from its own pre-cut mono window (one row of
    *windows*, ``WINDOW_SAMPLES`` long). The temperament probe cuts its windows itself, past each
    note's settling time, reading a long render window by window rather than whole (#0412)."""
    assert windows.shape == (len(notes), WINDOW_SAMPLES), (
        f"{label}: {windows.shape} windows for {len(notes)} notes; each note needs one window "
        f"of {WINDOW_SAMPLES} samples")
    spectra: list[tuple[int, np.ndarray]] = [
        (note, magnitude) for note, magnitude in zip(notes, map(_magnitude, windows))
        if magnitude.max() > 0]
    return _pitches(spectra, rate, label)


def _pitches(spectra: list[tuple[int, np.ndarray]], rate: int, label: str) -> NotePitches:
    """The found reference and each measurable note's cents from equal temperament there."""
    assert spectra, (
        f"{label}: no note window carries signal: the recording is empty, truncated or silent, "
        f"so there is no pitch to measure")
    reference: float = _reference_cents(spectra, rate)
    by_pc: dict[int, list[float]] = {}
    for note, spectrum in spectra:
        cents: float | None = _peak_cents(spectrum, rate, _equal_hz(note, reference))
        if cents is not None:
            by_pc.setdefault(note % _SEMITONES, []).append(cents)
    return NotePitches(reference_cents=reference, by_pitch_class=by_pc)
