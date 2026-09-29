"""The intonation probe's READING: how far each region of a generated patch sounds from the pitch
its key is declared to sound, and what that makes its sample's pitch as played.

Each probe note (``publisher.patch_intonation``) is read 40 ms past its onset over
``WINDOW_SAMPLES`` -- the reading the piece diagnostic makes (``publisher.recording_pitch``) -- in
cents from its key's DECLARED pitch: ``reaper.yaml``'s reference and the temperament's offset.
That residual is how far the region is off; its sample's pitch as played is the residual less
the region's own tune, which the calibration record keeps as ``played``
(``publisher.patch_calibration``). Split from the probe along the seam between playing a patch
and judging what it played, as ``probe_reading`` is from ``temperament_probe``.
"""
import statistics

import numpy as np

from publisher.patch_intonation import ProbeRegion
from publisher.recording_pitch import WINDOW_SAMPLES, note_cents
from publisher.temperament import Temperament

# How far off a region may read and still be found: a region a semitone out is a naming fault
# the samples' preparation refuses, so a residual this far is not a residual.
_BAND_CENTS: float = 100.0
# The harmonics a note may be read on, the lowest that stands out
# (``publisher.recording_pitch.note_cents``): the cello's lowest fifth radiates too weak a
# fundamental to read on its own.
_PARTIALS: int = 4
# The verdict (proposed 2026-09-29 with the probe; not a ruling): a patch is in tune when the
# median region is within this of its declared pitch, and no region further than the limit.
MEDIAN_LIMIT_CENTS: float = 3.0
REGION_LIMIT_CENTS: float = 10.0
_READ_FROM_S: float = 0.04        # past the attack, as the piece diagnostic reads
_A4_MIDI: int = 69
_PITCH_CLASSES: int = 12
_OCTAVE_CENTS: float = 1200.0


def declared_hz(key: int, temperament: Temperament, reference_hz: float) -> float:
    """The pitch *key* is declared to sound: *reference_hz* A4, *temperament*'s offset."""
    return reference_hz * 2.0 ** ((key - _A4_MIDI) / _PITCH_CLASSES
                                  + temperament.offsets_cents[key % _PITCH_CLASSES] / _OCTAVE_CENTS)


def residuals(mono: np.ndarray, rate: int, *, probes: list[ProbeRegion], onsets: list[float],
              temperament: Temperament, reference_hz: float) -> list[float | None]:
    """Each region's residual, cents from its key's declared pitch: the median of its notes'
    readings, None where not one note reads."""
    passes: int = len(onsets) // len(probes)
    out: list[float | None] = []
    for index, probe in enumerate(probes):
        starts: list[int] = [int((s + _READ_FROM_S) * rate)
                             for s in onsets[index * passes:(index + 1) * passes]]
        assert starts[-1] + WINDOW_SAMPLES <= len(mono), "the render ends before the probe does"
        reads: list[float] = [c for start in starts if (c := note_cents(
            mono[start:start + WINDOW_SAMPLES], rate, declared_hz(probe.key, temperament,
                                                                  reference_hz),
            band_cents=_BAND_CENTS, partials=_PARTIALS)) is not None]
        out.append(statistics.median(reads) if reads else None)
    return out


def intonation_refusals(probes: list[ProbeRegion], found: list[float | None]) -> list[str]:
    """Why these residuals are not a patch in tune, or nothing."""
    read: list[float] = [abs(r) for r in found if r is not None]
    out: list[str] = [f"{p.sample} (key {p.key}, switch {p.switch}, CC {p.cc}): "
                      + ("no reading" if r is None else f"{r:+.1f} cents")
                      for p, r in zip(probes, found) if r is None or abs(r) > REGION_LIMIT_CENTS]
    if read and statistics.median(read) > MEDIAN_LIMIT_CENTS:
        out.append(f"the median region reads {statistics.median(read):.1f} cents off, over "
                   f"{MEDIAN_LIMIT_CENTS}")
    return out


def played_pitch(probes: list[ProbeRegion], found: list[float | None]) -> dict[str, float]:
    """Each sample's pitch as the render plays it, cents from its key's declared pitch: its
    regions' residuals less their own tune, averaged over the regions it fills."""
    assert all(r is not None for r in found), "every region must read before its pitch is known"
    by_sample: dict[str, list[float]] = {}
    for probe, residual in zip(probes, found):
        by_sample.setdefault(probe.sample, []).append(residual - probe.tune)
    return {sample: round(statistics.fmean(values), 2) for sample, values in by_sample.items()}
