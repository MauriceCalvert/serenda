"""THE PANEL SPAN (W1 layout settle, LS2.1): a panel is its departing statement plus a span DRAWN
from the slice's mined run-length histogram, restricted to what the renderer can play -- never the
median, never a floor pushed up.

The loader's refusals each ship an authored must-reject file (never one extracted from composed
output, E008); the committed `panel_layout.yaml` is read only to show the engine's own slice loads
against its own promoted grammar.
"""
from __future__ import annotations

import random
from pathlib import Path

import pytest

from common.constants import MIN_EPISODE_BARS
from device_schedule.device_schedule_grammar_load import ScheduleGrammar
from device_schedule.device_schedule_grammars import grammar_for
from planner.development_panels import PanelCorpus, draw_panel_bars, load_panel_corpus
from tests.genre_fixture import form_field

_SLICE: str = form_field(form="imitative", field="device_grammar")
_SPANS: str = (
    "span_runs:\n"
    "  D.sequence.down: {3: 17, 4: 2, 5: 2}\n"
    "  D.solo: {1: 6, 2: 3}\n")
_HELD: str = (
    "held_areas:\n"
    "  interior: {areas: 57, sequences_per_area: {0: 36, 1: 20, 2: 1}}\n"
    "  opening_home: {transition: 5, under_exposition: 3, home_only: 0, "
    "transitions_per_work_max: 1}\n")


def _grammar(*, span_bars: dict[str, int], walks: tuple[str, ...]) -> ScheduleGrammar:
    """An authored grammar that can walk *walks* (plus the ground)."""
    return ScheduleGrammar(
        type_name="fixture", r_default=0.5, start={d: 1 for d in walks},
        transitions={"D.trade": {d: 1 for d in walks}}, members=(), span_bars=span_bars)


_GRAMMAR: ScheduleGrammar = _grammar(
    span_bars={"D.trade": 20, "D.sequence.down": 3, "D.solo": 1},
    walks=("D.trade", "D.sequence.down", "D.solo"))


def _file(*, tmp_path: Path, text: str) -> Path:
    path = tmp_path / "panel_layout.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def _corpus(*, tmp_path: Path) -> PanelCorpus:
    return load_panel_corpus(
        slice_name="fixture", grammar=_GRAMMAR, path=_file(tmp_path=tmp_path, text=_SPANS + _HELD))


# ---------------------------------------------------------------------------
# The loader
# ---------------------------------------------------------------------------


def check_the_engines_slice_loads_against_its_own_promoted_grammar() -> None:
    corpus = load_panel_corpus(slice_name=_SLICE, grammar=grammar_for(schedule_type=_SLICE))
    assert corpus.area_max >= 1 and corpus.home_max >= 0
    assert corpus.span_runs, "the committed panel layout carries no span histogram"


def check_the_caps_are_read_from_the_file(tmp_path: Path) -> None:
    """`area_max` is the most sequences one interior area holds; `home_max` the per-work maximum
    of opening transitions."""
    corpus = _corpus(tmp_path=tmp_path)
    assert (corpus.area_max, corpus.home_max) == (2, 1)


def check_a_missing_file_names_the_mine(tmp_path: Path) -> None:
    """MUST REJECT."""
    with pytest.raises(AssertionError, match="tools/research/mine_panel_layout.py --db"):
        load_panel_corpus(slice_name="fixture", grammar=_GRAMMAR, path=tmp_path / "absent.yaml")


def check_a_median_that_is_not_the_grammars_span_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: {3: 1, 4: 5} has median_low 4 and the grammar says 3 -- two populations."""
    path = _file(tmp_path=tmp_path, text=(
        "span_runs:\n  D.sequence.down: {3: 1, 4: 5}\n  D.solo: {1: 6, 2: 3}\n" + _HELD))
    with pytest.raises(AssertionError, match="median_low 4"):
        load_panel_corpus(slice_name="fixture", grammar=_GRAMMAR, path=path)


def check_a_run_that_stays_home_refuses_the_home_rule(tmp_path: Path) -> None:
    """MUST REJECT: `home_only` above 0 is the premise of the home cap failing."""
    path = _file(tmp_path=tmp_path, text=_SPANS + _HELD.replace("home_only: 0", "home_only: 1"))
    with pytest.raises(AssertionError, match="home_only"):
        load_panel_corpus(slice_name="fixture", grammar=_GRAMMAR, path=path)


def check_a_walked_panel_absent_from_the_file_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: the grammar walks D.modulate and the file carries no span for it."""
    grammar = _grammar(
        span_bars={"D.trade": 20, "D.sequence.down": 3, "D.solo": 1, "D.modulate": 2},
        walks=("D.trade", "D.sequence.down", "D.solo", "D.modulate"))
    path = _file(tmp_path=tmp_path, text=_SPANS + _HELD)
    with pytest.raises(AssertionError, match=r"\['D.modulate'\]"):
        load_panel_corpus(slice_name="fixture", grammar=grammar, path=path)


def check_a_non_panel_device_in_the_spans_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: the ground is sized by its cells, never by a span histogram."""
    path = _file(tmp_path=tmp_path, text=_SPANS + "  D.trade: {20: 1}\n" + _HELD)
    with pytest.raises(AssertionError, match="not a panel device"):
        load_panel_corpus(slice_name="fixture", grammar=_GRAMMAR, path=path)


# ---------------------------------------------------------------------------
# The draw
# ---------------------------------------------------------------------------


def check_a_solo_draws_only_its_playable_span(tmp_path: Path) -> None:
    """D.solo {1: 6, 2: 3}: the 1-bar runs are under the floor, so every draw is 2."""
    corpus = _corpus(tmp_path=tmp_path)
    rng = random.Random(3)
    drawn = {draw_panel_bars(devices=("D.solo",), corpus=corpus, rng=rng, entry_bars=1,
                             floor=MIN_EPISODE_BARS)[0] for _ in range(60)}
    assert drawn == {1 + 2}


def check_no_span_is_ever_below_the_floor(tmp_path: Path) -> None:
    """A sequence draws 3, 4 or 5 past a 2-bar statement; the ground draws nothing (0)."""
    corpus = _corpus(tmp_path=tmp_path)
    rng = random.Random(11)
    seen: set[int] = set()
    for _ in range(200):
        ground, panel = draw_panel_bars(
            devices=("D.trade", "D.sequence.down"), corpus=corpus, rng=rng, entry_bars=2,
            floor=MIN_EPISODE_BARS)
        assert ground == 0
        seen.add(panel - 2)
    assert seen == {3, 4, 5}


def check_a_histogram_wholly_under_the_floor_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: a floor above every mined run leaves nothing playable -- never a raised span."""
    corpus = _corpus(tmp_path=tmp_path)
    with pytest.raises(AssertionError, match="under the 3-bar"):
        draw_panel_bars(devices=("D.solo",), corpus=corpus, rng=random.Random(0), entry_bars=1,
                        floor=3)
