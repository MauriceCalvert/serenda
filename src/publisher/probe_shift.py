"""How far a probe note moved between its two renders, in cents (#0412).

The temperament probe renders every note twice, once through the patch tuned to the declared
temperament and once through the library's own (#0469). A sampler plays a tuned note by resampling
it, so its WHOLE spectrum -- every partial, the formants with them -- moves by the same number of
cents: on a log-frequency axis the tuned window is its twin translated. This module finds that translation by cross-correlating the two
windows' log-frequency magnitude spectra over the first nine partials.

It reads what a single fundamental cannot. A harpsichord's deep bass barely sounds its
fundamental: in the VCSL Flemish samples (the house harpsichord until 2026-09-16; the English
that replaced it certifies through the same reading, band slopes 0.998-1.000) F#0, G#0, A#0, D1
and A#1 put it at 0.5-4 % of the spectrum's peak, below the 5 % the per-piece reading needs (``publisher.recording_pitch``), while
the energy sits in partials 3-5. Measured on those samples and on the VPO flute's vibrato sample,
resampled by known amounts, the correlation returns the shift to within 0.01 cents, and 5 ms of
window jitter moves it by 0.01 cents. Whatever the samples carry of their own -- hand tuning,
``tune=``, vibrato -- is in both windows and cancels; only the per-note random detune of a patch
that declares one differs between the two renders, and the probe is sized for that.
"""
import numpy as np

from publisher.recording_pitch import WINDOW_SAMPLES

_PAD: int = 4                  # zero-padding: the log grid interpolates between padded bins
_GRID_LOW_CENTS: int = -600    # half an octave under the fundamental, where no partial sits
_PARTIALS: int = 9             # the grid reaches the ninth partial
_LAG_CENTS: int = 100          # widest shift searched; partials <= 9 sit >= 204 cents apart
_NYQUIST_SHARE: float = 0.95   # grid points above this share of Nyquist are left out
_OCTAVE_CENTS: float = 1200.0


def _log_spectra(windows: np.ndarray, rate: int, fundamentals_hz: np.ndarray) -> np.ndarray:
    """Each window's Hann-windowed magnitude spectrum resampled onto a 1-cent grid about its own
    fundamental, zero above the Nyquist share."""
    magnitude: np.ndarray = np.abs(np.fft.rfft(windows * np.hanning(WINDOW_SAMPLES),
                                               WINDOW_SAMPLES * _PAD, axis=1))
    cents: np.ndarray = np.arange(_GRID_LOW_CENTS,
                                  round(_OCTAVE_CENTS * np.log2(_PARTIALS)) + 1)
    hz: np.ndarray = fundamentals_hz[:, None] * 2.0 ** (cents[None, :] / _OCTAVE_CENTS)
    valid: np.ndarray = hz < _NYQUIST_SHARE * rate / 2.0
    bins: np.ndarray = np.where(valid, hz * WINDOW_SAMPLES * _PAD / rate, 0.0)
    low: np.ndarray = np.floor(bins).astype(int)
    fraction: np.ndarray = bins - low
    grid: np.ndarray = (np.take_along_axis(magnitude, low, axis=1) * (1.0 - fraction)
                        + np.take_along_axis(magnitude, low + 1, axis=1) * fraction)
    return np.where(valid, grid, 0.0)


def spectral_shifts(*, moved: np.ndarray, fixed: np.ndarray, rate: int,
                    fundamentals_hz: np.ndarray) -> np.ndarray:
    """Cents by which each row of *moved* sounds above its twin row of *fixed* (both
    ``WINDOW_SAMPLES`` long), each pair read about its note's expected fundamental.

    NaN marks a pair that cannot be read: a silent window, or a best lag on the edge of the
    +/-``_LAG_CENTS`` search, which a correct tuning never reaches (Werckmeister III's largest
    offset is 11.7 cents, a random detune adds at most 12)."""
    assert moved.shape == fixed.shape and moved.ndim == 2, (
        f"twin windows must pair one to one, got {moved.shape} and {fixed.shape}")
    assert moved.shape[1] == WINDOW_SAMPLES and len(fundamentals_hz) == len(moved), (
        f"{moved.shape} windows for {len(fundamentals_hz)} fundamentals; each row needs "
        f"{WINDOW_SAMPLES} samples and its own fundamental")
    a: np.ndarray = _log_spectra(moved, rate, fundamentals_hz)
    b: np.ndarray = _log_spectra(fixed, rate, fundamentals_hz)
    width: int = a.shape[1]
    core: np.ndarray = a[:, _LAG_CENTS:width - _LAG_CENTS]
    score: np.ndarray = np.stack(
        [(core * b[:, _LAG_CENTS - lag:width - _LAG_CENTS - lag]).sum(axis=1)
         for lag in range(-_LAG_CENTS, _LAG_CENTS + 1)], axis=1)
    best: np.ndarray = np.clip(np.argmax(score, axis=1), 1, 2 * _LAG_CENTS - 1)
    rows: np.ndarray = np.arange(len(best))
    left, mid, right = score[rows, best - 1], score[rows, best], score[rows, best + 1]
    curvature: np.ndarray = left - 2.0 * mid + right
    readable: np.ndarray = ((np.abs(moved).max(axis=1) > 0) & (np.abs(fixed).max(axis=1) > 0)
                            & (mid >= left) & (mid >= right) & (curvature < 0))
    vertex: np.ndarray = 0.5 * (left - right) / np.where(readable, curvature, -1.0)
    return np.where(readable, best - _LAG_CENTS + vertex, np.nan)
