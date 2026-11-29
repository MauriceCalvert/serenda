"""Measure how far a recorded note sounds from the pitch its name gives it.

A sample library carries its player's intonation, and a patch built from it is only as in
tune as the measurement of each note. ``tools/prepare_philharmonia_cello.py`` reads every
decoded sample through ``pitch_cents``: a sample that does not sound the key its file name
gives it is dropped rather than renamed to fit, and the offset of every other one is recorded.
That offset is read over the take's body, which is not what the ear gets of a short note, so it
is only the patch's STARTING tune: the patch cancels each sample's pitch as the render plays it,
read by ``tools/research/probe_patch_intonation.py`` (``publisher.patch_calibration``).
"""
import numpy as np

_PARTIALS: int = 6             # harmonics scored when a sample is matched to a pitch
_PITCH_SPAN_CENTS: float = 200.0      # how far from the expected pitch to look
_PITCH_STEP_CENTS: float = 2.0
_PLATEAU_DB: float = 0.5       # scores this close to the best are the same fit
_BODY_FROM_S: float = 0.25     # the body, past the attack
_BODY_TO_S: float = 2.25       # ... and long enough to average the vibrato
_PARTIAL_WINDOW_CENTS: float = 40.0   # vibrato swings a partial this far
_SILENT_PARTIAL_DB: float = -180.0


def pitch_cents(samples: np.ndarray, sample_rate: int, expect_hz: float) -> float:
    """How far this sample sounds from *expect_hz*, in cents: the offset whose harmonic
    series the spectrum best fits, searched on a 2-cent grid within ``_PITCH_SPAN_CENTS``.

    Bounded, and harmonic rather than periodic, because the unbounded estimators fail on
    this material in both directions -- a plain autocorrelation locks onto the near-zero lag
    of a low bowed note (measured: 1297 Hz for a C3), and a single-bin spectral peak follows
    the vibrato, which swings a partial by up to half a semitone. The window is up to two
    seconds of the note's body, which averages the vibrato out; what is left is the pitch the
    player actually held, and on the Philharmonia cello's 738 prepared takes that runs from
    -71 to +44 cents of A440, nine in ten between -22 and +13 (2026-09-19): the tune the
    patch's intonation loop starts from.

    It also checks the key: a sample that answers with an offset near a semitone is not the
    note its name says, and the caller drops it (four of the Philharmonia's mezzo-piano
    F3/F#3 takes read about -120 cents)."""
    body: np.ndarray = samples[int(_BODY_FROM_S * sample_rate):
                               int(_BODY_TO_S * sample_rate)]
    if len(body) < sample_rate // 2:
        body = samples[int(_BODY_FROM_S * sample_rate):]
    assert len(body) > _PARTIALS, f"a sample of {len(samples)} frames is too short to pitch"
    padded: int = 1 << int(np.ceil(np.log2(len(body) * 2)))
    spectrum: np.ndarray = np.abs(np.fft.rfft(body * np.hanning(len(body)), padded))
    per_hz: float = padded / sample_rate
    grid: np.ndarray = np.arange(-_PITCH_SPAN_CENTS, _PITCH_SPAN_CENTS + 1.0, _PITCH_STEP_CENTS)
    scores: list[tuple[float, float]] = [
        (float(np.median([
            _partial_db(spectrum, expect_hz * 2.0 ** (cents / 1200.0) * partial, per_hz)
            for partial in range(1, _PARTIALS + 1)])), float(cents))
        for cents in grid]
    # The MIDDLE of the winning plateau, not its edge. The window each partial is read
    # through (which is what lets vibrato be averaged rather than chased) also flattens the
    # score across every candidate that catches the same peaks, so the best score is a
    # plateau about as wide as the window. Taking `max` off that plateau picks whichever end
    # the sort happens to favour -- measured, a +40 cent bias on every note, which sailed
    # through every check that compares notes with each other and was caught only by the
    # temperament certificate, which compares the render with A440.
    best: float = max(score for score, _ in scores)
    plateau: list[float] = [cents for score, cents in scores
                            if best - score <= _PLATEAU_DB]
    return (min(plateau) + max(plateau)) / 2.0


def _partial_db(spectrum: np.ndarray, hz: float, per_hz: float) -> float:
    """The strongest bin within ``_PARTIAL_WINDOW_CENTS`` of *hz*, in dB. The window absorbs
    what vibrato smears, and the caller takes the MEDIAN of the partials rather than their
    sum: a median still rules out the sub-harmonic offsets (whose odd partials land in
    nothing, dragging the middle down) without letting one absent partial decide the answer,
    which a sum does -- on a tone with five partials read through six, the sum put the
    estimate 39 cents out."""
    span: float = 2.0 ** (_PARTIAL_WINDOW_CENTS / 1200.0)
    lo: int = max(0, int(hz / span * per_hz))
    hi: int = min(len(spectrum) - 1, int(hz * span * per_hz) + 1)
    if lo >= hi:
        return _SILENT_PARTIAL_DB
    return 20.0 * float(np.log10(max(float(spectrum[lo:hi + 1].max()), 1e-9)))
