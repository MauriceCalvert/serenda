# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The countersubject SPAN law (counterpoint_solver_legal_set.md sec 20): its data refuses faulty input, its draw and
ceiling read Bach's measured spans, the CP-SAT law holds a solved line inside its bound, and the sweep gates refuse
the symptom that started it -- 4-4_1bar_bar_3v prize_C_1003_05's CS2, degrees [5, 1, 5, 7, 1, 6] at pitch levels
[0, 3, 0, -5, -11, -13]: span 16, a seventh drop to the floor of the harpsichord's left hand.
"""
import random
from fractions import Fraction
from pathlib import Path

import pytest
import yaml
from ortools.sat.python import cp_model

from common.domain import GeneratedSubjectPair
from counterpoint.law_freeze import add_frozen_voice, seat_top
from counterpoint.law_span import add_line_span
from counterpoint.model_grid import build_grid
from counterpoint.pair_export import subject_zones
from counterpoint.span_draw import draw_span_bound, span_ceiling, span_class, span_classes, span_pool
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_search import _statement_clean
from subject_generator.subject_dcp_triple_gate import _cs2_statement_clean
from tests.counterpoint.support import make_frame

_SYMPTOM_SUBJECT: dict = {"degrees": [5, 1, 3, 5, 5, 1], "pitch_levels": [0, -4, -2, 0, 0, 3],
                          "durations": [Fraction(1, 8)] * 4 + [Fraction(1, 4)] * 2}
_SYMPTOM_CS1: dict = {"degrees": [3, 7, 6, 3, 7, 2, 3, 4], "pitch_levels": [0, -3, -4, -7, -3, -1, 0, 1],
                      "durations": [Fraction(1, 16)] * 3 + [Fraction(1, 8), Fraction(1, 4), Fraction(1, 4),
                                                            Fraction(1, 8), Fraction(1, 16)]}
_SYMPTOM_CS2: dict = {"degrees": [5, 1, 5, 7, 1, 6], "pitch_levels": [0, 3, 0, -5, -11, -13],
                      "durations": [Fraction(1, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 4), Fraction(1, 8),
                                    Fraction(1, 8)]}
# Class 1: a sparse tercile (3-4 notes) of one-step lines, a middling (6) of fours, a busy (9-10) of sevens.
_VALID: dict = {"span_draw": {"population": "imitation_located", "roles": ["cs1_w2"], "classes": [
    {"length_bars": 1, "n": 6, "lines": [[3, 1], [4, 1], [6, 4], [6, 4], [9, 7], [10, 7]]},
    {"length_bars": 2, "n": 3, "lines": [[5, 4], [12, 9], [14, 9]]}]}}


def _write(tmp_path: Path, doc: dict) -> Path:
    path: Path = tmp_path / "countersubject_span.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    span_classes.cache_clear()
    return path


def _with_class(**change: object) -> dict:
    doc: dict = yaml.safe_load(yaml.safe_dump(_VALID))
    doc["span_draw"]["classes"][0].update(change)
    return doc


# ---- the data: read, drawn, capped, and refused when faulty ----------------------------------------------

def check_the_live_mine_reads_and_covers_the_committed_frames() -> None:
    for n_bars in (1, 2):
        ceiling: int = span_ceiling(n_bars)
        assert 0 < ceiling < 16, f"the {n_bars}-bar ceiling {ceiling} does not refuse the span-16 symptom"


def check_a_valid_table_caps_at_its_widest_line_and_draws_from_the_lines_of_like_density(tmp_path: Path) -> None:
    """FALSIFIABLE: a busy line never draws a sparse line's one-step span, a sparse line never a busy one's seven;
    a count between terciles reads both neighbours, one beyond them the nearest."""
    path: Path = _write(tmp_path, _VALID)
    assert span_ceiling(1, path) == 7 and span_ceiling(2, path) == 9
    assert span_class(2, path).length_bars == 2
    assert {line.span for line in span_pool(n_bars=1, notes=3, path=path)} == {1}
    assert {line.span for line in span_pool(n_bars=1, notes=6, path=path)} == {4}
    assert {line.span for line in span_pool(n_bars=1, notes=10, path=path)} == {7}
    assert {line.span for line in span_pool(n_bars=1, notes=5, path=path)} == {1, 4}
    assert {line.span for line in span_pool(n_bars=1, notes=16, path=path)} == {7}
    assert {line.span for line in span_pool(n_bars=1, notes=8, path=path)} == {7}
    rng: random.Random = random.Random(7)
    assert {draw_span_bound(rng=rng, n_bars=1, notes=5, path=path) for _ in range(200)} == {1, 4}


def check_a_subject_longer_than_every_class_is_refused(tmp_path: Path) -> None:
    path: Path = _write(tmp_path, _VALID)
    with pytest.raises(AssertionError, match="no countersubject span class reaches a 3-bar subject"):
        span_class(3, path)


@pytest.mark.parametrize("doc, match", [
    ({"other": 1}, "no `span_draw` mapping"),
    ({"span_draw": {"classes": []}}, "non-empty list"),
    (_with_class(lines=[[3, 1], [4, 1]], n=2), "at least 3"),
    (_with_class(lines=[[0, 1], [4, 1], [6, 4], [6, 4], [9, 7], [10, 7]]), "positive note count"),
    (_with_class(lines=[[3, -1], [4, 1], [6, 4], [6, 4], [9, 7], [10, 7]]), "non-negative"),
    (_with_class(lines=[[3, 1], [4, 1], [6, 4], [6, 4], [9, 7], [10, 7.5]]), "non-negative"),
    (_with_class(lines=[[4, 1], [3, 1], [6, 4], [6, 4], [9, 7], [10, 7]]), "ascend by"),
    (_with_class(n=5), "states n = 5"),
    (_with_class(length_bars=0), "positive integer"),
    ({"span_draw": {"classes": [_VALID["span_draw"]["classes"][1], _VALID["span_draw"]["classes"][0]]}},
     "ascend strictly"),
])
def check_a_faulty_table_is_refused(tmp_path: Path, doc: dict, match: str) -> None:
    path: Path = _write(tmp_path, doc)
    with pytest.raises(AssertionError, match=match):
        span_classes(path)


def check_a_missing_table_is_refused(tmp_path: Path) -> None:
    span_classes.cache_clear()
    with pytest.raises(AssertionError, match="missing"):
        span_classes(tmp_path / "absent.yaml")


# ---- the CP-SAT law ------------------------------------------------------------------------------------

def _pinned_model(bound: int) -> cp_model.CpModel:
    """The symptom's CS2 contour frozen as voice 0 of a 1-bar C major frame, under a span bound."""
    frame = make_frame(key="C", n_bars=1, ranges={0: (24, 108), 1: (24, 108)})
    gm = build_grid(frame=frame)
    seat = seat_top(**_SYMPTOM_CS2, alteration=None, key="C", domain=(24, 108), unit=frame.window.unit)
    add_frozen_voice(gm, 0, durations=_SYMPTOM_CS2["durations"], seat=seat)
    add_line_span(gm=gm, v=0, bound=bound)
    return gm.model


