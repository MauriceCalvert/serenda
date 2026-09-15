"""Measure the temperament a rendered recording is actually in, against its MIDI (#0366).

The render path cannot hear pitch. For six weeks every render was reported as Werckmeister III
while its audio was equal temperament, because nothing ever measured the output -- an
equal-tempered render plays perfectly well. This is the falsifier. It scores ONE measurement
against TWO hypotheses, equal temperament and the declared temperament, and reports which fits
together with the reference pitch it implies. It is evidence only because it can lose: a signal
built at equal temperament must read EQUAL (tests/temperament_measure_test.py).

Per note: a Hann window just past the attack, zero-padded, the fundamental's peak located by
parabolic interpolation. The reference pitch is FOUND, not assumed -- first from the summed
spectral energy at every note's fundamental over a band of candidate offsets, then refined as
the least-squares shift under each hypothesis.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import accumulate

import mido
import numpy as np

from publisher.temperament import Temperament

_WINDOW: int = 16384              # samples; ~0.37 s at 44.1 kHz resolves ~1-cent peaks
_PAD: int = 8                     # zero-padding factor on each FFT
_ATTACK_SKIP_S: float = 0.04      # the window opens past the attack transient
_REFERENCE_SEARCH: tuple[int, int] = (-150, 60)   # candidate offsets from A4 = 440, cents
_FINE_BAND_CENTS: float = 40.0    # per-note peak search half-width about the found reference
_MIN_PROMINENCE: float = 0.05     # a peak below this share of the spectrum's maximum is noise
_MIN_NOTES_PER_PC: int = 8        # notes a pitch class needs for a stable median
_MIN_PITCH_CLASSES: int = 6       # pitch classes a verdict needs
_A4_HZ: float = 440.0
_A4_MIDI: int = 69
_SEMITONES: int = 12
_OCTAVE_CENTS: float = 1200.0


@dataclass(frozen=True)
class TemperamentReading:
    """What the audio is in: the implied A4, the residual under each hypothesis, and the
    per-pitch-class deviation from equal temperament at that reference."""
    a4_hz: float
    rms_vs_equal: float
    rms_vs_temperament: float
    deviation_cents: dict[int, float]
    notes_measured: int

    @property
    def is_tempered(self) -> bool:
        return self.rms_vs_temperament < self.rms_vs_equal


def sounding_notes(mid: mido.MidiFile) -> list[tuple[float, int]]:
    """(onset seconds, MIDI note) for every sounding note of *mid*, the tempo map applied by
    mido -- the notes a recording of *mid* is measured against."""
    messages: list[mido.Message] = list(mid)
    return [(seconds, msg.note) for seconds, msg in zip(accumulate(m.time for m in messages),
                                                         messages)
            if msg.type == "note_on" and msg.velocity > 0]


def _equal_hz(note: int, offset_cents: float) -> float:
    return _A4_HZ * 2.0 ** ((note - _A4_MIDI) / _SEMITONES + offset_cents / _OCTAVE_CENTS)


def _spectra(signal: np.ndarray, rate: int,
             notes: Sequence[tuple[float, int]]) -> list[tuple[int, np.ndarray]]:
    """(MIDI note, magnitude spectrum) for each note whose window lies inside the recording and
    carries signal. A silent window is skipped, not measured: it has no pitch, and its zero
    maximum would put a NaN into the reference search, where argmax returns the first NaN."""
    window: np.ndarray = np.hanning(_WINDOW)
    out: list[tuple[int, np.ndarray]] = []
    for onset_s, note in notes:
        start: int = int((onset_s + _ATTACK_SKIP_S) * rate)
        if start + _WINDOW > len(signal):
            continue   # the recording ends before this note's window does
        magnitude: np.ndarray = np.abs(np.fft.rfft(signal[start:start + _WINDOW] * window,
                                                   _WINDOW * _PAD))
        if magnitude.max() > 0:
            out.append((note, magnitude))
    return out


def _reference_cents(spectra: list[tuple[int, np.ndarray]], rate: int) -> float:
    """The offset from A4 = 440 at which the notes' fundamentals carry the most energy."""
    candidates: np.ndarray = np.arange(_REFERENCE_SEARCH[0], _REFERENCE_SEARCH[1] + 1)
    energy: np.ndarray = np.zeros(len(candidates))
    for note, spectrum in spectra:
        hz: np.ndarray = _equal_hz(note, 0.0) * 2.0 ** (candidates / _OCTAVE_CENTS)
        bins: np.ndarray = np.rint(hz * _WINDOW * _PAD / rate).astype(int)
        assert bins.max() < len(spectrum), f"note {note} sounds above the recording's Nyquist"
        energy += spectrum[bins] / spectrum.max()
    return float(candidates[int(np.argmax(energy))])


