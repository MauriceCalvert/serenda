"""An instrument's TREBLE FILL: a connecting fill that RISES with pitch, stated in the instrument mix as
`treble_fill: {from_key, to_key, fill}` (`mix.instrument_mix`).

A struck string's tone dies faster the higher the string (measured on the VCSL Steinway B, 2026-11-16: C2 down 7 dB
half a second after the strike, C6 down 29 dB), so one key overlap leaves an upper note shorter-SOUNDING than a low
one: when the damper falls, a treble note has already decayed to its attack and reads as plucked. The operator heard
exactly that ("plinky above C4", "the player lifts his finger too quickly") and chose, by ear, an overlap that grows
with pitch over a uniform longer one. So a note's CONNECTING fill (above 1: it holds past the next onset) is its
authored fill at or below `from_key`, `fill` at or above `to_key`, and linear in between. A detached fill (at or
below 1, a staccato or a plucked keyboard's lift) is the player's, not the string's, and is untouched; a note's own
re-attack still releases it (`exordium_played_length._connection_fill`). Pure; exact Fractions; no RNG.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from common.constants import MIDI_DATA_MAX, MIDI_DATA_MIN
from mix.mix_fill import assert_fill, fill_field

_KEYS: frozenset[str] = frozenset({"from_key", "to_key", "fill"})


@dataclass(frozen=True)
class TrebleFill:
    """The register the rise spans (MIDI keys, from_key < to_key) and the connecting fill it reaches at to_key."""
    from_key: int
    to_key: int
    fill: Fraction

    def __post_init__(self) -> None:
        for name, key in (("from_key", self.from_key), ("to_key", self.to_key)):
            assert isinstance(key, int) and not isinstance(key, bool) and MIDI_DATA_MIN <= key <= MIDI_DATA_MAX, (
                f"treble_fill {name} {key!r} must be an int MIDI key in {MIDI_DATA_MIN}..{MIDI_DATA_MAX}")
        assert self.from_key < self.to_key, (
            f"treble_fill from_key {self.from_key} must lie below to_key {self.to_key}: the rise spans a register")
        assert_fill(self.fill, "treble_fill fill")
        assert self.fill > 1, (
            f"treble_fill fill {self.fill} must be above 1: it is a CONNECTING fill (the key held past the next "
            f"onset); a detached length is the articulation table's, not the register's")

    def fill_at(self, fill: Fraction, pitch: int) -> Fraction:
        """*fill* as a note at *pitch* plays it: a detached fill (<= 1) unchanged; a connecting fill risen
        linearly from itself at from_key to this treble fill at to_key, and held there above."""
        if fill <= 1 or pitch <= self.from_key:
            return fill
        assert self.fill >= fill, (
            f"treble_fill fill {self.fill} lies below the connecting fill {fill} it rises from: the treble would "
            f"SHORTEN the upper notes. Raise treble_fill.fill, or lower the fill in the instrument mix or the "
            f"consort's duck")
        if pitch >= self.to_key:
            return self.fill
        return fill + (self.fill - fill) * Fraction(pitch - self.from_key, self.to_key - self.from_key)


def build_treble_fill(raw: Any, where: str) -> TrebleFill | None:
    """The mix's `treble_fill:` block as a TrebleFill, or None when the mix states none; refused when malformed."""
    if raw is None:
        return None
    assert isinstance(raw, dict) and set(raw) == _KEYS, (
        f"{where}: treble_fill must be a mapping with exactly {sorted(_KEYS)}, got {raw!r}")
    return TrebleFill(from_key=raw["from_key"], to_key=raw["to_key"],
                      fill=fill_field(raw["fill"], f"{where} treble_fill fill"))
