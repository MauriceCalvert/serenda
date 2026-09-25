"""Checks for `publisher.wet_ir` -- a reverb bus's impulse response with the source's direct
sound removed, so the bus adds only the room (reverb_setup.md sections 3.5 and 4.2).

The positives: the direct pulse is zeroed, every reflection keeps its sample, and the calibration
gain lands. The reject fixtures (E007): a cut landing on a reflection, a cut landing inside the
direct pulse, a silent IR, a stereo IR, a cut past the IR's end, a non-positive direct length and a
gain that would clip. The committed organ bus is checked to convolve with a wet-only IR: its first
sounding sample must not be the direct peak of its source.
"""
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from publisher.reverb_ir import impulse_response_path
from publisher.wet_ir import direct_cut_sample, wet_only

_ROOT: Path = Path(__file__).resolve().parent.parent
_FX: Path = _ROOT / "src" / "publisher" / "fx_sources"
_RATE: int = 44100
_PEAK_AT: int = 400          # the direct pulse's peak
_PULSE: int = 100            # the direct pulse rings this many samples past its peak
_REFLECTION_AT: int = 700    # the first reflection
_TAIL_AT: int = 900


def _room() -> np.ndarray:
    """A synthetic room: a direct pulse ringing briefly, a quiet gap, one strong reflection, then
    a decaying diffuse tail."""
    rng = np.random.default_rng(0)
    ir: np.ndarray = np.zeros(_RATE)
    ir[_PEAK_AT] = 0.9
    ir[_PEAK_AT + 1:_PEAK_AT + _PULSE] = 0.1 * np.exp(-np.arange(_PULSE - 1) / 10.0)
    ir[_REFLECTION_AT] = 0.4
    tail: int = len(ir) - _TAIL_AT
    ir[_TAIL_AT:] = 0.05 * rng.standard_normal(tail) * np.exp(-np.arange(tail) / 8000.0)
    return ir


def _ms(samples: int) -> float:
    return samples / _RATE * 1000.0


_GAP_MS: float = _ms((_PULSE + _REFLECTION_AT - _PEAK_AT) // 2)   # mid-gap, after the pulse


def check_the_direct_pulse_is_removed_and_every_reflection_kept() -> None:
    ir: np.ndarray = _room()
    wet: np.ndarray = wet_only(ir, _RATE, direct_ms=_GAP_MS, gain_db=0.0)
    cut: int = direct_cut_sample(ir, _RATE, _GAP_MS)
    assert not wet[:cut].any()
    assert np.array_equal(wet[cut:], ir[cut:])
    assert int(np.argmax(np.abs(wet))) == _REFLECTION_AT


def check_the_calibration_gain_is_applied() -> None:
    ir: np.ndarray = _room()
    wet: np.ndarray = wet_only(ir, _RATE, direct_ms=_GAP_MS, gain_db=-6.0)
    assert wet[_REFLECTION_AT] == pytest.approx(0.4 * 10.0 ** (-6.0 / 20.0))


def check_a_cut_on_a_reflection_is_refused() -> None:
    with pytest.raises(AssertionError, match="quiet gap"):
        direct_cut_sample(_room(), _RATE, _ms(_REFLECTION_AT - _PEAK_AT))


def check_a_cut_inside_the_direct_pulse_is_refused() -> None:
    with pytest.raises(AssertionError, match="quiet gap"):
        direct_cut_sample(_room(), _RATE, _ms(2))


def check_a_silent_ir_is_refused() -> None:
    with pytest.raises(AssertionError, match="silent"):
        direct_cut_sample(np.zeros(_RATE), _RATE, _GAP_MS)


def check_a_stereo_ir_is_refused() -> None:
    with pytest.raises(AssertionError, match="one channel"):
        direct_cut_sample(np.zeros((_RATE, 2)), _RATE, _GAP_MS)


def check_a_cut_past_the_end_is_refused() -> None:
    with pytest.raises(AssertionError, match="end of the IR"):
        direct_cut_sample(_room(), _RATE, _ms(_RATE))


def check_a_non_positive_direct_length_is_refused() -> None:
    with pytest.raises(AssertionError, match="positive"):
        direct_cut_sample(_room(), _RATE, 0.0)


def check_a_clipping_gain_is_refused() -> None:
    with pytest.raises(AssertionError, match="clip"):
        wet_only(_room(), _RATE, direct_ms=_GAP_MS, gain_db=12.0)


def check_the_organ_bus_convolves_with_a_wet_only_ir() -> None:
    bus: Path = _FX / "reverb_bus_organ.rpp"
    name: str = impulse_response_path(rpp_text=bus.read_text(encoding="utf-8")).name
    wet, _ = sf.read(str(_FX / "ir" / name))
    source, _ = sf.read(str(_FX / "ir" / "lady_chapel_stalbans_a_w.wav"))
    peak_at: int = int(np.argmax(np.abs(source)))
    assert name != "lady_chapel_stalbans_a_w.wav"
    assert not wet[:peak_at + 1].any(), (
        f"{name} still sounds at or before its source's direct peak: the organ bus would play "
        f"every note again ~40 ms late")
