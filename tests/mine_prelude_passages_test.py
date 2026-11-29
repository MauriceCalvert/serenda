"""The M0 passage miner's predicates (`tools/research/mine_prelude_passages.py`, violin_prelude.md S13.4).

Pure: synthetic bars, no corpus. Each predicate ships what it must accept and what it must reject. The pin
fixture is BWV 1006/1 bars 18-21 as the corpus sounds them (the open E5 on the second 16th of every beat
against a walker), so the pin reading is held to the passage S11.4 names.
"""
from __future__ import annotations

import importlib
from fractions import Fraction
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parents[1] / "tools"
_SIXTEENTH = Fraction(1, 16)


@pytest.fixture
def miner(monkeypatch):
    monkeypatch.syspath_prepend(str(_TOOLS))
    return importlib.import_module("mine_prelude_passages")


def _bar(miner, bar: int, pitches: list[int]):
    figures = importlib.import_module("mine_cello_prelude_figures")
    return [figures.Event(onset=Fraction(i, 16), bar=bar, pitches=(p,), ioi=_SIXTEENTH)
            for i, p in enumerate(pitches)]


_BWV1006_18_21 = [
    [80, 76, 80, 75, 80, 76, 80, 75, 80, 76, 80, 75],
    [80, 76, 80, 74, 80, 76, 80, 74, 80, 76, 80, 74],
    [81, 76, 81, 73, 81, 76, 81, 73, 81, 76, 81, 73],
    [81, 76, 81, 71, 81, 76, 81, 71, 81, 76, 81, 71],
]


def check_figure_reads_ranks_in_the_bars_chord(miner):
    bar = _bar(miner, 1, [55, 71, 67, 62, 71, 67, 62, 67, 71, 62, 67, 62])
    assert miner.figure_of(bar, _SIXTEENTH, Fraction(3, 4)) == (0, 3, 2, 1, 3, 2, 1, 2, 3, 1, 2, 1)


def check_figure_refuses_a_bar_that_is_not_running(miner):
    short = _bar(miner, 1, [55, 71, 67])
    assert miner.figure_of(short, _SIXTEENTH, Fraction(3, 4)) is None


def check_pin_accepts_bachs_bariolage(miner):
    bars = [_bar(miner, 18 + i, p) for i, p in enumerate(_BWV1006_18_21)]
    assert miner.pinned(bars)


def check_pin_refuses_a_held_repeat_and_a_moving_fall(miner):
    repeat = [_bar(miner, 1 + i, _BWV1006_18_21[0]) for i in range(3)]
    assert not miner.pinned(repeat), "every position holding is a repeat, not a pin"
    fall = [_bar(miner, 1 + i, [p + 2 * i for p in _BWV1006_18_21[0]]) for i in range(3)]
    assert not miner.pinned(fall), "a figure transposed bar by bar holds no pitch"


def check_beat_figures_write_each_beat_in_the_bars_chord(miner):
    assert miner.beat_figures((0, 3, 2, 1, 3, 2, 1, 2, 3, 1, 2, 1)) == ["4:0321", "4:3212", "4:3121"]
    assert miner.beat_figures((0, 1, 2)) == []


def check_a_pool_option_needs_two_pieces(miner):
    got = miner.pool({"1006": [5, 5], "1007": [5], "1012": [4]})
    assert got["options"] == [{"value": 5, "witnesses": ["BWV 1006/1", "BWV 1007/1"]}]
    assert got["single"] == [{"value": 4, "witness": "BWV 1012/1"}]
    lone = miner.pool({"1006": [8, 8]})
    assert lone["options"] == [], "two passages of one movement are one witness (S6.3)"


def check_tonic_reads_flats_and_sharps(miner):
    assert miner.tonic_pc("G major") == 7
    assert miner.tonic_pc("E" + chr(0x266D) + " major") == 3   # the corpus's own flat glyph
    assert miner.tonic_pc("F# minor") == 6
    with pytest.raises(AssertionError):
        miner.tonic_pc("major")
