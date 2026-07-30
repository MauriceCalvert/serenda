"""Smoke test for the relocated whole-piece form digest (analysis_harness.md move B)
plus a regression guard that the digest re-bars over the corrupt tNote.bar (#0155)."""
from __future__ import annotations

import re

from analysis.io.corpus_reader import open_ro
from analysis.form.form_digest import digest


def check_digest_over_telemann(telemann_db) -> None:
    conn = open_ro(telemann_db)
    pid = int(conn.execute("SELECT MIN(ID) FROM vPiece").fetchone()[0])
    text = digest(conn, 1, pid)
    assert text.startswith("### Piece 1")
    assert "TONAL PATH" in text and "CADENCE / ARREST" in text
    assert text.count("\n") > 8            # header + several window lines + footer
    assert any(line.startswith("b1 ") for line in text.splitlines())


def check_digest_rebars_corrupt_wtc_piece(bach_db) -> None:
    # BWV846 (WTC1 C major): the corpus tNote.bar tops out at 145 for a ~35-bar
    # piece (a stray pitch-127 end-marker + a rogue 1/4 time-sig). The digest must
    # report the DERIVED bar count and carry no phantom b145 window. This FAILS if
    # the digest reverts to trusting tNote.bar.
    #
    # Stays on the RETIRED bach.db deliberately (a read, which S12 still permits): the
    # corrupt bar numbering is the defect under test, and canonical.db rebars from its
    # MIDI-authoritative tTimeSignature, so moving this check there would make it vacuous.
    conn = open_ro(bach_db)
    pid = conn.execute(
        "SELECT ID FROM vPiece WHERE sourceFile LIKE '%Well_tempered%' "
        "AND sourceFile LIKE '%BWV846 - 1.Prelude%' ORDER BY ID").fetchone()
    assert pid is not None, "BWV846 prelude not found in bach.db"
    text = digest(conn, 846, int(pid[0]))
    bars = int(re.search(r"\| (\d+) bars \|", text).group(1))
    assert bars < 60, f"digest still trusts corrupt bar: reports {bars} bars (expect ~35)"
    assert "b145" not in text, "a phantom trailing window survived the re-bar"
    # the true final cadence/arrest is the real last bar, not bar 145
    assert "b145" not in text.split("CADENCE / ARREST")[1]
