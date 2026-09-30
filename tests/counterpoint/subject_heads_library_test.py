# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The library's head source (counterpoint.subject_heads_library; subject_quality_first.md P3) over a
FIXTURE table: what is admitted to the draw, what the class prior counts, what the loader refuses, and that
draw_library_head draws only admitted fixture shapes on window-legal rhythms.

The fixture holds, at every head length n: an imitated scale, a one-part arpeggio, a MELODY neighbour (never
read: Q1), a two-repeat hammer (population, never drawable: R2), a hammer whose one zero is a same-letter
chromatic pair (population, never drawable), a hammer with one true repeat (drawable), a drawable
imitated head whose rhythm carries an irregular value (its shape drawable, its rhythm never), and the
imitated scale again as Bach started it OFF the beat, on a pickup rhythm (its shape drawable, its rhythm
never: the library draws rhythms only from heads started on a beat).
"""
from __future__ import annotations

import random
from collections.abc import Iterator
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

import counterpoint.subject_heads_library as library
from common.constants import (
    HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART, HEAD_RHYTHM_POLICIES, HEAD_START_BEAT, HEAD_START_DOWNBEAT,
    HEAD_START_FINER, HEAD_START_HALF_BEAT, LIBRARY_LINE_RESTRIKE_MAX, NOTE_VALUE_IRREGULAR,
)
from counterpoint.duration_window import default_window
from counterpoint.gesture_class import prior_of
from counterpoint.gesture_head import draw_library_head
from counterpoint.gesture_source import ARPEGGIO, HAMMER, SCALE, classify
from counterpoint.subject_heads_library import (
    HEAD_LENGTHS, LIBRARY_RHYTHM_STARTS, drawable, in_population, lends_rhythm, library_prior,
    library_rhythms_by_count, library_shapes_by_count, library_weighted_rhythms_by_count, read_table,
    rhythms_over, shapes_over,
)

_CACHED = (library._committed, library_shapes_by_count, library_weighted_rhythms_by_count,
           library_rhythms_by_count, library_prior)
_OFF_BEAT_COUNT: int = 4


def _pickup(n: int) -> list[str]:
    """The off-beat head's rhythm: a 16th pickup onto quavers, drawn from nowhere else in the fixture."""
    return ["1/16"] + ["1/8"] * (n - 2) + ["1/4"]


def _row(shape: tuple[int, ...], *, selection: str = HEAD_IMITATED, chromatic: bool = False, count: int = 1,
         rhythm: list[str] | None = None, cls: str | None = None,
         start: str = HEAD_START_DOWNBEAT) -> dict[str, object]:
    return {"shape": list(shape), "rhythm": rhythm or ["1/8"] * len(shape), "selection": selection,
            "class": cls or classify(shape), "repeats": sum(1 for a, b in zip(shape, shape[1:]) if a == b),
            "chromatic_unison": chromatic, "start": start, "count": count}


def _rows(n: int) -> list[dict[str, object]]:
    rising: tuple[int, ...] = tuple(range(n))
    return [_row(rising, count=5),
            _row(tuple(2 * i for i in range(n)), selection=HEAD_ONE_PART, count=3,
                 rhythm=["1/8"] + ["1/16"] * (n - 1), start=HEAD_START_BEAT),
            _row(tuple(i % 2 for i in range(n)), selection=HEAD_MELODY, count=7),
            _row((0, 0, 0) + tuple(range(1, n - 2)), count=2),
            _row((0, 0) + tuple(range(1, n - 1)), chromatic=True),
            _row((0, 0) + tuple(range(1, n - 1)), rhythm=["1/16"] * n),
            _row(tuple(-i for i in range(n)), rhythm=[NOTE_VALUE_IRREGULAR] + ["1/8"] * (n - 1)),
            _row(rising, count=_OFF_BEAT_COUNT, rhythm=_pickup(n), start=HEAD_START_HALF_BEAT)]


def _write(path: Path, heads: dict[int, list[dict[str, object]]]) -> Path:
    path.write_text(yaml.safe_dump({"meta": {}, "heads": heads}), encoding="utf-8")
    return path