def _peak_cents(spectrum: np.ndarray, rate: int, expect_hz: float) -> float | None:
    """Cents from *expect_hz* of the strongest interior peak in the fine band, or None."""
    scale: float = _WINDOW * _PAD / rate
    low: int = int(expect_hz * 2.0 ** (-_FINE_BAND_CENTS / _OCTAVE_CENTS) * scale)
    high: int = int(np.ceil(expect_hz * 2.0 ** (_FINE_BAND_CENTS / _OCTAVE_CENTS) * scale))
    k: int = low + int(np.argmax(spectrum[low:high + 1]))
    if k in (low, high) or spectrum[k] < _MIN_PROMINENCE * spectrum.max():
        return None   # the band's maximum is its edge, or too weak: no fundamental here
    a, b, c = spectrum[k - 1], spectrum[k], spectrum[k + 1]
    frequency: float = (k + 0.5 * (a - c) / (a - 2.0 * b + c)) / scale
    return float(_OCTAVE_CENTS * np.log2(frequency / expect_hz))


def measure_render(*, signal: np.ndarray, rate: int, notes: Sequence[tuple[float, int]],
                   temperament: Temperament) -> TemperamentReading:
    """Read the temperament of mono *signal* against the (onset seconds, MIDI note) it played."""
    spectra: list[tuple[int, np.ndarray]] = _spectra(signal, rate, notes)
    assert spectra, (
        "no note window carries signal: the recording is empty, truncated or silent, so there "
        "is no pitch to measure")
    reference: float = _reference_cents(spectra, rate)
    by_pc: dict[int, list[float]] = {}
    for note, spectrum in spectra:
        cents: float | None = _peak_cents(spectrum, rate, _equal_hz(note, reference))
        if cents is not None:
            by_pc.setdefault(note % _SEMITONES, []).append(cents)
    medians: dict[int, float] = {
        pc: float(np.median(v)) for pc, v in by_pc.items() if len(v) >= _MIN_NOTES_PER_PC}
    assert len(medians) >= _MIN_PITCH_CLASSES, (
        f"only {len(medians)} pitch classes carry {_MIN_NOTES_PER_PC}+ measurable notes; a "
        f"verdict needs {_MIN_PITCH_CLASSES}. The render is silent, too short, or not this MIDI."
    )
    pcs: list[int] = sorted(medians)
    measured: np.ndarray = np.array([medians[pc] for pc in pcs])
    expected: np.ndarray = np.array([temperament.offsets_cents[pc] for pc in pcs])
    shift_equal: float = float(measured.mean())
    shift_tempered: float = float((measured - expected).mean())
    rms_equal: float = float(np.sqrt(np.mean((measured - shift_equal) ** 2)))
    rms_tempered: float = float(np.sqrt(np.mean((measured - expected - shift_tempered) ** 2)))
    shift: float = shift_tempered if rms_tempered < rms_equal else shift_equal
    return TemperamentReading(
        a4_hz=_equal_hz(_A4_MIDI, reference + shift), rms_vs_equal=rms_equal,
        rms_vs_temperament=rms_tempered,
        deviation_cents={pc: medians[pc] - shift for pc in pcs},
        notes_measured=sum(len(v) for v in by_pc.values()))
