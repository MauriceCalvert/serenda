"""Falsifiable guards for the device-analyser bar-span helpers (device_bars)."""
from __future__ import annotations

from analysis.device.device_bars import (format_voice_bars, parse_bars, parse_voice_bars, span,
                                          total_bars)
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


def check_parse_voice_bars_keeps_voice_and_bar() -> None:
    assert parse_voice_bars("S:1-2,5;A:6") == [("S", 1), ("S", 2), ("S", 5), ("A", 6)]
    assert parse_voice_bars("1-34") == [(None, b) for b in range(1, 35)]


def check_parse_voice_bars_fixes_dropped_bars() -> None:
    """The three messy model formats the OLD parse_bars silently mangled (space-separated voice
    switch, digit-suffixed voice, a bare bar then a voice). Rejects the pre-fix dropped-bar bug:
    every asserted bar was LOST by the old regex."""
    assert parse_voice_bars("S:1,17 A:3") == [("S", 1), ("S", 17), ("A", 3)]
    assert parse_bars("S:1,17 A:3") == {1, 3, 17}          # old dropped 17 and 3
    assert parse_bars("B2:4-6") == {4, 5, 6}               # old dropped all (Bn: unmatched)
    assert parse_bars("17 A:3") == {3, 17}                 # old dropped both


def check_parse_bars_is_projection_of_voice_bars() -> None:
    """L017: parse_bars is exactly the bar-set projection of parse_voice_bars."""
    for s in ("S:1,17 A:3,19", "3,5,7-10", "B2:10;A:50", ""):
        assert parse_bars(s) == {b for _v, b in parse_voice_bars(s)}


def check_format_voice_bars_inverts_parse() -> None:
    """format_voice_bars is the inverse of parse_voice_bars (the DETECT pass emits with it)."""
    assert format_voice_bars([("S", 1), ("S", 2), ("S", 3), ("S", 5), ("A", 7)]) == "S:1-3,5;A:7"
    assert format_voice_bars([(None, 1), (None, 2), (None, 34)]) == "1-2,34"
    cells = [("S", 1), ("S", 2), ("A", 5)]
    assert set(parse_voice_bars(format_voice_bars(cells))) == set(cells)