@pytest.fixture
def fixture_table(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """The fixture written and made THE library table for one check; every cache cleared either side."""
    path = _write(tmp_path / "subject_heads.yaml", {n: _rows(n) for n in HEAD_LENGTHS})
    monkeypatch.setattr(library, "_TABLE", path)
    for cached in _CACHED:
        cached.cache_clear()
    yield path
    for cached in _CACHED:
        cached.cache_clear()


# ---- MUST-REJECT: never admitted to the draw ----

def check_repeat_capped_chromatic_and_melody_rows_are_never_drawable(fixture_table: Path) -> None:
    for n, rows in read_table(fixture_table).items():
        refused = [r for r in rows if r.repeats > LIBRARY_LINE_RESTRIKE_MAX or r.chromatic_unison
                   or r.selection == HEAD_MELODY]
        assert len(refused) == 3 and not any(drawable(r) for r in refused)
        drawn = dict(library_shapes_by_count()[n])
        assert sum(drawn.values()) == sum(r.count for r in rows if drawable(r)) == 5 + 3 + 1 + 1 + _OFF_BEAT_COUNT
        assert (0, 0, 0) + tuple(range(1, n - 2)) not in drawn
        assert drawn[(0, 0) + tuple(range(1, n - 1))] == 1              # the true repeat only, not the pair


def check_a_rhythm_with_an_irregular_value_is_never_drawn(fixture_table: Path) -> None:
    for n, pairs in library_weighted_rhythms_by_count().items():
        assert all(isinstance(v, Fraction) for rhythm, _ in pairs for v in rhythm)
        assert sum(count for _, count in pairs) == 5 + 3 + 1         # the irregular and off-beat rhythms dropped
        assert tuple(-i for i in range(n)) in dict(library_shapes_by_count()[n])   # its shape still drawn
    assert all(len(set(r)) > 1 for rhythms in library_rhythms_by_count().values() for r in rhythms)


def check_a_rhythm_bach_started_off_the_beat_is_never_drawn_but_its_shape_is(fixture_table: Path) -> None:
    """MUST-REJECT: the library seats every head on the downbeat, so a pickup rhythm is never offered; the
    head's SHAPE keeps its full count in the draw (R2's vocabulary is not cut by where Bach started it)."""
    assert LIBRARY_RHYTHM_STARTS == (HEAD_START_DOWNBEAT, HEAD_START_BEAT)
    for n, rows in read_table(fixture_table).items():
        pickup = tuple(Fraction(v) for v in _pickup(n))
        assert pickup not in dict(library_weighted_rhythms_by_count()[n])
        assert pickup not in library_rhythms_by_count()[n]
        assert dict(library_shapes_by_count()[n])[tuple(range(n))] == 5 + _OFF_BEAT_COUNT
        assert [r.start for r in rows if drawable(r) and not lends_rhythm(r)] == [HEAD_START_HALF_BEAT]
        assert any(r.start == HEAD_START_BEAT and lends_rhythm(r) for r in rows)   # a later beat lends


def check_where_bach_started_a_head_moves_neither_the_shapes_nor_the_prior(fixture_table: Path,
                                                                          tmp_path: Path) -> None:
    on_beat = {n: [dict(r, start=HEAD_START_DOWNBEAT) for r in _rows(n)] for n in HEAD_LENGTHS}
    finer = {n: [dict(r, start=HEAD_START_FINER) for r in _rows(n)] for n in HEAD_LENGTHS}
    for heads in (on_beat, finer):
        table = read_table(_write(tmp_path / "s.yaml", heads))
        assert shapes_over(table, admitted=True) == library_shapes_by_count()
        assert prior_of(shapes_over(table, admitted=False)) == library_prior()
    assert all(not pairs for pairs in rhythms_over(read_table(_write(tmp_path / "f.yaml", finer))).values())
    assert all(any(r == tuple(Fraction(v) for v in _pickup(n)) for r, _ in pairs)
               for n, pairs in rhythms_over(read_table(_write(tmp_path / "o.yaml", on_beat))).items())


def check_an_unknown_or_missing_start_raises(tmp_path: Path) -> None:
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    heads[5][0]["start"] = "upbeat"
    with pytest.raises(AssertionError, match="start"):
        read_table(_write(tmp_path / "t.yaml", heads))
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    del heads[3][1]["start"]
    with pytest.raises(AssertionError, match="exactly"):
        read_table(_write(tmp_path / "t.yaml", heads))


def check_a_class_mismatch_raises_naming_the_row(tmp_path: Path) -> None:
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    heads[4][0]["class"] = ARPEGGIO                                  # (0, 1, 2, 3) is a scale
    with pytest.raises(AssertionError, match=r"heads\[4\] row .*'shape': \[0, 1, 2, 3\]"):
        read_table(_write(tmp_path / "t.yaml", heads))


def check_a_wrong_repeat_count_or_an_unknown_selection_raises(tmp_path: Path) -> None:
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    heads[3][3]["repeats"] = 1
    with pytest.raises(AssertionError, match="repeats"):
        read_table(_write(tmp_path / "t.yaml", heads))
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    heads[3][0]["selection"] = "top_line"
    with pytest.raises(AssertionError, match="selection"):
        read_table(_write(tmp_path / "t.yaml", heads))


def check_a_malformed_chromatic_flag_raises(tmp_path: Path) -> None:
    """A chromatic pair IS one of the shape's zeros, and the flag is a YAML boolean, never text."""
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    heads[3][0]["chromatic_unison"] = True                           # (0, 1, 2) has no zero to be the pair
    with pytest.raises(AssertionError, match="chromatic pair"):
        read_table(_write(tmp_path / "t.yaml", heads))
    heads = {n: _rows(n) for n in HEAD_LENGTHS}
    heads[3][4]["chromatic_unison"] = "false"
    with pytest.raises(AssertionError, match="boolean"):
        read_table(_write(tmp_path / "t.yaml", heads))


def check_a_missing_head_length_raises(tmp_path: Path) -> None:
    heads = {n: _rows(n) for n in HEAD_LENGTHS if n != max(HEAD_LENGTHS)}
    with pytest.raises(AssertionError, match="mine_subject_openings"):
        read_table(_write(tmp_path / "t.yaml", heads))


# ---- the prior: the whole population, before the cap (the 2026-09-29 correction) ----

def check_the_prior_is_the_population_before_the_cap(fixture_table: Path, tmp_path: Path) -> None:
    prior = library_prior()
    assert sum(prior.values()) == pytest.approx(1.0)
    per_n = sum(1 + 5 + 3 + 2 + 1 + 1 + _OFF_BEAT_COUNT for _ in HEAD_LENGTHS)   # every non-melody row, capped too
    assert prior[HAMMER] == pytest.approx(4 * len(HEAD_LENGTHS) / per_n)
    extra_melody = {n: _rows(n) + [_row(tuple(range(n)), selection=HEAD_MELODY, count=50)] for n in HEAD_LENGTHS}
    assert prior_of(shapes_over(read_table(_write(tmp_path / "m.yaml", extra_melody)), admitted=False)) == prior
    extra_capped = {n: _rows(n) + [_row((0, 0, 0) + tuple(range(1, n - 2)), count=50)] for n in HEAD_LENGTHS}
    capped = prior_of(shapes_over(read_table(_write(tmp_path / "c.yaml", extra_capped)), admitted=False))
    assert capped[HAMMER] > prior[HAMMER]                          # a capped head still counts in its class
    assert shapes_over(read_table(tmp_path / "c.yaml"), admitted=True) == library_shapes_by_count()


def check_population_and_drawable_filters_nest(fixture_table: Path) -> None:
    table = read_table(fixture_table)
    assert all(in_population(r) for rows in table.values() for r in rows if drawable(r))
    assert all(drawable(r) for rows in table.values() for r in rows if lends_rhythm(r))
    assert rhythms_over(table) == library_weighted_rhythms_by_count()


# ---- the draw ----

def check_draw_library_head_draws_only_admitted_fixture_shapes_on_legal_rhythms(fixture_table: Path) -> None:
    window = default_window()
    legal = set(window.legal_durations)
    admitted = {shape for pairs in library_shapes_by_count().values() for shape, _ in pairs}
    for cls in (SCALE, ARPEGGIO, HAMMER):
        for policy in HEAD_RHYTHM_POLICIES:
            for seed in range(40):
                head = draw_library_head(cls=cls, window=window, start_degree=1, rng=random.Random(seed),
                                         rhythm_policy=policy)
                assert head.pitch_levels in admitted and classify(head.pitch_levels) == cls
                assert len(head.durations) == len(head.pitch_levels) and set(head.durations) <= legal
                lending = {r for r, _ in library_weighted_rhythms_by_count()[len(head.durations)]}
                assert head.durations in lending and head.durations != tuple(
                    Fraction(v) for v in _pickup(len(head.durations)))
