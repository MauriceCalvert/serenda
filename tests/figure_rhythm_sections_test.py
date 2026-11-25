"""The figure's sectional rhythm (planner.figure_rhythm_sections, planner.cell_beat_rhythm, the loader).

praeludium C/4099 (operator 2026-11-25, "boring, no rhythmic variety") ran one cell in one division for 16 bars.
These check that a section restates the head cell in its drawn one-beat rhythm, that the reduction keeps the
beat's first and last notes and lets the passing tones go (the first draft dropped the closing leap and repeated
the next anchor's pitch), that a cell which cannot carry a pattern is refused rather than bent, that sections
are whole blocks of at least the minimum, and that the loader REJECTS a defective grammar.
"""
from fractions import Fraction as F
from pathlib import Path

import pytest

import planner.figure_rhythm_load as load_mod
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.domain_figure_rhythm import FigureRhythmGrammar, FigureRhythmTreatment
from planner.cell_beat_rhythm import beat_rhythm_cell, beat_rhythm_kept
from planner.figure_rhythm_load import load_figure_rhythm
from planner.figure_rhythm_sections import _sections, stamp_figure_rhythm

_S = F(1, 16)
# praeludium C/4099's head: G C D E F B, six sixteenths, one 9/8 beat.
_HEAD = GestureCell(intervals=(-4, 1, 1, 1, -4), durations=(_S,) * 6)
_BEAT = F(3, 8)


def _grid(*, bars: int) -> HarmonicGrid:
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=F(9, 8) * b, end=F(9, 8) * (b + 1), local_key="C", function="T", numeral="I",
                     root_pc=0, chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(),
                     is_dominant_prep=False)
        for b in range(bars)))


def _span(*, start: int, bars: int, cell: GestureCell = _HEAD) -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=bars, from_key="C", progression=(1,) * bars, spun_cell=cell,
                          elaborate=True)


def check_long_tail_keeps_the_closing_leap():
    kept = beat_rhythm_kept(cell=_HEAD, pattern=(_S, _S, _S, _S, 2 * _S), beat=_BEAT)
    assert kept == [0, 1, 2, 4, 5], "the passing E goes; the closing leap note B stays"
    cell = beat_rhythm_cell(cell=_HEAD, kept=kept, pattern=(_S, _S, _S, _S, 2 * _S))
    assert cell.intervals == (-4, 1, 2, -4) and cell.durations == (_S, _S, _S, _S, 2 * _S)


def check_dotted_keeps_first_and_last_and_drops_passing_first():
    kept = beat_rhythm_kept(cell=_HEAD, pattern=(3 * _S, _S, 2 * _S), beat=_BEAT)
    assert kept == [0, 1, 5]


def check_a_cell_that_cannot_carry_is_refused():
    short = GestureCell(intervals=(2,), durations=(F(1, 4), F(1, 8)))        # two notes in a 3/8 beat
    assert beat_rhythm_kept(cell=short, pattern=(_S, _S, _S, _S, 2 * _S), beat=_BEAT) is None
    odd = GestureCell(intervals=(1, 1), durations=(_S, _S, _S))              # half a beat
    assert beat_rhythm_kept(cell=odd, pattern=(3 * _S, _S, 2 * _S), beat=_BEAT) is None


def check_sections_are_whole_blocks_of_at_least_the_minimum():
    blocks = [(1, 6, "D.trade"), (7, 9, "D.trade"), (16, 3, "D.sequence.down"), (19, 2, "D.sequence.up"),
              (21, 1, "D.sequence.up"), (22, 2, "D.solo"), (24, 2, "D.close")]
    spun = [_span(start=s, bars=n) for s, n, d in blocks if d != "D.close"]
    assert _sections(blocks=blocks, spun=spun, min_bars=4) == [(1, 6), (7, 15), (16, 20), (21, 23)]


