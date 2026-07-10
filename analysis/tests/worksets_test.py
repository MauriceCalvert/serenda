"""Falsifiable tests for work-set selection (analysis_harness.md move A, S3.3)."""
from __future__ import annotations

import os
import sqlite3
import sys

import pytest

from analysis.worksets import Workset, _sort_key, load_workset, select_workset

_WS_DIR = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "data", "worksets"))
_EXTRACT_DIR = os.path.normpath(os.path.join(
    os.path.dirname(__file__), "..", "..", "docs", "Tier3_Design",
    "telemann_fantaisie_analysis"))


def check_load_shipped_worksets() -> None:
    tel = load_workset(os.path.join(_WS_DIR, "telemann_fantaisie.yaml"))
    assert tel.name == "telemann_fantaisie" and tel.db == "telemann.db"
    assert tel.tiebreak == ("most_tracks", "prefer_named", "max_id")
    bach = load_workset(os.path.join(_WS_DIR, "bach_concerto.yaml"))
    assert bach.pieces == (1241, 1249, 1252, 1257, 1260, 1264, 1697)


def check_load_workset_rejects_empty(tmp_path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("name: x\ndb: y.db\n", encoding="utf-8")  # neither patterns nor pieces
    with pytest.raises(AssertionError):
        load_workset(str(bad))


def check_sort_key_full_tiebreak() -> None:
    ws = Workset(name="w", db="d",
                 tiebreak=("most_tracks", "prefer_named", "max_id"), named_token="Named")
    named = _sort_key({"Tracks": 2, "sourceFile": "Named x", "ID": 5}, ws)
    unnamed = _sort_key({"Tracks": 2, "sourceFile": "other", "ID": 9}, ws)
    assert named > unnamed          # same tracks -> named wins over the higher id
    lo = _sort_key({"Tracks": 2, "sourceFile": "Named a", "ID": 3}, ws)
    hi = _sort_key({"Tracks": 2, "sourceFile": "Named b", "ID": 7}, ws)
    assert hi > lo                  # same tracks + named -> max id wins


def check_select_reproduces_canonical_set(telemann_db) -> None:
    if _EXTRACT_DIR not in sys.path:
        sys.path.insert(0, _EXTRACT_DIR)
    from extract_features import canonical_set  # the golden the port must reproduce

    conn = sqlite3.connect(f"file:{telemann_db}?mode=ro", uri=True)
    ws = load_workset(os.path.join(_WS_DIR, "telemann_fantaisie.yaml"))
    got = select_workset(conn, ws)
    assert got == canonical_set(conn)
    assert len(got) == 25


def check_empty_match_throws(telemann_db) -> None:
    conn = sqlite3.connect(f"file:{telemann_db}?mode=ro", uri=True)
    ws = Workset(name="nomatch", db="telemann.db", index_patterns=(r"ZZZ(\d+)ZZZ",))
    with pytest.raises(AssertionError):
        select_workset(conn, ws)
