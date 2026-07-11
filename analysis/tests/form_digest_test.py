"""Smoke test for the relocated whole-piece form digest (analysis_harness.md move B)."""
from __future__ import annotations

from analysis.corpus_reader import open_ro
from analysis.form_digest import digest
from analysis.worksets import load_workset, select_workset, workset_path


def check_digest_over_telemann(telemann_db) -> None:
    ws = load_workset(workset_path("telemann_fantaisie"))
    conn = open_ro(telemann_db)
    pid = min(select_workset(conn, ws).values())
    text = digest(conn, 1, pid)
    assert text.startswith("### Piece 1")
    assert "TONAL PATH" in text and "CADENCE / ARREST" in text
    assert text.count("\n") > 8            # header + several window lines + footer
    assert any(line.startswith("b1 ") for line in text.splitlines())
