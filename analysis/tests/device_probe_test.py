"""Falsifiable guards for device-analyser Part-1 DECORATE (device_probe).

BWV846 (bach.db piece 1744) is the worst case: tNote.bar stores 145 for a ~35-bar
piece (finding #0155), and a stray out-of-range G9 marker note would hijack the
naive "final bass = tonic" key inference (yielding G instead of C). Both tests fail
if either fix regresses -- i.e. they reject the pre-fix behaviour.
"""
from __future__ import annotations

from analysis.device.device_probe import decorate, guess_key
from analysis.io.corpus_reader import load_piece, open_ro

_BWV846 = 1744  # bach.db piece id: WTC I, Prelude 1 in C major


def check_guess_key_ignores_out_of_range_marker(bach_db) -> None:
    """BWV846 closes on C; a stray G9 marker must not make the tonic G major."""
    conn = open_ro(bach_db)
    tonic, mode = guess_key(load_piece(conn, _BWV846).rows)
    assert (tonic, mode) == ("C", "major"), f"expected C major, got {tonic} {mode}"


def check_decorate_rebars_corrupt_bwv846(bach_db) -> None:
    """The corrupt tNote.bar (145) must be re-barred to the real ~35 bars (< 60),
    with no phantom 'bar 145' block."""
    conn = open_ro(bach_db)
    txt = decorate(conn, _BWV846, "C", "major")
    first = txt.splitlines()[0]
    assert first.startswith("# piece 1744  tonic C major  bars "), first
    n_bars = txt.count("-- bar")
    assert 20 <= n_bars < 60, f"phantom bars: {n_bars} (rebar regressed?)"
    assert "-- bar 145" not in txt, "phantom bar 145 present: rebar regressed"


def check_decorate_excludes_out_of_range_notes(bach_db) -> None:
    """No token should sound above C8 (the G9 marker must be filtered from the surface)."""
    conn = open_ro(bach_db)
    txt = decorate(conn, _BWV846, "C", "major")
    assert "G9:" not in txt and "A9:" not in txt, "out-of-range marker note leaked into the surface"
