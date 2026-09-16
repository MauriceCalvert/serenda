"""Tests for the paired spectral shift (publisher.probe_shift, finding #0412).

A probe note's reading is how far its declared-temperament window moved from its equal twin. The
holds show that shift comes back in every register a consort plays, including a bass note that
barely sounds its fundamental -- the VCSL harpsichord's deep bass, which the per-piece reading
cannot see. The rejects show an unreadable pair comes back as NaN, never as a number: a silent
window must not read as "no bend", and a shift far past any declared bend must not be clipped
into one.
"""
import numpy as np
import pytest

from publisher.probe_shift import spectral_shifts
from publisher.recording_pitch import WINDOW_SAMPLES

_RATE: int = 44100
_REFERENCE_HZ: float = 415.0


def _key_hz(key: int) -> float:
    return _REFERENCE_HZ * 2.0 ** ((key - 69) / 12.0)


def _tone(hz: float, *, fundamental: float = 1.0, partials: int = 8) -> np.ndarray:
    """A harmonic window: the fundamental at *fundamental* strength, partial h at 1/h."""
    t = np.arange(WINDOW_SAMPLES) / _RATE
    return sum((fundamental if h == 1 else 1.0 / h) * np.sin(2.0 * np.pi * h * hz * t)
               for h in range(1, partials + 1) if h * hz < _RATE / 2.0)


def _moved(hz: float, cents: float, **kw: float) -> np.ndarray:
    return _tone(hz * 2.0 ** (cents / 1200.0), **kw)


def check_a_known_shift_comes_back_in_every_register() -> None:
    """HOLD: from the harpsichord's lowest key to a violin's highest, bends up and down."""
    keys = [29, 41, 60, 84, 96]
    cents = [-11.73, 0.0, 1.955, 7.82, 23.0]
    hz = np.array([_key_hz(k) for k in keys])
    got = spectral_shifts(moved=np.stack([_moved(f, c) for f, c in zip(hz, cents)]),
                          fixed=np.stack([_tone(f) for f in hz]), rate=_RATE, fundamentals_hz=hz)
    assert got == pytest.approx(cents, abs=0.05)


def check_a_bass_note_that_barely_sounds_its_fundamental_is_read_on_its_partials() -> None:
    """HOLD: the VCSL harpsichord's F#0 puts its fundamental at 1 % of the spectrum's peak,
    below what the per-piece reading accepts; the pair is still read, to the hundredth."""
    hz = _key_hz(30)
    got = spectral_shifts(moved=_moved(hz, 9.775, fundamental=0.01)[None, :],
                          fixed=_tone(hz, fundamental=0.01)[None, :], rate=_RATE,
                          fundamentals_hz=np.array([hz]))
    assert got[0] == pytest.approx(9.775, abs=0.05)


def check_a_silent_window_reads_as_nothing_not_as_no_bend() -> None:
    """MUST-REJECT: a note that did not sound in either render has no shift at all."""
    hz = _key_hz(60)
    silent, sounding = np.zeros((1, WINDOW_SAMPLES)), _tone(hz)[None, :]
    for moved, fixed in ((silent, sounding), (sounding, silent)):
        got = spectral_shifts(moved=moved, fixed=fixed, rate=_RATE, fundamentals_hz=np.array([hz]))
        assert np.isnan(got).all()


def check_a_shift_past_the_search_reads_as_nothing_rather_than_the_edge() -> None:
    """MUST-REJECT: 150 cents lies past the +/-100 searched; clipping it to 100 would pass a
    wheel spanning many times the declared range off as a measurable bend."""
    hz = _key_hz(60)
    got = spectral_shifts(moved=_moved(hz, 150.0)[None, :], fixed=_tone(hz)[None, :], rate=_RATE,
                          fundamentals_hz=np.array([hz]))
    assert np.isnan(got).all()


def check_twin_windows_must_pair_one_to_one() -> None:
    hz = _key_hz(60)
    with pytest.raises(AssertionError, match="pair one to one"):
        spectral_shifts(moved=np.stack([_tone(hz)] * 2), fixed=_tone(hz)[None, :], rate=_RATE,
                        fundamentals_hz=np.array([hz, hz]))
