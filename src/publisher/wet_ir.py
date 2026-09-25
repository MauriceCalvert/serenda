"""A WET-ONLY impulse response for a reverb bus: the room without the source's direct sound.

The reverb bus is an aux send (docs/Tier5_Guides/reverb_setup.md section 2.2): each voice's
dry track IS the direct sound, and the bus must add only the room. An IR measured close to its
source carries that source's direct pulse, often most of its energy, so on the bus it plays every
note a second time, one pre-delay plus the IR's own onset later. The Lady Chapel IR (position A)
held 66% of its energy in the 4.5 ms direct pulse, and at send 0.25 that pulse returned every organ
note 42 ms late, 1.6 dB LOUDER than the note itself (measured 2026-09-25).

``wet_only`` zeroes everything up to the end of the direct pulse, keeps every reflection at its own
sample, and applies the bus's calibration gain. The cut must fall in the quiet gap between the
direct pulse and the first reflection: a cut through a loud sample would slice a reflection (or
the direct pulse itself) and click, so it refuses one.
"""
import numpy as np

_MS_PER_S: float = 1000.0
_DB_PER_DECADE: float = 20.0
# The cut is "in the gap" when every sample within this window of it sits below this level
# relative to the direct peak: well under the first reflection, which in a room arrives within
# 10-20 dB of the direct sound.
_GAP_WINDOW_MS: float = 0.25
_GAP_CEILING_DB: float = -30.0


def direct_cut_sample(ir: np.ndarray, sample_rate: int, direct_ms: float) -> int:
    """The first sample after the direct pulse: *direct_ms* past the IR's absolute peak."""
    assert ir.ndim == 1, f"a bus IR is one channel (the W / omni channel), got shape {ir.shape}"
    assert direct_ms > 0.0, f"the direct pulse lasts a positive time after its peak, got {direct_ms} ms"
    peak_at: int = int(np.argmax(np.abs(ir)))
    peak: float = float(np.abs(ir[peak_at]))
    assert peak > 0.0, "the IR is silent: there is no direct pulse to find and no room to keep"
    cut: int = peak_at + round(direct_ms / _MS_PER_S * sample_rate)
    half: int = max(1, round(_GAP_WINDOW_MS / _MS_PER_S * sample_rate))
    assert cut + half < len(ir), f"a cut {direct_ms} ms past the peak runs off the end of the IR"
    near: float = float(np.abs(ir[cut - half:cut + half]).max())
    level_db: float = _DB_PER_DECADE * np.log10(max(near / peak, np.finfo(float).tiny))
    assert level_db < _GAP_CEILING_DB, (
        f"the cut {direct_ms} ms after the direct peak lands on a sample {level_db:.1f} dB below "
        f"it, not in the quiet gap before the first reflection (under {_GAP_CEILING_DB} dB): it "
        f"would slice a reflection or the pulse itself. Read the IR's first milliseconds and "
        f"choose the gap")
    return cut


def wet_only(ir: np.ndarray, sample_rate: int, *, direct_ms: float, gain_db: float) -> np.ndarray:
    """*ir* with its direct pulse removed and *gain_db* applied; every later sample keeps its
    time, so the room's reflections and tail arrive exactly as measured."""
    cut: int = direct_cut_sample(ir, sample_rate, direct_ms)
    wet: np.ndarray = ir.copy()
    wet[:cut] = 0.0
    wet *= 10.0 ** (gain_db / _DB_PER_DECADE)
    assert np.abs(wet).max() < 1.0, (
        f"a {gain_db} dB gain drives the wet IR to full scale; it would clip when written")
    return wet
