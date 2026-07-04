"""YAML loader for rhythm transform specs.

See docs/Tier4_Specs/rhythm_transform.md.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml

from episode.rhythm_transform_types import TransformSpec

_DEFAULT_YAML: Path = (
    Path(__file__).resolve().parents[2] / "data" / "episode" / "rhythm_transforms.yaml"
)


def load_transforms(
    path: Path | None = None,
) -> list[TransformSpec]:
    """Load transform specs from YAML.  Default: data/episode/rhythm_transforms.yaml."""
    resolved: Path = path if path is not None else _DEFAULT_YAML
    assert resolved.exists(), f"rhythm_transforms YAML not found: {resolved}"

    with open(resolved, encoding="utf-8") as fh:
        raw: dict = yaml.safe_load(fh)

    assert isinstance(raw, dict) and "transforms" in raw, (
        f"YAML at {resolved} must have a top-level 'transforms' key"
    )
    entries: list = raw["transforms"]
    assert isinstance(entries, list) and len(entries) > 0, (
        f"YAML 'transforms' must be a non-empty list"
    )

    specs: list[TransformSpec] = []
    for i, entry in enumerate(entries):
        assert isinstance(entry, dict), (
            f"transforms[{i}] must be a mapping, got {type(entry).__name__}"
        )
        for key in ("name", "type", "subdivisions", "subdivision_pattern",
                     "min_input_duration", "weight", "scope"):
            assert key in entry, (
                f"transforms[{i}] ('{entry.get('name', '?')}'): missing key '{key}'"
            )

        mid_str: str = str(entry["min_input_duration"])
        assert "/" in mid_str, (
            f"transforms[{i}] ('{entry['name']}'): min_input_duration "
            f"'{mid_str}' must be a fraction string like '1/8'"
        )
        num_s, den_s = mid_str.split("/", maxsplit=1)
        mid: Fraction = Fraction(int(num_s), int(den_s))

        subs_raw: list = entry["subdivisions"]
        assert isinstance(subs_raw, list), (
            f"transforms[{i}] ('{entry['name']}'): subdivisions must be a list"
        )

        specs.append(TransformSpec(
            name=str(entry["name"]),
            type=str(entry["type"]),
            subdivisions=tuple(int(s) for s in subs_raw),
            subdivision_pattern=str(entry["subdivision_pattern"]),
            min_input_duration=mid,
            weight=float(entry["weight"]),
            scope=str(entry["scope"]),
        ))

    return specs
