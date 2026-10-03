"""Checks for `publisher.note_features` -- one sustained note's brightness, vibrato depth and noise share.

Positives on synthetic notes whose answer is known: a sine's centroid is its frequency, a steady sine has no
vibrato, a sine swung +-30 cents sinusoidally reads ~21 cents (30 / sqrt 2), a harmonic tone has no noise and
white noise is nearly all noise. The reject fixtures (E007): a silent segment, a segment too short to track.
"""
import numpy as np
import pytest

from publisher.note_features import noise_share, spectral_centroid, vibrato_cents

_RATE: int = 48_000
_T: np.ndarray = np.arange(int(0.75 * _RATE)) / _RATE


def _swung(hz: float, depth_cents: float, rate_hz: float = 5.5) -> np.ndarray:
    inst: np.ndarray = hz * 2.0 ** (depth_cents * np.sin(2 * np.pi * rate_hz * _T) / 1200.0)
    return np.sin(2 * np.pi * np.cumsum(inst) / _RATE)


def check_a_sines_centroid_is_its_frequency() -> None:
    assert spectral_centroid(np.sin(2 * np.pi * 1000.0 * _T), _RATE) == pytest.approx(1000.0, rel=0.01)


def check_a_steady_sine_has_no_vibrato() -> None:
    assert vibrato_cents(_swung(440.0, 0.0), _RATE, 440.0) < 1.0


def check_a_swung_sine_reads_its_depth() -> None:
    assert vibrato_cents(_swung(440.0, 30.0), _RATE, 440.0) == pytest.approx(30.0 / np.sqrt(2), abs=4.0)


def check_a_harmonic_tone_has_no_noise() -> None:
    tone: np.ndarray = sum(np.sin(2 * np.pi * 330.0 * k * _T) / k for k in range(1, 6))
    assert noise_share(tone, _RATE, 330.0) < 0.01


def check_white_noise_is_mostly_noise() -> None:
    noise: np.ndarray = np.random.default_rng(0).standard_normal(_T.size)
    assert noise_share(noise, _RATE, 330.0) > 0.5


def check_silence_is_refused() -> None:
    with pytest.raises(AssertionError, match="silent"):
        spectral_centroid(np.zeros(4800), _RATE)
    with pytest.raises(AssertionError, match="silent"):
        noise_share(np.zeros(4800), _RATE, 330.0)


def check_a_short_segment_is_refused() -> None:
    with pytest.raises(AssertionError, match="needs"):
        vibrato_cents(np.ones(1000), _RATE, 440.0)
