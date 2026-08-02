"""Smoke tests for the feature extractor (analysis_harness.md move B): it runs over a
canonical slice through the shared reader dispatch and produces sane per-piece rows.

Repointed from the deleted `telemann_fantaisie` work-set to `canonical.db` (S13): this
now exercises the canonical reader and catalogue selection as well as the features
themselves. Assertions are on COUNTS and ranges, never on movement ids -- ids are
reassigned by every corpus rebuild, which is exactly why the old work-sets died.
"""
from __future__ import annotations

import pytest

from analysis.features.features import features
from analysis.io.corpus_reader import open_ro
from analysis.io.selection import Slice, select_movements

# WTC I no. 1: prelude + fugue. Addressed by catalogue, so it survives a rebuild.
_SLICE = Slice(name="bwv846", catalog="BWV", numbers=(846,))


def _slice(db: str):
    conn = open_ro(db)
    return _SLICE, conn, select_movements(conn, _SLICE)


def check_features_over_a_canonical_slice(canonical_db) -> None:
    sl, conn, chosen = _slice(canonical_db)
    assert len(chosen) == 2, f"BWV 846 should be prelude + fugue, got {len(chosen)}"
    feats = [features(conn, i, pid, roles=sl.voice_roles) for i, pid in sorted(chosen.items())]
    f = feats[0]
    assert f.total_notes > 0 and f.voices >= 1 and f.treble_onsets > 0
    assert "/" in f.metre
    assert 0.0 <= f.homorhythm <= 1.0
    assert f.dur_profile and abs(sum(f.dur_profile.values()) - 1.0) < 0.05


def check_features_whole_piece_ge_opening(canonical_db) -> None:
    _sl, conn, chosen = _slice(canonical_db)
    pid = min(chosen.values())
    opening = features(conn, 0, pid, limit=128)
    whole = features(conn, 0, pid, limit=0)
    assert whole.total_notes >= opening.total_notes


def check_unknown_voice_roles_throws(canonical_db) -> None:
    """REJECT: a splitter name nothing implements. Silently falling back would emit a
    feature row whose voice split is not the one the caller asked for."""
    _sl, conn, chosen = _slice(canonical_db)
    with pytest.raises(AssertionError):
        features(conn, 0, min(chosen.values()), roles="satb_4part")
