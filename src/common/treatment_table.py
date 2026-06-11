"""Loader for data/treatments/treatments.yaml (v1_4 M7, OD-6: wire).

The treatment parameter table's live semantics were duplicated as
inline renderer constants (fragmentation head size, follower delay,
the dominant pedal's type) — one source was bound to drift (L017).
The renderers now read the file; the duplicated literals are gone.

Entries inherit from the `_default` mapping; `bar_treatments` is the
POC-era phrase machinery and is exposed raw (no inheritance) for any
future consumer.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

_TREATMENTS_PATH: Path = (
    Path(__file__).resolve().parents[2]
    / "data" / "treatments" / "treatments.yaml"
)

_cache: dict | None = None


def _load() -> dict:
    global _cache
    if _cache is not None:
        return _cache
    assert _TREATMENTS_PATH.exists(), (
        f"treatments table not found: {_TREATMENTS_PATH}"
    )
    with _TREATMENTS_PATH.open(encoding="utf-8") as fh:
        doc: object = yaml.safe_load(fh)
    assert isinstance(doc, dict) and "_default" in doc, (
        f"{_TREATMENTS_PATH.name} must be a mapping with a _default entry"
    )
    _cache = doc
    return doc


def load_treatment(name: str) -> dict:
    """One treatment's parameters, _default-inherited."""
    doc: dict = _load()
    assert name in doc and name not in ("_default", "bar_treatments"), (
        f"unknown treatment {name!r} in {_TREATMENTS_PATH.name}"
    )
    merged: dict = dict(doc["_default"])
    entry: object = doc[name]
    assert isinstance(entry, dict), f"treatment {name!r} must be a mapping"
    merged.update(entry)
    return merged


def _fraction(value: object, context: str) -> Fraction:
    if isinstance(value, int):
        return Fraction(value)
    assert isinstance(value, str) and "/" in value, (
        f"{context}: expected a fraction string like '1/8', got {value!r}"
    )
    num, den = value.split("/", maxsplit=1)
    return Fraction(int(num), int(den))


def fragment_head_size() -> int:
    """Fragmentation head note count (was FRAGMENT_NOTES = 4)."""
    t: dict = load_treatment(name="fragmentation")
    size: object = t["soprano_transform_params"].get("size")
    assert isinstance(size, int) and size >= 1, (
        f"fragmentation soprano head size must be a positive int, "
        f"got {size!r}"
    )
    return size


def fragment_follower_delay() -> Fraction:
    """Fragmentation follower entry delay (was 1/8 inline)."""
    t: dict = load_treatment(name="fragmentation")
    return _fraction(value=t["bass_delay"], context="fragmentation bass_delay")


def pedal_type(name: str) -> str:
    """The pedal treatment's type: 'dominant' or 'tonic'."""
    t: dict = load_treatment(name=name)
    ptype: object = t.get("pedal_type")
    assert ptype in ("dominant", "tonic"), (
        f"treatment {name!r}: pedal_type must be 'dominant' or 'tonic', "
        f"got {ptype!r}"
    )
    assert t.get("bass_source") == "pedal", (
        f"treatment {name!r}: a pedal treatment's bass_source must be "
        f"'pedal', got {t.get('bass_source')!r}"
    )
    return str(ptype)
