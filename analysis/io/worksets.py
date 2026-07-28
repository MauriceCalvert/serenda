"""Work-set selection (analysis_harness.md move A): which pieces of a corpus DB
form an analysis set, and how to pick one encoding per index when the corpus holds
duplicate encodings. The composer-specific dedup that `extract_features.canonical_set`
hardcodes (the TWV-33 regex + prefer-most-tracks) becomes data:
`analysis/worksets/<name>.yaml`. A work-set is either a regex family (patterns +
tiebreak) or an ad-hoc explicit id list (the operator-picked set, e.g. seven concerti).
"""
from __future__ import annotations

import os
import re
import sqlite3
from dataclasses import dataclass

import yaml

# Declarative tiebreak table (A001): name -> key component computed from a vPiece row.
_KEY_FNS = {
    "most_tracks": lambda row, ws: int(row["Tracks"] or 0),
    "prefer_named": lambda row, ws: int(ws.named_token in (row["sourceFile"] or "")),
    "max_id": lambda row, ws: int(row["ID"]),
}
_TIEBREAKS = tuple(_KEY_FNS)


@dataclass(frozen=True)
class Workset:
    name: str
    db: str                              # '<composer>.db' under the corpus dir
    index_patterns: tuple[str, ...] = ()  # regexes over vPiece.sourceFile; group(1)=index
    tiebreak: tuple[str, ...] = ()       # ordered subset of _TIEBREAKS
    named_token: str = ""                # substring marking the 'named' encoding
    pieces: tuple[int, ...] = ()         # ad-hoc explicit ids (skips regex/dedup)
    voice_roles: str = "keyboard_2hand"  # how features.py splits voices (S10.3, ratified)


def load_workset(path: str) -> Workset:
    """Load + validate a descriptor; throw on a malformed file so a typo is obvious."""
    assert os.path.isfile(path), f"workset descriptor not found: {path!r}"
    with open(path, encoding="utf-8") as h:
        raw = yaml.safe_load(h)
    assert isinstance(raw, dict), f"workset {path}: expected a mapping"
    assert raw.get("name") and raw.get("db"), f"workset {path}: needs 'name' and 'db'"
    patterns = tuple(str(p) for p in (raw.get("index_patterns") or ()))
    pieces = tuple(int(p) for p in (raw.get("pieces") or ()))
    assert patterns or pieces, (
        f"workset {raw['name']}: give index_patterns (a regex family) or pieces "
        f"(an ad-hoc id list)")
    tiebreak = tuple(str(t) for t in (raw.get("tiebreak") or ()))
    bad = set(tiebreak) - set(_TIEBREAKS)
    assert not bad, f"workset {raw['name']}: unknown tiebreak {sorted(bad)}; use {_TIEBREAKS}"
    named = str(raw.get("named_token", ""))
    assert "prefer_named" not in tiebreak or named, (
        f"workset {raw['name']}: tiebreak 'prefer_named' needs a 'named_token'")
    return Workset(name=str(raw["name"]), db=str(raw["db"]), index_patterns=patterns,
                   tiebreak=tiebreak, named_token=named, pieces=pieces,
                   voice_roles=str(raw.get("voice_roles", "keyboard_2hand")))


def _index_of(source_file: str, patterns: tuple[str, ...]) -> int | None:
    for pat in patterns:
        m = re.search(pat, source_file)
        if m:
            return int(m.group(1))
    return None


def _sort_key(row: sqlite3.Row, ws: Workset) -> tuple[int, ...]:
    key = [_KEY_FNS[tb](row, ws) for tb in ws.tiebreak]
    key.append(int(row["ID"]))   # always a final deterministic tiebreak
    return tuple(key)


def select_workset(conn: sqlite3.Connection, ws: Workset) -> dict[int, int]:
    """{index -> chosen piece id}. Ad-hoc `pieces` map to themselves; a regex family
    dedups to one encoding per index by the tiebreak (highest key wins)."""
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    if ws.pieces:
        have = {int(r["ID"]) for r in cur.execute("SELECT ID FROM vPiece")}
        missing = [p for p in ws.pieces if p not in have]
        assert not missing, f"workset {ws.name}: pieces not in {ws.db}: {missing}"
        return {p: p for p in ws.pieces}
    cands: dict[int, list[tuple[tuple[int, ...], int]]] = {}
    for row in cur.execute("SELECT ID, sourceFile, Tracks FROM vPiece"):
        idx = _index_of(str(row["sourceFile"] or ""), ws.index_patterns)
        if idx is None:
            continue
        cands.setdefault(idx, []).append((_sort_key(row, ws), int(row["ID"])))
    assert cands, (f"workset {ws.name}: no vPiece.sourceFile matched "
                   f"{list(ws.index_patterns)} in {ws.db}")
    return {idx: max(c)[1] for idx, c in cands.items()}


def workset_path(name: str) -> str:
    """Resolve a work-set name to its descriptor under analysis/worksets/. This
    module lives in analysis/io/, so the descriptors are one level up."""
    here = os.path.dirname(os.path.abspath(__file__))
    return name if name.endswith(".yaml") else os.path.normpath(os.path.join(
        here, "..", "worksets", f"{name}.yaml"))


def default_corpus() -> str:
    """The corpus dir: $SERENDA_CORPUS, else <repo>/gestures/corpus (gitignored
    DBs). This module lives in analysis/io/, so the repo root is two levels up."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.environ.get("SERENDA_CORPUS") or os.path.normpath(
        os.path.join(here, "..", "..", "gestures", "corpus"))


# The DB filename the device/grammar tools read when no work-set names one. It is a
# DEFAULT, never a hardcode: every such tool takes --db, so another corpus can be
# addressed by its own name. Disguising one DB as another is the identity-shim that
# produced the 1282-piece hybrid of #0200 -- never rename a DB to satisfy a tool.
# NOTE (2026-07-28): bach.db is retired read-only and its mined artefacts are FROZEN
# (canonical_corpus_spec.md section 12) -- reads still work for provenance, but nothing may be
# REGENERATED from it; the default repoints to canonical.db when that corpus lands.
DEFAULT_DB = "bach.db"
