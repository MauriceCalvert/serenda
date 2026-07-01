"""Head-gesture vocabulary + selection for the Fortspinnung prelude generator.

Heads are a *vocabulary* (mined, finite characteristic shapes); the spin is a
*process* (modelled). This module owns the vocabulary end: it loads the mined
Bach heads and selects the running-16th TRIADIC ones, biased to odd note counts
(the "pure Bach" flow -- see engines.yaml head_selector). ``intervals_raw`` is
kept in the mined encoding (tenths of a diatonic degree) because the figure
rider compares it against the register's raw ``leap_threshold``.
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

_SIXTEENTH: Fraction = Fraction(1, 16)
_VOCAB_PATH: Path = (
    Path(__file__).resolve().parents[3] / "gestures" / "vocab" / "bach_gestures.yaml"
)
_cache: dict[str, list["HeadGesture"]] = {}


@dataclass(frozen=True)
class HeadGesture:
    """One mined head: its note count, raw diatonic intervals (tenths), and the
    per-note rhythm. ``intervals_raw`` has one fewer entry than ``rhythm``."""

    name: str
    notes: int
    intervals_raw: tuple[int, ...]
    rhythm: tuple[Fraction, ...]


def _running_sixteenth(rhythm: list) -> bool:
    return bool(rhythm) and all(Fraction(str(s)) == _SIXTEENTH for s in rhythm)


def load_running_triadic_heads() -> list[HeadGesture]:
    """The mined TRIADIC, all-running-16th heads, sorted by name (deterministic
    order -- the selection index is meaningful, A005). Defensive: mined YAML."""
    if "heads" in _cache:
        return _cache["heads"]
    assert _VOCAB_PATH.exists(), f"mined head vocab missing: {_VOCAB_PATH}"
    raw = yaml.safe_load(_VOCAB_PATH.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and raw, f"{_VOCAB_PATH}: must be a non-empty mapping"
    heads: list[HeadGesture] = []
    for name in sorted(raw):
        g = raw[name]
        if g.get("archetype") != "triadic" or not _running_sixteenth(g.get("rhythm", [])):
            continue
        ivs = g.get("intervals_raw")
        rhy = g.get("rhythm")
        assert isinstance(ivs, list) and isinstance(rhy, list) and len(ivs) + 1 == len(rhy), (
            f"head {name!r}: expected intervals_raw of len {len(rhy) - 1}, got {ivs!r}"
        )
        heads.append(HeadGesture(
            name=name, notes=int(g["notes"]),
            intervals_raw=tuple(int(v) for v in ivs),
            rhythm=tuple(Fraction(str(s)) for s in rhy),
        ))
    _cache["heads"] = heads
    return heads


def select_heads(*, count: int, allowed_notes: frozenset[int]) -> list[HeadGesture]:
    """*count* heads whose note count is in *allowed_notes*, drawn by even index
    spacing across the (name-sorted) matching pool -- deterministic (A005). The
    empty pool throws at source (L021: a degrading fallback is a sin)."""
    assert count >= 1, f"count must be >= 1, got {count}"
    pool = [h for h in load_running_triadic_heads() if h.notes in allowed_notes]
    assert pool, (
        f"no running-16th triadic head with notes in {sorted(allowed_notes)} -- "
        f"widen the selector or mine more heads; never enumerate"
    )
    if count == 1:
        return [pool[0]]
    return [pool[round(i * (len(pool) - 1) / (count - 1))] for i in range(count)]
