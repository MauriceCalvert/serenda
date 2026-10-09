"""The mined SLICES a brief may name for the woven fugue's variation hooks (`restatement_variation`, read by
`planner.entry_variation`, `entry_pairs`, `key_arrivals` and `episode_variation`): each
`data/mined/<folder>/fugue_ideas.yaml` names its own slice in its `slice:` field (the miner's), so a new slice is a
mined file, never a code change. Split out of `paired_ideas.paired_rules` at the M008 gate.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from paired_ideas.paired_rules import MINED_DIR as _MINED
from paired_ideas.paired_rules import RULES_FILE


@lru_cache(maxsize=1)
def slice_folders() -> dict[str, Path]:
    """Every mined slice -> its folder, read off each ideas file's own `slice:`. Two folders naming one slice are
    refused: a brief's name would read either."""
    out: dict[str, Path] = {}
    for path in sorted(_MINED.glob(f"*/{RULES_FILE}")):
        name: object = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("slice")
        assert isinstance(name, str) and name, f"{path}: names no `slice:`; its miner writes one -- regenerate it"
        assert name not in out, f"{path} and {out.get(name)} both name the slice {name!r}"
        out[name] = path.parent
    return out


def slice_path(slice_name: str) -> Path:
    """The mined ideas file of the slice a brief names; an unknown name is refused, naming the slices there are."""
    folders: dict[str, Path] = slice_folders()
    assert slice_name in folders, (
        f"restatement_variation {slice_name!r} names no mined slice; one of {sorted(folders)}")
    return folders[slice_name] / RULES_FILE
