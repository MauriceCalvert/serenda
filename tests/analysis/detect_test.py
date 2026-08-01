"""Falsifiable guards for the DETECT pass (item 3): figures reuse the item-1 partition; devices and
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


_MULTI = """# piece 997  tonic C major  bars 4  voices 2

-- bar  1  harm 1:M|1:M  n=[4, 1] --
  S: C5:1:16:= E5:3:16:= G5:5:16:= C6:1:16:=
  B: C3:1:2:=

-- bar  2  harm 1:M|1:M  n=[1, 4] --
  S: C5:1:2:=
  B: C3:1:16:= E3:3:16:= G3:5:16:= C4:1:16:=

-- bar  3  harm 5:M|5:M  n=[4, 4] --
  S: G5:5:16:= B5:7:16:= D6:2:16:= G6:5:16:=
  B: G3:5:16:= B3:7:16:= D4:2:16:= G4:5:16:=

-- bar  4  harm 1:M|1:M  n=[4, 4] --
  S: C6:1:16:= E6:3:16:= G6:5:16:= C7:1:16:=
  B: C4:1:16:= E4:3:16:= G4:5:16:= C5:1:16:=
"""

_BRAID = """# piece 996  tonic C major  bars 2  voices 2

-- bar  1  harm 1:M|1:M  n=[4, 1] --
  S: C5:1:16:= E5:3:16:= G5:5:16:= C6:1:16:=
  B: C3:1:1:=

-- bar  2  harm 1:M|1:M  n=[4, 1] --
  S: E5:3:16:= G5:5:16:= C6:1:16:= E6:3:16:=
  B: C3:1:1:=
"""

# Bars 2-3 sound the raised 4th (D major = V/V) resolving onto G: two bars tonicising the
# dominant, which is the sustained shift `detect_pass.md` S3 specifies. Bar 4 is home again.
_MODULATE = """# piece 995  tonic C major  bars 4  voices 1

-- bar  1  harm 1:M|1:M  n=[4] --
  S: C4:1:16:= E4:3:16:= G4:5:16:= C5:1:16:=

-- bar  2  harm 2:M|5:M  n=[8] --
  S: D4:2:16:= F#4:#4:16:= A4:6:16:= D5:2:16:= G4:5:16:= B4:7:16:= D5:2:16:= G5:5:16:=

-- bar  3  harm 2:M|5:M  n=[8] --
  S: D5:2:16:= F#5:#4:16:= A5:6:16:= D6:2:16:= G5:5:16:= B5:7:16:= D6:2:16:= G6:5:16:=

-- bar  4  harm 1:M|1:M  n=[4] --
  S: C5:1:1:= E5:3:1:= G5:5:1:= C6:1:1:=
"""

# The SAME tonicisation, one bar of it. A single applied-dominant bar is the corpus's single
# most common key area (38.4% of tKeyArea rows are one bar long) and is NOT a modulation.
_TOUCH = """# piece 994  tonic C major  bars 4  voices 1

-- bar  1  harm 1:M|1:M  n=[4] --
  S: C4:1:16:= E4:3:16:= G4:5:16:= C5:1:16:=

-- bar  2  harm 2:M|5:M  n=[8] --
  S: D4:2:16:= F#4:#4:16:= A4:6:16:= D5:2:16:= G4:5:16:= B4:7:16:= D5:2:16:= G5:5:16:=

-- bar  3  harm 1:M|1:M  n=[4] --
  S: C5:1:16:= E5:3:16:= G5:5:16:= C6:1:16:=

-- bar  4  harm 1:M|1:M  n=[4] --
  S: C5:1:1:= E5:3:1:= G5:5:1:= C6:1:1:=
"""


# A minor with its HARMONIC dominant (E major, raised G#) and its natural subtonic (G major).
# Both belong to the one key -- pooling the natural and harmonic forms is what stops every
# dominant in a minor movement reading as a modulation to the dominant.
_MINOR_HOME = """# piece 993  tonic A minor  bars 4  voices 1

-- bar  1  harm 1:m|1:m  n=[4] --
  S: A4:1:16:= C5:b3:16:= E5:5:16:= A5:1:16:=

-- bar  2  harm 5:M|5:M  n=[4] --
  S: E4:5:16:= G#4:7:16:= B4:2:16:= E5:5:16:=

-- bar  3  harm 5:M|5:M  n=[4] --
  S: B4:2:16:= G#4:7:16:= E4:5:16:= B3:2:16:=

