"""Checks for reading the intonation probe (`publisher.patch_intonation_reading`): a region off
its declared pitch is reported, one in tune passes, and a sample's pitch as played is its regions'
residuals less their tune -- the value the calibration record keeps and the builder cancels."""
import numpy as np
import pytest

from publisher.patch_intonation import ProbeRegion
from publisher.patch_intonation_reading import (
    declared_hz, intonation_refusals, played_pitch, residuals)
from publisher.recording_pitch import WINDOW_SAMPLES
from publisher.temperament import Temperament

_RATE: int = 44100
_WERCK: Temperament = Temperament(
    offsets_cents=(11.7, 2.0, 3.9, 5.9, 2.0, 9.8, 0.0, 7.8, 3.9, 0.0, 7.8, 3.9), label="w")


def _render(probes: list[ProbeRegion], detune: list[float]) -> tuple[np.ndarray, list[float]]:
    """A synthetic probe render: each region one harmonic note, *detune* cents off its key's
    declared pitch, one a second."""
    onsets: list[float] = [1.0 + i for i in range(len(probes))]
    mono: np.ndarray = np.zeros(int((len(probes) + 2) * _RATE))
    t: np.ndarray = np.arange(int(0.6 * _RATE)) / _RATE
    for onset, probe, cents in zip(onsets, probes, detune):
        hz: float = declared_hz(probe.key, _WERCK, 415.0) * 2.0 ** (cents / 1200.0)
        start: int = int(onset * _RATE)
        mono[start:start + len(t)] += sum(np.sin(2 * np.pi * hz * h * t) / h for h in (1, 2, 3))
    return mono, onsets


def _probes(*keys: int, tune: float = 0.0) -> list[ProbeRegion]:
    return [ProbeRegion(sample=f"s-{k}.wav", key=k, switch=25, tune=tune, cc=0, power=1.0)
            for k in keys]


def check_an_in_tune_region_passes_and_an_off_one_is_reported() -> None:
    # MUST-REJECT: a region 20 cents off its declared pitch is named; the in-tune ones read 0.
    probes: list[ProbeRegion] = _probes(48, 55, 62)
    mono, onsets = _render(probes, [0.0, 20.0, 0.0])
    found = residuals(mono, _RATE, probes=probes, onsets=onsets, temperament=_WERCK,
                      reference_hz=415.0)
    assert abs(found[0]) < 0.5 and abs(found[2]) < 0.5 and abs(found[1] - 20.0) < 0.5
    refusals: list[str] = intonation_refusals(probes, found)
    assert len(refusals) == 1 and "s-55.wav" in refusals[0]
    assert intonation_refusals(probes, [0.2, -0.4, 0.1]) == []


def check_a_patch_off_on_the_median_is_refused() -> None:
    # Every region within the per-region limit, but the patch as a whole sits sharp.
    refusals: list[str] = intonation_refusals(_probes(48, 55, 62), [4.0, 5.0, 6.0])
    assert refusals and "median" in refusals[-1]


def check_a_region_that_reads_nothing_is_refused() -> None:
    probes: list[ProbeRegion] = _probes(48)
    found = residuals(np.zeros(3 * _RATE), _RATE, probes=probes, onsets=[1.0],
                      temperament=_WERCK, reference_hz=415.0)
    assert found == [None]
    assert "no reading" in intonation_refusals(probes, found)[0]
    with pytest.raises(AssertionError, match="every region must read"):
        played_pitch(probes, found)


def check_a_render_that_ends_early_is_refused() -> None:
    with pytest.raises(AssertionError, match="ends before"):
        residuals(np.zeros(WINDOW_SAMPLES), _RATE, probes=_probes(48), onsets=[0.5],
                  temperament=_WERCK, reference_hz=415.0)


def check_the_pitch_as_played_is_the_residual_less_the_tune() -> None:
    # A region tuned -5 that reads +2 plays its sample at +7; a sample filling two slots is the
    # mean of its regions.
    probes: list[ProbeRegion] = [
        ProbeRegion(sample="a.wav", key=60, switch=25, tune=-5.0, cc=0, power=1.0),
        ProbeRegion(sample="b.wav", key=61, switch=25, tune=3.0, cc=0, power=1.0),
        ProbeRegion(sample="b.wav", key=61, switch=25, tune=3.0, cc=53, power=0.958)]
    assert played_pitch(probes, [2.0, 1.0, 2.0]) == {"a.wav": 7.0, "b.wav": -1.5}
