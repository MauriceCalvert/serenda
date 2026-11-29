"""Tests for the `.note` reader the toccata study tools measure OUR output with (tools/research/note_movement, tools/research/note_plan;
docs/Tier3_Design/toccata/toccata_implement.md S1).

The reader must give the tools what `canonical.db` gives them for a Bach movement -- sounding notes on ticks, a bar
grid, the corpus's own key areas -- and must REFUSE a file they would misread: a wrong header, a short row, a bar
number that disagrees with its offset (a metre other than 4/4), a value of zero, an offset off the tick grid. The plan
reader must take the LAST plan of a re-planned trace and refuse a trace that states none.
"""

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))

import note_movement
import note_plan

_HEADER: str = "offset,midi,duration,track,bar,beat,pitch"
# A C-major scale over two bars, one part, quarters; then a two-note chord in a second part in bar 2.
_SCALE: list[str] = [f"{Fraction(i, 4)},{m},0.25,0,{i // 4 + 1},{i % 4 + 1}.00,X"
                     for i, m in enumerate((60, 62, 64, 65, 67, 69, 71, 72))]
_CHORD: list[str] = ["1,48,0.5,1,2,1.00,C3", "1,55,0.5,1,2,1.00,G3"]


def _write(tmp_path: Path, rows: list[str], header: str = _HEADER) -> Path:
    path = tmp_path / "piece.note"
    path.write_text("\n".join([header, *rows]) + "\n", encoding="ascii")
    return path


def check_rows_are_read_in_onset_order_highest_first(tmp_path: Path) -> None:
    rows = note_movement.read_rows(_write(tmp_path, _SCALE + _CHORD))
    assert len(rows) == 10
    at_bar_two = [r.midi for r in rows if r.on == 1]
    assert at_bar_two == [67, 55, 48], at_bar_two
    assert rows[0] == note_movement.Row(Fraction(0), Fraction(1, 4), 60, 0, 1)


def check_a_bar_window_is_renumbered_from_bar_one(tmp_path: Path) -> None:
    rows = note_movement.read_rows(_write(tmp_path, _SCALE + _CHORD), bars=(2, 2))
    assert {r.bar for r in rows} == {1}
    assert min(r.on for r in rows) == 0
    assert len(rows) == 6


def check_sounding_ends_at_the_written_value_on_the_tick_grid(tmp_path: Path) -> None:
    rows = note_movement.read_rows(_write(tmp_path, _CHORD))
    assert note_movement.sounding(rows) == [(1920, 2880, 55), (1920, 2880, 48)]


def check_the_grid_is_four_four_from_tick_zero() -> None:
    grid = note_movement.grid()
    assert grid.bar_beat(onset_tick=0) == (1, 1)
    assert grid.bar_beat(onset_tick=1920 + 480 + 240) == (2, Fraction(5, 2))


def check_the_key_areas_are_the_corpus_detector_s(tmp_path: Path) -> None:
    areas = note_movement.areas(note_movement.read_rows(_write(tmp_path, _SCALE + _CHORD)), home=(0, "major", "C major"))
    assert [(a.key, a.method) for a in areas] == [("C major", "detected")], areas


def check_the_opening_area_is_anchored_to_the_home_key(tmp_path: Path) -> None:
    """As `tKeyArea`'s: a detector that disagrees with the home key is overruled at the opening, and says so."""
    areas = note_movement.areas(note_movement.read_rows(_write(tmp_path, _SCALE + _CHORD)), home=(7, "major", "G major"))
    assert (areas[0].key, areas[0].method) == ("G major", "anchored"), areas


@pytest.mark.parametrize("header, rows, fault", [
    ("offset,midi,duration,track,bar,beat", _SCALE, "header"),
    (_HEADER, ["0,60,0.25,0,1,1.00"], "fields"),
    (_HEADER, ["0.25,60,0.25,0,2,2.00,C4"], "4/4"),
    (_HEADER, ["0,60,0,0,1,1.00,C4"], "out of range"),
    (_HEADER, ["1/7,60,0.25,0,1,1.00,C4"], "tick grid"),
])
def check_a_file_the_tools_would_misread_is_refused(tmp_path: Path, header: str, rows: list[str],
                                                    fault: str) -> None:
    with pytest.raises(AssertionError, match=fault):
        note_movement.sounding(note_movement.read_rows(_write(tmp_path, rows, header)))


def check_an_empty_window_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no notes"):
        note_movement.read_rows(_write(tmp_path, _SCALE), bars=(5, 6))


_PLAN_A: list[str] = [
    "L1 Subject: library row first_row (seed draw), sounding in C",
    "L1 KeyJourney: C@1 G@9 C@20",
    "L1 Plan: 22 bars (20 body + 2 close) | 3 entries | 1 episodes | 1 cadences | 4/4 | tempo=93",
    "L2 Entry   bar 1 C statement voice=0 cause=exposition",
]
_PLAN_B: list[str] = [
    "L1 Subject: library row second_row (seed draw), sounding in C (weave substitute, draw_offset 1)",
    "L2w Re-plan: the subject at draw_offset 1 plays its own plan (R17), stated below",
    "L2 Cadence bar 8 C span-end demoted: passing modulation (budget 2, tension 0.46)",
    "L1 KeyJourney: C@1 G@9 Am@18 C@29",
    "L1 Plan: 37 bars (35 body + 2 close) | 3 entries | 1 episodes | 2 cadences | 4/4 | tempo=93",
    "L2 Entry   bar 1 C statement voice=0 cause=exposition",
    "L2 Entry   bar 2 G statement voice=1 cause=exposition",
    "L2 Episode bars 6-8 C -> C device=link band v0=(61,75) v1=(52,72) sequence step=-1 roots=127167",
    "L2 Entry   bar 9 G inversion voice=1 cause=arrival",
    "L2 Cadence bar 17 G PAC [span-end s3 comma_puntata tells=-]",
    "L2 Cadence bar 37 C PAC [final s5 None tells=-]",
]


def check_the_plan_read_is_the_last_one_stated(tmp_path: Path) -> None:
    path = tmp_path / "piece.trace"
    path.write_text("\n".join(_PLAN_A + _PLAN_B) + "\n", encoding="utf-8")
    plan = note_plan.read_plan(path)
    assert plan.subject == "second_row"
    assert plan.journey == (("C", 1), ("G", 9), ("Am", 18), ("C", 29))
    assert [(e.bar, e.key, e.form, e.voice) for e in plan.entries] == [(1, "C", "statement", 0),
                                                                      (2, "G", "statement", 1),
                                                                      (9, "G", "inversion", 1)]
    assert plan.episodes == (note_plan.Episode(6, 8, "C", "link", -1),)
    assert [(c.bar, c.key, c.kind) for c in plan.cadences] == [(17, "G", "PAC"), (37, "C", "PAC")]


def check_a_trace_with_no_plan_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "piece.trace"
    path.write_text("\n".join(_PLAN_A[:2]) + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="no 'L1 Plan:' line"):
        note_plan.read_plan(path)


def check_a_malformed_journey_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "piece.trace"
    path.write_text("\n".join([_PLAN_A[0], "L1 KeyJourney: C at 1", _PLAN_A[2]]) + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="KEY@BAR"):
        note_plan.read_plan(path)
