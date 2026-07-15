"""Falsifiable guards for the device-analyser bar-span helpers (device_bars)."""
from __future__ import annotations

from analysis.device.device_bars import parse_bars, span, total_bars
from analysis.io.corpus_reader import open_ro

_BWV846 = 1744  # bach.db piece id: WTC I Prelude 1 in C (the #0155 corrupt-bar case)


def check_parse_bars_ranges_lists_and_voice_prefixes() -> None:
    assert parse_bars("3,5,7-10") == {3, 5, 7, 8, 9, 10}
    assert parse_bars("S:1,3; A:2") == {1, 2, 3}      # voice prefixes stripped
    assert parse_bars("") == set()


def check_parse_bars_drops_arrows() -> None:
    """Arrows are NOT a bar range and are dropped (documents the known limitation:
    a DETECT pass must emit 'a-b', never 'a->b')."""
    assert parse_bars("17->18") == set()


def check_span_is_min_max() -> None:
    assert span({"bars": "5,3,9-11"}) == (3, 11)
    assert span({"bars": ""}) is None


def check_total_bars_rebars_corrupt_bwv846(bach_db) -> None:
    """tNote.bar stores 145 for BWV846 (#0155); total_bars must derive the real ~37
    from offset+metre. Fails (rejects the pre-fix behaviour) if it returns ~145."""
    conn = open_ro(bach_db)
    n = total_bars(conn, _BWV846)
    assert 20 <= n < 60, f"total_bars(BWV846)={n}; expected ~37 (SELECT MAX(tNote.bar) regressed if ~145)"