def check_no_section_repeats_its_predecessor_and_the_opening_is_as_drawn():
    blocks = [(1, 4, "a"), (5, 4, "b"), (9, 4, "c"), (13, 4, "d")]
    spans = [_span(start=s, bars=n) for s, n, _d in blocks]
    out = stamp_figure_rhythm(spans=spans, blocks=blocks, grammar="sectional", metre=(9, 8), seed=4099,
                              grid=_grid(bars=16))
    assert out[0].spun_cell == _HEAD and out[0].figure_rhythm == "as_drawn"
    assert all(a.spun_cell != b.spun_cell for a, b in zip(out, out[1:]))
    assert all(sum(s.spun_cell.durations, F(0)) == _BEAT for s in out), "a treatment never changes the statement"


def check_a_genre_naming_no_grammar_is_untouched():
    spans = [_span(start=1, bars=4)]
    assert stamp_figure_rhythm(spans=spans, blocks=[(1, 4, "a")], grammar="", metre=(9, 8), seed=1,
                               grid=_grid(bars=4)) is spans


def check_the_committed_grammar_loads():
    g = load_figure_rhythm(name="sectional")
    assert g.opening == "as_drawn" and g.treatment("as_drawn").beats is None


@pytest.mark.parametrize("body, why", [
    ("min_section_bars: 4\nopening: as_drawn\ntreatments:\n  as_drawn: {weight: 1}\n"
     "  x: {weight: 1, beats: {'3/8': ['1/8', '1/8']}}\n", "pattern does not fill its beat"),
    ("min_section_bars: 4\nopening: as_drawn\ntreatments:\n  as_drawn: {weight: 1}\n"
     "  x: {weight: 1, beats: {'3/8': ['5/16', '1/16']}}\n", "5/16 is no note value"),
    ("min_section_bars: 4\nopening: missing\ntreatments:\n  as_drawn: {weight: 1}\n"
     "  x: {weight: 1, beats: {'3/8': ['1/8', '1/4']}}\n", "opening names no treatment"),
    ("min_section_bars: 4\nopening: as_drawn\ntreatments:\n  as_drawn: {weight: 1}\n", "one treatment only"),
    ("min_section_bars: 4\nopening: as_drawn\nextra: 1\ntreatments:\n  as_drawn: {weight: 1}\n"
     "  x: {weight: 1, beats: {'3/8': ['1/8', '1/4']}}\n", "unknown key"),
])
def check_the_loader_rejects_a_defective_grammar(tmp_path: Path, monkeypatch, body: str, why: str):
    (tmp_path / "bad.yaml").write_text(f"schema: figure_rhythm\nname: bad\n{body}", encoding="utf-8")
    monkeypatch.setattr(load_mod, "_DIR", tmp_path)
    monkeypatch.setattr(load_mod, "_CACHE", {})
    with pytest.raises(AssertionError):
        load_figure_rhythm(name="bad")


@pytest.mark.parametrize("name", ["../sectional", "..\\sectional", "..", ".", ""])
def check_the_loader_refuses_a_path_for_a_name(name: str):
    with pytest.raises(AssertionError):
        load_mod._load(name=name)


def check_the_domain_refuses_a_negative_weight_and_too_few_drawable():
    with pytest.raises(AssertionError):
        FigureRhythmTreatment(name="a", weight=-1, beats=None)
    with pytest.raises(AssertionError):   # one drawable treatment besides the opening cannot avoid a repeat
        FigureRhythmGrammar(name="g", min_section_bars=1, opening="a", treatments=(
            FigureRhythmTreatment(name="a", weight=0, beats=None),
            FigureRhythmTreatment(name="b", weight=1, beats={_BEAT: (_BEAT,)})))


def check_the_opening_cell_never_returns_when_its_weight_is_zero():
    blocks = [(1 + 4 * k, 4, "x") for k in range(6)]
    spans = [_span(start=s, bars=n) for s, n, _d in blocks]
    for seed in range(20):
        out = stamp_figure_rhythm(spans=spans, blocks=blocks, grammar="sectional", metre=(9, 8), seed=seed,
                                  grid=_grid(bars=24))
        assert out[0].spun_cell == _HEAD and all(s.spun_cell != _HEAD for s in out[1:]), seed
