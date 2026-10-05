# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The windowed countersubject span law (operator 2026-10-05): a subject no longer than Bach's longest mined class
is ONE window drawn exactly as before; a longer (imported) one keeps a drawn span in every bar-aligned window of the
longest class's length, under that class's ceiling. Each check is falsifiable: it names the input that must refuse."""
import random
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from ortools.sat.python import cp_model

from counterpoint.cs_build_state import LineState
from counterpoint.law_freeze import add_frozen_voice, seat_top
from counterpoint.law_span import add_span_windows
from counterpoint.model_grid import build_grid
from counterpoint.span_draw import draw_span_bound, span_ceiling, span_classes
from counterpoint.span_windows import (
    SpanWindow, draw_span_windows, line_onsets, sounding, window_bars, windowed_ceiling)
from subject_generator.subject_dcp_import import holds_its_onsets, slot_onset_degrees
from tests.counterpoint.support import make_frame

# Classes of 1 and 2 bars, so a 4-bar subject outruns the longest (2) and reads 2-bar windows.
_TABLE: dict = {"span_draw": {"population": "imitation_located", "roles": ["cs1_w2"], "classes": [
    {"length_bars": 1, "n": 6, "lines": [[3, 1], [4, 1], [6, 4], [6, 4], [9, 7], [10, 7]]},
    {"length_bars": 2, "n": 6, "lines": [[3, 2], [4, 2], [6, 5], [6, 5], [9, 9], [10, 9]]}]}}
_BAR: Fraction = Fraction(3, 4)


@pytest.fixture
def table(tmp_path: Path) -> Path:
    path: Path = tmp_path / "countersubject_span.yaml"
    path.write_text(yaml.safe_dump(_TABLE), encoding="utf-8")
    span_classes.cache_clear()
    yield path
    span_classes.cache_clear()


# ---- the windows ---------------------------------------------------------------------------------------

def check_a_subject_within_the_classes_is_one_window_drawn_exactly_as_before(table: Path) -> None:
    """FALSIFIABLE: the window's bound is the very draw draw_span_bound makes from the same rng, so no existing frame
    changes; a second window, or a different draw, fails it."""
    onsets: list[Fraction] = [Fraction(k, 8) for k in range(12)]
    for seed in range(20):
        windows = draw_span_windows(rng=random.Random(seed), n_bars=2, bar=_BAR, onsets=onsets, path=table)
        expected: int = draw_span_bound(rng=random.Random(seed), n_bars=2, notes=12, path=table)
        assert windows == (SpanWindow(start=Fraction(0), end=2 * _BAR, bound=expected),)


def check_a_longer_subject_reads_every_bar_aligned_window_of_the_longest_class(table: Path) -> None:
    """A 4-bar line over 2-bar classes: windows at bars 1-2, 2-3, 3-4, each bound a 2-bar class span."""
    onsets: list[Fraction] = [Fraction(k, 4) for k in range(12)]
    windows = draw_span_windows(rng=random.Random(1), n_bars=4, bar=_BAR, onsets=onsets, path=table)
    assert [(w.start, w.end) for w in windows] == [(0, 2 * _BAR), (_BAR, 3 * _BAR), (2 * _BAR, 4 * _BAR)]
    assert {w.bound for w in windows} <= {2, 5, 9}
    assert window_bars(4, table) == 2 and window_bars(2, table) == 2 and window_bars(1, table) == 1
    assert windowed_ceiling(4, table) == span_ceiling(2, table) == 9


def check_a_held_note_sounds_in_the_window_it_is_held_into() -> None:
    """A dotted half from beat 1 sounds into [1/2, 3/4); counting attacks alone would give that window none."""
    assert sounding(onsets=[Fraction(0), Fraction(3, 4)], end=Fraction(1), lo=Fraction(1, 2), hi=Fraction(3, 4)) == 1
    assert sounding(onsets=[Fraction(0), Fraction(3, 4)], end=Fraction(1), lo=Fraction(3, 4), hi=Fraction(1)) == 1
    assert line_onsets([Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)]) == [0, Fraction(1, 2), Fraction(3, 4)]


def check_a_non_positive_length_is_refused(table: Path) -> None:
    with pytest.raises(AssertionError, match="positive whole number of bars"):
        window_bars(0, table)


# ---- the walk's check -----------------------------------------------------------------------------------

def _state(windows: tuple[SpanWindow, ...]) -> LineState:
    return LineState(subject=[], attacks=[0, 4, 8, 12], cells=[4, 4, 4, 4], key="C", metre=(4, 4),
                     span_windows=windows, restrike_max=None)


def check_the_walk_keeps_each_window_and_lets_the_line_move_between_them() -> None:
    """FALSIFIABLE: 0 1 | 5 6 spans 6 over the whole bar but 1 in each half -- refused by one whole-line window of
    1, admitted by two half-bar windows of 1, refused again when one half spans 2."""
    halves = (SpanWindow(Fraction(0), Fraction(1, 2), 1), SpanWindow(Fraction(1, 2), Fraction(1), 1))
    assert not _state((SpanWindow(Fraction(0), Fraction(1), 1),))._within_bounds([0, 1, 5, 6])
    assert _state(halves)._within_bounds([0, 1, 5, 6])
    assert not _state(halves)._within_bounds([0, 1, 5, 7])


# ---- the CP-SAT law --------------------------------------------------------------------------------------

# One bar of C major: levels 0 3 0 in the first half (span 3), -5 -11 -13 in the second (span 8); 16 overall.
_LINE: dict = {"degrees": [5, 1, 5, 7, 1, 6], "pitch_levels": [0, 3, 0, -5, -11, -13],
               "durations": [Fraction(1, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 4), Fraction(1, 8),
                             Fraction(1, 8)]}


def _feasible(windows: tuple[SpanWindow, ...]) -> bool:
    frame = make_frame(key="C", n_bars=1, ranges={0: (24, 108), 1: (24, 108)})
    gm = build_grid(frame=frame)
    seat = seat_top(**_LINE, alteration=None, key="C", domain=(24, 108), unit=frame.window.unit)
    add_frozen_voice(gm, 0, durations=_LINE["durations"], seat=seat)
    add_span_windows(gm=gm, v=0, windows=windows)
    return cp_model.CpSolver().solve(gm.model) in (cp_model.OPTIMAL, cp_model.FEASIBLE)


def check_the_law_bounds_each_window_and_not_the_whole_line() -> None:
    """FALSIFIABLE: the frozen line is feasible under half-bar windows of 3 and 8 and infeasible when either is one
    step tighter; one whole-bar window needs its full 16."""
    first, second = (Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1))
    assert _feasible((SpanWindow(*first, 3), SpanWindow(*second, 8)))
    assert not _feasible((SpanWindow(*first, 2), SpanWindow(*second, 8)))
    assert not _feasible((SpanWindow(*first, 3), SpanWindow(*second, 7)))
    assert _feasible((SpanWindow(Fraction(0), Fraction(1), 16),))
    assert not _feasible((SpanWindow(Fraction(0), Fraction(1), 15),))


# ---- the long subject's harmony ----------------------------------------------------------------------------

_TUNE = SimpleNamespace(degrees=(1, 5, 2, 1), durations=(Fraction(3, 4),) * 4)


def check_every_slot_must_hold_the_note_it_begins_under() -> None:
    """FALSIFIABLE: D A E D over i III V i fits; i III VI i does not -- VI holds no E (degree 2)."""
    assert slot_onset_degrees(subject=_TUNE, slots=4) == [1, 5, 2, 1]
    assert holds_its_onsets(subject=_TUNE, skeleton=("i", "III", "V", "i"))
    assert not holds_its_onsets(subject=_TUNE, skeleton=("i", "III", "VI", "i"))
