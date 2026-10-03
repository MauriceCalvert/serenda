"""An instrument's TONE SHELF: a gentle high-shelf the render puts after the sampler on its voices' tracks
(`publisher.tone_shelf`, the committed `fx_sources/jsfx/tone_shelf.jsfx`), stated in the instrument mix as
`high_shelf: {freq_hz, gain_db}` (`mix.instrument_mix`). Timbre only -- a linear filter moves no pitch -- so the
temperament certificate does not key it (`publisher.certificate_key`). First use (operator, by ear, 2026-10-03,
"-6 dB AND DULLER"): the soprano recorder, -4 dB above 3 kHz. Pure; no RNG.
"""
from dataclasses import dataclass
from typing import Any

# The ranges the JSFX's sliders declare (src/publisher/fx_sources/jsfx/tone_shelf.jsfx): REAPER clamps a slider
# to its range, so a value outside it would render a shelf nobody stated.
_FREQ_HZ: tuple[float, float] = (500.0, 16000.0)
_GAIN_DB: tuple[float, float] = (-12.0, 12.0)
_KEYS: frozenset[str] = frozenset({"freq_hz", "gain_db"})


@dataclass(frozen=True)
class HighShelf:
    """The shelf's corner frequency (Hz) and its gain above the corner (dB, non-zero)."""
    freq_hz: float
    gain_db: float

    def __post_init__(self) -> None:
        assert _FREQ_HZ[0] <= self.freq_hz <= _FREQ_HZ[1], (
            f"high_shelf freq_hz {self.freq_hz} is outside the shelf's {_FREQ_HZ} Hz")
        assert _GAIN_DB[0] <= self.gain_db <= _GAIN_DB[1] and self.gain_db != 0.0, (
            f"high_shelf gain_db {self.gain_db} must be a non-zero dB inside {_GAIN_DB} -- a 0 dB shelf is no "
            f"shelf: delete the key instead")


def build_high_shelf(raw: Any, where: str) -> HighShelf | None:
    """The mix's `high_shelf:` block as a HighShelf, or None when the mix states none; refused when malformed."""
    if raw is None:
        return None
    assert isinstance(raw, dict) and set(raw) == _KEYS, (
        f"{where}: high_shelf must be a mapping with exactly {sorted(_KEYS)}, got {raw!r}")
    numbers = {k: raw[k] for k in _KEYS}
    assert all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in numbers.values()), (
        f"{where}: high_shelf values must be numbers, got {numbers!r}")
    return HighShelf(freq_hz=float(raw["freq_hz"]), gain_db=float(raw["gain_db"]))
