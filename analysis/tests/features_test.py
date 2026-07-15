"""Smoke tests for the relocated feature extractor (analysis_harness.md move B):
it runs over a work-set through the shared reader and produces sane per-piece rows."""
from __future__ import annotations

import pytest

from analysis.io.corpus_reader import open_ro
from analysis.features.features import features
from analysis.io.worksets import load_workset, select_workset, workset_path


def _telemann(db: str):
    ws = load_workset(workset_path("telemann_fantaisie"))
    conn = open_ro(db)
    return ws, conn, select_workset(conn, ws)


def check_features_over_telemann(telemann_db) -> None:
    ws, conn, chosen = _telemann(telemann_db)
    assert len(chosen) == 25
    feats = [features(conn, i, pid, roles=ws.voice_roles) for i, pid in sorted(chosen.items())]
    assert len(feats) == 25
    f = feats[0]
    assert f.total_notes > 0 and f.voices >= 1 and f.rh_onsets > 0
    assert "/" in f.metre
    assert 0.0 <= f.homorhythm <= 1.0
    assert f.dur_profile and abs(sum(f.dur_profile.values()) - 1.0) < 0.05


def check_features_whole_piece_ge_opening(telemann_db) -> None:
    ws, conn, chosen = _telemann(telemann_db)
    pid = min(chosen.values())
    opening = features(conn, 0, pid, limit=128)
    whole = features(conn, 0, pid, limit=0)
    assert whole.total_notes >= opening.total_notes


def check_unknown_voice_roles_throws(telemann_db) -> None:
    ws, conn, chosen = _telemann(telemann_db)
    with pytest.raises(AssertionError):
        features(conn, 0, min(chosen.values()), roles="satb_4part")
