"""What ONE sustained note sounds like, past its attack: brightness, vibrato depth and noise share.

Read by ``tools/measure_consort_balance.py`` on its solo probe notes, beside each note's loudness
(BS.1770) and its pitch against its declared pitch (``publisher.recording_pitch.note_cents``, the
certificates' reader). Operator 2026-10-03, of the quadro (soprano recorder, oboe, viola, cello; deleted the same day, "it's the consort"):
*"comes over as cacophony"* -- these say whether the instruments clash in colour, in pitch
wobble or in breath and bow noise, measured the same way on every library.

- ``spectral_centroid`` -- the power-weighted mean frequency: brightness.
- ``vibrato_cents`` -- the spread (standard deviation, cents) of the note's pitch tracked over short
  frames around its known fundamental: 0 for a steady tone, ~15-30 for a string's vibrato.
- ``noise_share`` -- the share of the note's power lying OUTSIDE its harmonic bands (each harmonic
  of the fundamental, +-``_HARMONIC_BAND_CENTS``, capped at a quarter of the spacing so the high
  harmonics' bands never merge): breath, bow and room hiss. White noise reads about 0.6, not 1: that much
  of the spectrum up to the 30th harmonic lies inside the bands.
"""
import numpy as np

_LO_HZ: float = 50.0               # rumble under this is ignored
_FRAME: int = 4096                 # the vibrato tracker's frame: ~85 ms at 48 kHz, a vibrato cycle is ~180
_HOP: int = 1024
_PAD: int = 4                      # zero-padding factor on each frame's FFT
_TRACK_BAND_CENTS: float = 100.0   # the fundamental is searched this far either side of its declared pitch
_HARMONIC_BAND_CENTS: float = 50.0
_HARMONICS: int = 30
_BAND_CAP: float = 0.25           # a harmonic band's half-width is at most this share of the harmonic spacing
_OCTAVE_CENTS: float = 1200.0


def _mono(segment: np.ndarray) -> np.ndarray:
    mono: np.ndarray = segment.mean(axis=1) if segment.ndim == 2 else segment
    assert mono.size > 0, "an empty segment has no spectrum"
    return mono


def _power(mono: np.ndarray, rate: int, pad: int = 1) -> tuple[np.ndarray, np.ndarray]:
    size: int = mono.size * pad
    return (np.fft.rfftfreq(size, 1.0 / rate),
            np.abs(np.fft.rfft(mono * np.hanning(mono.size), n=size)) ** 2)


def spectral_centroid(segment: np.ndarray, rate: int) -> float:
    """The power-weighted mean frequency (Hz) of *segment*, above ``_LO_HZ``."""
    freqs, power = _power(_mono(segment), rate)
    keep: np.ndarray = freqs >= _LO_HZ
    assert power[keep].sum() > 0.0, "a silent segment has no centroid"
    return float((freqs[keep] * power[keep]).sum() / power[keep].sum())


def vibrato_cents(segment: np.ndarray, rate: int, expect_hz: float) -> float:
    """The standard deviation (cents) of the pitch tracked frame by frame within
    ``_TRACK_BAND_CENTS`` of *expect_hz* (the peak, parabola-interpolated)."""
    mono: np.ndarray = _mono(segment)
    assert mono.size >= _FRAME + _HOP, f"a vibrato reading needs {_FRAME + _HOP} samples, got {mono.size}"
    lo: float = expect_hz * 2.0 ** (-_TRACK_BAND_CENTS / _OCTAVE_CENTS)
    hi: float = expect_hz * 2.0 ** (_TRACK_BAND_CENTS / _OCTAVE_CENTS)
    track: list[float] = []
    for start in range(0, mono.size - _FRAME + 1, _HOP):
        freqs, power = _power(mono[start:start + _FRAME], rate, _PAD)
        band: np.ndarray = np.flatnonzero((freqs >= lo) & (freqs <= hi))
        assert band.size >= 3, f"the band about {expect_hz:.1f} Hz is too narrow to track"
        i: int = int(band[np.argmax(power[band])])
        a, b, c = np.log(power[i - 1:i + 2] + 1e-30)
        shift: float = 0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c != 0 else 0.0
        track.append((freqs[1] - freqs[0]) * (i + shift))
    cents: np.ndarray = _OCTAVE_CENTS * np.log2(np.array(track) / expect_hz)
    return float(np.std(cents))


def noise_share(segment: np.ndarray, rate: int, f0_hz: float) -> float:
    """The share (0-1) of *segment*'s power above ``_LO_HZ`` lying outside every harmonic band of *f0_hz*."""
    freqs, power = _power(_mono(segment), rate)
    keep: np.ndarray = freqs >= _LO_HZ
    total: float = float(power[keep].sum())
    assert total > 0.0, "a silent segment has no noise share"
    harmonic: np.ndarray = np.zeros(freqs.size, dtype=bool)
    ratio: float = 2.0 ** (_HARMONIC_BAND_CENTS / _OCTAVE_CENTS) - 1.0
    for k in range(1, _HARMONICS + 1):
        half: float = min(k * f0_hz * ratio, f0_hz * _BAND_CAP)   # never more than a quarter of the spacing
        harmonic |= (freqs >= k * f0_hz - half) & (freqs <= k * f0_hz + half)
    return float(power[keep & ~harmonic].sum() / total)
