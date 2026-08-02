"""Smoke test for the relocated whole-piece form digest (analysis_harness.md move B),
a regression guard that it re-bars over the corrupt tNote.bar (#0155), and the two
GREP-LEVEL reject fixtures for the markers deleted at #0257 and #0259.

Those two are grep-level because the defect was never numeric: the digest rendered an
uncalibrated flag as a named structural LAYER and `form.js` taught the agent to read it as
a phrase close and a da-capo. What has to be refused is the SENTENCE, and only a text
check reaches it. The old smoke test asserted the opposite -- `"CADENCE / ARREST" in text`
-- which is why it could never fail on a flag firing in 55.56% of windows.
"""
from __future__ import annotations

import re

from analysis.io.corpus_reader import open_ro
from analysis.form.form_digest import digest


def check_digest_over_telemann(telemann_db) -> None:
    conn = open_ro(telemann_db)
    pid = int(conn.execute("SELECT MIN(ID) FROM vPiece").fetchone()[0])
    text = digest(conn, 1, pid)
    assert text.startswith("### Piece 1")
    assert "TONAL PATH" in text
    assert text.count("\n") > 8            # header + several window lines + footer
    assert any(line.startswith("b1 ") for line in text.splitlines())
    # #0255 reject direction B: the LEGACY path must still read the header key and must NOT
    # throw. A fix that DEMANDED a corpus-stated key would break every legacy composer DB,
    # which is where `vPiece.InferPitch` really does exist -- and the digest must say what
    # that value is worth rather than presenting it as the corpus speaking.
    assert "LEGACY corpus" in text and "InferPitch" in text


def check_the_deleted_markers_stay_deleted(telemann_db) -> None:
    """REJECT fixtures for #0257 and #0259, both directions of each.

    MUST NOT contain: the CADENCE/ARREST line (an absolute half-note threshold knowing
    nothing of the bar -- 55.56% of 1,053 prelude windows, 88.6% in a >= 1.5-whole-note bar
    against 3.5% in a <= 0.5 one) or a `~bX` return marker (a 12-onset interval match that
    reported a da-capo in 21 of 77 preludes, BWV 846 among them).

    MUST still name where those questions ARE answered: deleting a bad answer and leaving
    silence is #0259's own Direction-2 objection, so the digest points at the Tier-2 report.

    Grep-level because the defect was never numeric -- the digest rendered an uncalibrated
    flag as a named structural LAYER and `form.js` taught the agent to read it as a phrase
    close and a da capo. The old smoke test asserted `"CADENCE / ARREST" in text`, which is
    why it could never fail on a flag firing in 55.56% of windows."""
    conn = open_ro(telemann_db)
    pid = int(conn.execute("SELECT MIN(ID) FROM vPiece").fetchone()[0])
    text = digest(conn, 1, pid)
    assert "CADENCE / ARREST" not in text
    assert "~b" not in text
    assert "tier2/" in text, "the digest must say where cadences and returns now live"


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
    # The tonal path has one entry per window, so a phantom b145 window would lengthen it.
    # (This used to read the CADENCE/ARREST line, deleted at #0257.)
    path = text.split("TONAL PATH")[1].split(":")[1].split()
    assert len(path) < 20, f"phantom windows survived: {len(path)} tonal-path entries"