def check_the_law_refuses_the_symptom_contour_below_its_span_and_admits_it_at_its_span() -> None:
    """FALSIFIABLE: the frozen span-16 contour is infeasible under the 1-bar ceiling and under 15, and feasible at
    16 -- the law measures exactly the gate's max(pitch level) - min(pitch level)."""
    for bound, feasible in ((span_ceiling(1), False), (15, False), (16, True)):
        status = cp_model.CpSolver().solve(_pinned_model(bound))
        assert (status in (cp_model.OPTIMAL, cp_model.FEASIBLE)) is feasible, (bound, status)


# ---- the sweep gates -----------------------------------------------------------------------------------

def _pair(*, cs1_levels: list[int], cs2: dict | None) -> GeneratedSubjectPair:
    return GeneratedSubjectPair(
        subject_degrees=_SYMPTOM_SUBJECT["degrees"], subject_durations=_SYMPTOM_SUBJECT["durations"],
        answer_degrees=_SYMPTOM_SUBJECT["degrees"], answer_durations=_SYMPTOM_SUBJECT["durations"],
        answer_type="real", cs1_degrees=_SYMPTOM_CS1["degrees"], cs1_durations=_SYMPTOM_CS1["durations"],
        cs2_degrees=cs2["degrees"] if cs2 else None, cs2_durations=cs2["durations"] if cs2 else None,
        subject_pitch_levels=_SYMPTOM_SUBJECT["pitch_levels"], cs1_pitch_levels=cs1_levels,
        cs2_pitch_levels=cs2["pitch_levels"] if cs2 else None, zones=subject_zones(6, head_notes=2),
        home_key="C", metre=(4, 4))


def _levels_spanning(span: int, n: int) -> list[int]:
    """A contour of *n* (>= 2) notes spanning exactly *span* steps: a drop to -span, then back to 0."""
    assert n >= 2
    return [0, -span] + [0] * (n - 2)


def check_the_pair_gate_reads_the_countersubject_span_against_the_ceiling(monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE, span alone deciding (the statement walk stubbed clean, no re-strike cap): a CS1 at the 1-bar
    ceiling passes, one step wider is refused."""
    import subject_generator.subject_dcp_search as search
    monkeypatch.setattr(search, "statement_pair_faults", lambda **_kw: [])
    brief = build_search_brief(mode="major", seed=1003, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    ceiling: int = span_ceiling(1)
    notes: int = len(_SYMPTOM_CS1["degrees"])
    assert _statement_clean(pair=_pair(cs1_levels=_levels_spanning(ceiling, notes), cs2=None), brief=brief,
                            restrike_max=None)
    assert not _statement_clean(pair=_pair(cs1_levels=_levels_spanning(ceiling + 1, notes), cs2=None), brief=brief,
                                restrike_max=None)


def check_the_triple_gate_refuses_the_symptom_cs2_on_its_span(monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE, span alone deciding (no re-strike cap): prize_C_1003_05's span-16 CS2 is refused; the same rhythm
    and first degree inside the ceiling passes."""
    import subject_generator.subject_dcp_triple_gate as triple
    monkeypatch.setattr(triple, "statement_pair_faults", lambda **_kw: [])
    brief = build_search_brief(mode="major", seed=1003, length_bars=1, metre=(4, 4), harmonic_rhythm="bar",
                               voice_count=3)
    cs1_levels: list[int] = _SYMPTOM_CS1["pitch_levels"]
    assert not _cs2_statement_clean(pair=_pair(cs1_levels=cs1_levels, cs2=_SYMPTOM_CS2), brief=brief,
                                    restrike_max=None)
    narrow: dict = {**_SYMPTOM_CS2, "pitch_levels": _levels_spanning(span_ceiling(1), len(_SYMPTOM_CS2["degrees"]))}
    assert _cs2_statement_clean(pair=_pair(cs1_levels=cs1_levels, cs2=narrow), brief=brief, restrike_max=None)
