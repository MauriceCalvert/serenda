"""Checks for reading ONE note's absolute pitch (`publisher.recording_pitch.note_cents`), the
reading the intonation probe of a generated patch takes of every region.

Two rules carry it, each with the input that breaks the other rule: the fundamental where it
stands out (a peak reading on a HIGHER partial can land on a vibrato sideband -- 19 of 299 cello
regions moved 10 to 34 cents when the strongest partial was read), and the next partial up only
where the fundamental does not (28 of the 40 regions on the cello's lowest fifth have none to
read)."""
import numpy as np

from publisher.recording_pitch import WINDOW_SAMPLES, note_cents

_RATE: int = 44100
_HZ: float = 110.0


def _window(partials: dict[int, tuple[float, float]]) -> np.ndarray:
    """A WINDOW_SAMPLES window of partial number -> (amplitude, cents off exact harmonic)."""
    t: np.ndarray = np.arange(WINDOW_SAMPLES) / _RATE
    return sum(a * np.sin(2 * np.pi * _HZ * h * 2.0 ** (c / 1200.0) * t)
               for h, (a, c) in partials.items())


def check_note_cents_reads_a_known_detune() -> None:
    for cents in (-40.0, 7.0, 55.0):
        tone: np.ndarray = _window({h: (1.0 / h, cents) for h in (1, 2, 3)})
        found: float | None = note_cents(tone, _RATE, _HZ, band_cents=100.0, partials=4)
        assert found is not None and abs(found - cents) < 0.5, f"{cents:+} read as {found}"


def check_a_window_with_nothing_to_read_is_none() -> None:
    assert note_cents(np.zeros(WINDOW_SAMPLES), _RATE, _HZ, band_cents=100.0, partials=4) is None
    # ... and a note further off than the band is no reading, not a wrong one.
    far: np.ndarray = _window({1: (1.0, 150.0)})
    assert note_cents(far, _RATE, _HZ, band_cents=100.0, partials=1) is None


def check_a_weak_fundamental_is_read_on_the_next_partial() -> None:
    thin: np.ndarray = _window({1: (0.01, 5.0), 2: (1.0, 5.0), 3: (0.6, 5.0)})
    assert note_cents(thin, _RATE, _HZ, band_cents=100.0, partials=1) is None
    found: float | None = note_cents(thin, _RATE, _HZ, band_cents=100.0, partials=4)
    assert found is not None and abs(found - 5.0) < 0.5


def check_the_lowest_standing_partial_wins_over_a_stronger_one() -> None:
    # FALSIFYING for "read the strongest": the third partial is louder but its peak sits 30 cents
    # off (as a vibrato sideband does); the fundamental stands out and is the note's pitch.
    tone: np.ndarray = _window({1: (0.3, 0.0), 3: (1.0, 30.0)})
    found: float | None = note_cents(tone, _RATE, _HZ, band_cents=100.0, partials=4)
    assert found is not None and abs(found) < 0.5
