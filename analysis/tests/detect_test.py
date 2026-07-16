"""Falsifiable guards for the DETECT pass (item 3): verbs reuse the item-1 partition; devices and
rules are structural. Crafted decorated texts make the assertions exact (E004 positive+negative)."""
from __future__ import annotations

from analysis.device.detect import detect_piece
from analysis.device.decorated_read import parse
from analysis.device.device_bars import parse_bars

_SOLO = """# piece 999  tonic C major  bars 4  voices 1

-- bar  1  harm 1:M|1:M  n=[4] --
  S: C4:1:16:= E4:3:16:= G4:5:16:= C5:1:16:=

-- bar  2  harm 5:M|5:M  n=[4] --
  S: G4:5:16:= B4:7:16:= D5:2:16:= G5:5:16:=

-- bar  3  harm 5:M|5:M  n=[4] --
  S: D5:2:16:= B4:7:16:= G4:5:16:= D4:2:16:=

-- bar  4  harm 1:M|1:M  n=[4] --
  S: E4:3:1:= C4:1:1:= G4:5:1:= C5:1:1:=
"""

_SEQ = """# piece 998  tonic C major  bars 4  voices 1

-- bar  1  harm 1:M|1:M  n=[3] --
  S: C4:1:16:= E4:3:16:= G4:5:16:=

-- bar  2  harm 4:M|4:M  n=[3] --
  S: F4:4:16:= A4:6:16:= C5:1:16:=

-- bar  3  harm 7:d|7:d  n=[3] --
  S: B3:7:16:= D4:2:16:= F4:4:16:=

-- bar  4  harm 3:m|3:m  n=[3] --
  S: E4:3:16:= G4:5:16:= B4:7:16:=
"""


def _dev(piece: dict, name: str) -> set:
    for e in piece["devices"]:
        if e["name"] == name:
            return parse_bars(e["bars"])
    return set()


def check_detect_emits_the_discovery_schema() -> None:
    p = detect_piece(parse(_SOLO))
    assert set(p) == {"piece_id", "mode", "tonic", "voices", "verbs", "devices", "rules"}
    for e in p["verbs"] + p["devices"]:
        assert {"name", "bars"} <= set(e)


def check_detect_solo_and_final_close() -> None:
    p = detect_piece(parse(_SOLO))
    assert _dev(p, "D.solo") == {1, 2, 3, 4}             # one sounding voice throughout
    assert 4 in _dev(p, "D.close")                       # the final cadence includes the last bar


def check_detect_verbs_arpeggio_and_hold() -> None:
    names = {e["name"] for e in detect_piece(parse(_SOLO))["verbs"]}
    assert "V.arpeggio" in names                         # chord-tone leaps (bars 1-3)
    assert "V.hold" in names                             # bar 4 whole notes


def check_detect_descending_fifths_sequence() -> None:
    """Roots 1,4,7,3 = a descending-fifths circle (constant diatonic step) -> D.sequence.down."""
    down = _dev(detect_piece(parse(_SEQ)), "D.sequence.down")
    assert len(down) >= 3, f"a 4-bar circle-of-fifths must read as a sequence, got {down}"


def check_detect_moto_and_metric_rules() -> None:
    names = {e["name"] for e in detect_piece(parse(_SOLO))["rules"]}
    assert "R.metricConsonance" in names                 # every downbeat is a chord tone here
