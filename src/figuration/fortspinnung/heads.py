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

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.grain import SIXTEENTH

_VOCAB_PATH: Path = (
    Path(__file__).resolve().parents[2] / "corpus" / "vocab" / "bach_gestures.yaml"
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


def _sixteenth_rhythm(name: str, rhythm: object) -> tuple[Fraction, ...] | None:
    """Parse a head's rhythm defensively (mined YAML is assumed faulty); return
    the Fractions iff every note is a running 16th, else None (a non-match, not a
    fault -- a slower head is simply skipped)."""
    assert isinstance(rhythm, list) and rhythm, (
        f"head {name!r}: rhythm must be a non-empty list, got {rhythm!r}"
    )
    assert all(isinstance(s, str) for s in rhythm), (
        f"head {name!r}: rhythm entries must be duration strings, got {rhythm!r}"
    )
    parsed = tuple(Fraction(s) for s in rhythm)
    return parsed if all(d == SIXTEENTH for d in parsed) else None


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
        assert isinstance(g, dict), f"{_VOCAB_PATH}: gesture {name!r} must be a mapping, got {g!r}"
        if g.get("archetype") != "triadic":
            continue
        rhythm = _sixteenth_rhythm(name, g.get("rhythm"))
        if rhythm is None:
            continue
        notes = g.get("notes")
        ivs = g.get("intervals_raw")
        assert isinstance(notes, int), f"head {name!r}: notes must be an int, got {notes!r}"
        assert (isinstance(ivs, list) and all(isinstance(v, int) for v in ivs)
                and len(ivs) + 1 == len(rhythm)), (
            f"head {name!r}: intervals_raw must be {len(rhythm) - 1} ints, got {ivs!r}"
        )
        heads.append(HeadGesture(
            name=name, notes=notes, intervals_raw=tuple(ivs), rhythm=rhythm,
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


def leaping_head(template: HeadGesture, reg: RegisterProfile) -> HeadGesture:
    """A wide up-then-down ARCH twin of ``template`` (the Rameau ``pedal_leap``
    low carrier): the same ``notes`` and ``rhythm``, the ``name`` suffixed
    ``_leap``, but every ``intervals_raw`` entry replaced by a leap whose
    magnitude is ``reg.leap_threshold`` -- so ``ride_figure`` reads each as a
    genuine move (``abs(iv) >= leap_threshold``) and steps ``reg.leap_reach``
    chord-tone rungs per interval. The first half of the entries ascend, the
    second half descend, so the low voice sweeps up ~2 octaves of chord tones
    then arches back. Deterministic (A005); no clamp on the seat -- the ladder
    ends bound the reach in ``ride_figure``."""
    n: int = len(template.intervals_raw)
    assert n >= 1, (
        f"leaping_head needs a template with >= 1 interval, got {template!r}"
    )
    half: int = (n + 1) // 2
    ivs: tuple[int, ...] = tuple(
        reg.leap_threshold if i < half else -reg.leap_threshold for i in range(n)
    )
    return HeadGesture(
        name=template.name + "_leap", notes=template.notes,
        intervals_raw=ivs, rhythm=template.rhythm,
    )
