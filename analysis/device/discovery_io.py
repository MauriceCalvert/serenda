"""Shared IO for a workset's committed discovery + decorated artifacts (item 1 + item 3).

One home (L017) for reading `discovery/<workset>/discovery_raw.json` and the decorated `.txt`
set, used by the figure-recipe miner and the DETECT evaluator alike. IO shell (A008); the callers'
cores stay pure.
"""
from __future__ import annotations

import json
from pathlib import Path

from analysis.device.decorated_read import DecoratedPiece, parse

_PKG = Path(__file__).resolve().parent.parent            # analysis/


def workset_dir(workset: str) -> Path:
    return _PKG / "discovery" / workset


def load_decorated(workset: str) -> dict:
    """{piece_id: DecoratedPiece} parsed from the committed decorated `.txt` of a workset."""
    decos: dict = {}
    for f in sorted((workset_dir(workset) / "decorated").glob("*.txt")):
        deco = parse(f.read_text(encoding="utf-8"))
        decos[deco.piece_id] = deco
    return decos


def load_discovery(workset: str) -> list:
    """The model Part-2 discovery pieces of a workset (the DETECT ground truth)."""
    path = workset_dir(workset) / "discovery_raw.json"
    assert path.is_file(), f"discovery not found: {path} -- run the analyser discovery first"
    return json.loads(path.read_text(encoding="utf-8"))
