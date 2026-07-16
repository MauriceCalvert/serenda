"""Falsifiable guards for the structured decorated-.txt reader (decorated_read)."""
from __future__ import annotations

import pytest

from analysis.device.decorated_read import parse

_TEXT = """# piece 1744  tonic C major  bars 2  voices 2

-- bar  1  harm 1:M|1:M  n=[2, 1] --
  S: A#4:b6:16:=P C5:1:8.:x~
  B: D3:1:2:=s

-- bar  2  harm 5:M|5:M  n=[1] --
  S: G4:5:32:=
"""


def check_header_and_shape() -> None:
    p = parse(_TEXT)
    assert (p.piece_id, p.tonic, p.mode, p.n_voices) == (1744, "C", "major", 2)
    assert set(p.bars) == {1, 2}
    assert set(p.bars[1]) == {"S", "B"}


def check_token_fields() -> None:
    p = parse(_TEXT)
    a = p.bars[1]["S"][0]                                 # A#4:b6:16:=P
    assert (a.midi, a.rhy_denom, a.dotted, a.chordtone, a.susp) == (70, 16, False, True, False)
    c = p.bars[1]["S"][1]                                 # C5:1:8.:x~  (dotted 8th, NCT)
    assert (c.midi, c.rhy_denom, c.dotted, c.chordtone) == (72, 8, True, False)
    b = p.bars[1]["B"][0]                                 # D3:1:2:=s  (suspension flag)
    assert (b.midi, b.rhy_denom, b.susp) == (50, 2, True)
    assert p.bars[2]["S"][0].rhy_denom == 32


def check_harm_labels_captured() -> None:
    p = parse(_TEXT)
    assert p.harm[1] == ("1:M", "1:M")                   # both half-bars, from '-- bar 1 harm 1:M|1:M'
    assert p.harm[2] == ("5:M", "5:M")


def check_rejects_headerless_text() -> None:
    """A text with no piece header is a hard error (fail loud, not silent empty)."""
    with pytest.raises(AssertionError):
        parse("-- bar 1 --\n  S: C4:1:16:=\n")
