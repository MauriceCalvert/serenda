"""A bowed instrument's OPEN strings: the ring either way, and the strings nobody bows.

Two effects of the strings no finger stops (docs/Tier5_Guides/bowed_string_dynamics.md 8.2; the
operator's queue of 2026-09-28, measured and built 2026-09-29):

- **the ring either way.** A note on a string nothing damps goes on sounding whichever way the bow
  leaves it -- on an unfretted fingerboard only an OPEN string (the fingertip damps a stopped
  one), on a fretted viol EVERY note (the fret terminates the string as the nut does). A stopped
  note on a fingerboard keeps the upward-only ring (`playability_string_geometry`). The rings this
  adds -- the bow crossing DOWN off such a string -- hold for their own `ring_either_way_fill`
  (2026-09-30, the operator on the first render: *"good but needs to be more subtle"*): a downward
  ring sounds OVER the line, so it never outlasts the upward ring (`string_ring`) under it.
- **the sympathetic strings.** The strings nobody is bowing answer the ones that are: a resonator
  bank tuned to the open strings, on the voice's track (`publisher.sympathetic_strings`).

Both are general and switched on PER INSTRUMENT, after the operator has heard that instrument:
``enabled`` in its mix is the switch, and a switched-off block changes nothing anywhere. The
string set is the instrument's own (`data/instruments/<name>.yaml`, `reach.method: strings`),
carried by the `mix.mix_string_ring.StringRing` this block belongs to.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from mix.mix_fill import fill_field

RING_OPEN_STRINGS: str = "open_strings"
RING_EVERY_NOTE: str = "every_note"
_RINGS: frozenset[str] = frozenset({RING_OPEN_STRINGS, RING_EVERY_NOTE})
_KEYS: frozenset[str] = frozenset({"enabled", "ring_either_way", "ring_either_way_fill", "resonance"})
_RESONANCE_KEYS: frozenset[str] = frozenset({"decay_s", "decay_high_s", "decay_high_hz", "level_db"})
# The resonator's slider ranges (src/publisher/fx_sources/jsfx/sympathetic_strings.jsfx): REAPER
# clamps a value outside them without a word, so they are refused here instead.
_DECAY_RANGE_S: tuple[float, float] = (0.01, 10.0)
_HZ_RANGE: tuple[float, float] = (20.0, 20000.0)
_LEVEL_FLOOR_DB: float = -120.0


def _number(raw: dict, key: str, where: str) -> float:
    value: Any = raw[key]
    assert isinstance(value, (int, float)) and not isinstance(value, bool), (
        f"{where}: {key} must be a number, got {value!r}")
    return float(value)


@dataclass(frozen=True)
class SympatheticResonance:
    """The resonator bank's three numbers: how long a string answers at its fundamental and at a
    high reference frequency (T60, seconds), and how far under a steady partial lying exactly on
    a string's fundamental that string answers (dB)."""
    decay_s: float
    decay_high_s: float
    decay_high_hz: float
    level_db: float

    def __post_init__(self) -> None:
        low, high = _DECAY_RANGE_S
        assert low <= self.decay_high_s <= self.decay_s <= high, (
            f"sympathetic resonance: need {low} <= decay_high_s ({self.decay_high_s}) <= decay_s "
            f"({self.decay_s}) <= {high} s -- a string's upper partials never outlast its fundamental")
        assert _HZ_RANGE[0] <= self.decay_high_hz <= _HZ_RANGE[1], (
            f"sympathetic resonance: decay_high_hz {self.decay_high_hz} must lie in {_HZ_RANGE} Hz")
        assert _LEVEL_FLOOR_DB <= self.level_db < 0, (
            f"sympathetic resonance: level_db {self.level_db} must be below 0 (and >= "
            f"{_LEVEL_FLOOR_DB}): a string that answers as loud as the note that wakes it is no "
            f"longer sympathetic")


@dataclass(frozen=True)
class OpenStrings:
    """One instrument's open-string block: the switch, which notes ring either way and for how long
    when the bow crosses DOWN off them (a fill of the gap, like `string_ring`), the bank."""
    enabled: bool
    ring_either_way: str
    ring_either_way_fill: Fraction
    resonance: SympatheticResonance

    def __post_init__(self) -> None:
        assert isinstance(self.enabled, bool), (
            f"open_strings: enabled must be true or false (the per-instrument switch), got "
            f"{self.enabled!r}")
        assert isinstance(self.ring_either_way, str) and self.ring_either_way in _RINGS, (
            f"open_strings: ring_either_way {self.ring_either_way!r} must be one of "
            f"{sorted(_RINGS)} -- {RING_OPEN_STRINGS} on an unfretted fingerboard, "
            f"{RING_EVERY_NOTE} on a fretted instrument")
        assert isinstance(self.ring_either_way_fill, Fraction) and self.ring_either_way_fill > 1, (
            f"open_strings: ring_either_way_fill {self.ring_either_way_fill!r} must be a fill above 1 "
            f"-- the ring sounds INTO the next note; at or below 1 it rings nothing")


def build_open_strings(raw: Any, where: str) -> OpenStrings | None:
    """The authored block, or None when the mix authors none. Every key is required and no other
    is accepted: the switch is always explicit, never a default."""
    if raw is None:
        return None
    assert isinstance(raw, dict) and set(raw) == _KEYS, (
        f"{where} must be a mapping of exactly {sorted(_KEYS)}, got {raw!r}")
    res: Any = raw["resonance"]
    assert isinstance(res, dict) and set(res) == _RESONANCE_KEYS, (
        f"{where} resonance must be a mapping of exactly {sorted(_RESONANCE_KEYS)}, got {res!r}")
    return OpenStrings(
        enabled=raw["enabled"], ring_either_way=raw["ring_either_way"],
        ring_either_way_fill=fill_field(raw["ring_either_way_fill"], f"{where} ring_either_way_fill"),
        resonance=SympatheticResonance(**{k: _number(res, k, f"{where} resonance") for k in sorted(res)}))