-- bar  4  harm b7:M|1:m  n=[4] --
  S: G4:b7:1:= B4:2:1:= D5:4:1:= A4:1:1:=
"""


def _dev(piece: dict, name: str) -> set:
    for e in piece["devices"]:
        if e["name"] == name:
            return parse_bars(e["bars"])
    return set()


def check_detect_emits_the_discovery_schema() -> None:
    p = detect_piece(parse(_SOLO))
    assert set(p) == {"piece_id", "mode", "tonic", "voices", "figures", "devices", "rules"}
    for e in p["figures"] + p["devices"]:
        assert {"name", "bars"} <= set(e)


def check_detect_solo_and_final_close() -> None:
    p = detect_piece(parse(_SOLO))
    assert _dev(p, "D.solo") == {1, 2, 3, 4}             # one sounding voice throughout
    assert 4 in _dev(p, "D.close")                       # the final cadence includes the last bar


def check_detect_figures_arpeggio_and_hold() -> None:
    names = {e["name"] for e in detect_piece(parse(_SOLO))["figures"]}
    assert "F.arpeggio" in names                         # chord-tone leaps (bars 1-3)
    assert "F.hold" in names                             # bar 4 whole notes


def check_detect_descending_fifths_sequence() -> None:
    """Roots 1,4,7,3 = a descending-fifths circle (constant diatonic step) -> D.sequence.down."""
    down = _dev(detect_piece(parse(_SEQ)), "D.sequence.down")
    assert len(down) >= 3, f"a 4-bar circle-of-fifths must read as a sequence, got {down}"


def check_detect_moto_and_metric_rules() -> None:
    names = {e["name"] for e in detect_piece(parse(_SOLO))["rules"]}
    assert "R.metricConsonance" in names                 # every downbeat is a chord tone here


def check_detect_trade_when_two_voices_run() -> None:
    """Bars 3-4 have both voices running the fast subdivision -> the traded texture; bars 1-2 (one
    runs, one holds) do not."""
    assert _dev(detect_piece(parse(_MULTI)), "D.trade") == {3, 4}


def check_detect_imitate_head_restated() -> None:
    """The bass restates the soprano head's contour -> a lagged imitation entry."""
    assert 2 in _dev(detect_piece(parse(_MULTI)), "D.imitate")


def check_detect_single_voice_has_no_trade() -> None:
    """A single-voice piece has no 2nd voice to trade with -> no D.trade (honest scoping)."""
    assert _dev(detect_piece(parse(_SOLO)), "D.trade") == set()


def check_detect_role_braid_rule() -> None:
    """Every bar pairs a running soprano with a held bass -> R.roleBraid."""
    names = {e["name"] for e in detect_piece(parse(_BRAID))["rules"]}
    assert "R.roleBraid" in names


def check_detect_modulate_sustained_tonicisation() -> None:
    """A key-area shift held for MODULATE_MIN_BARS bars IS a modulation (#0231 fixture 2)."""
    assert _dev(detect_piece(parse(_MODULATE)), "D.modulate") == {2, 3}


def check_detect_modulate_rejects_a_single_bar_touch() -> None:
    """The same tonicisation held ONE bar is a passing touch, not a modulation."""
    assert _dev(detect_piece(parse(_TOUCH)), "D.modulate") == set()


def check_detect_modulate_silent_in_one_key() -> None:
    """A piece that never leaves its key emits NO D.modulate (#0231 fixture 1). This rejects the
    plausible-but-wrong detector that treats a bare dominant bar as tonicising the dominant:
    _SOLO is I-V-V-I, so a symmetric 'the local key must sound its own tonic triad' rule labels
    bars 2-3 a modulation to G. Home only has to EXPLAIN a bar to keep it."""
    assert _dev(detect_piece(parse(_SOLO)), "D.modulate") == set()
    assert _dev(detect_piece(parse(_SEQ)), "D.modulate") == set()


def check_detect_modulate_pools_the_minor_dominant_forms() -> None:
    """REJECT: a minor movement sounding its HARMONIC dominant (raised leading tone) and its
    NATURAL subtonic is in one key throughout. Splitting the two minor forms would read bars
    2-3 as a modulation to the dominant -- in Bach's minor that is most of the corpus."""
    assert _dev(detect_piece(parse(_MINOR_HOME)), "D.modulate") == set()
