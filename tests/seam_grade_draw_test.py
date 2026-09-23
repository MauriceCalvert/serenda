"""The W3 seam-grade draw (`planner.seam_grade_draw`, fingerprints_w3_seams.md).

The loader reads external data, so every refusal ships an AUTHORED table it must reject (nothing
here is extracted from a composed piece, E008). The draw is checked three ways: its type -> grade
map and floor, its determinism (replayed through the axis stream, one draw per seam), and -- the
D018 check -- its per-station distribution over 400 seeds against the table's own weights, before
any remap the stamp applies. The data checks read the roster and the committed tables, never a
genre by name (M010).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from axis_draw.axis_streams import axis_rng
from brief.brief_resolver import resolve
from common.constants import (
    CORPUS_CADENCE_TYPES,
    JOURNEY_STATIONS,
    MINED_DIR,
    SEAM_GRADES,
    SEED_AXIS_SEAM_GRADE_SALT,
)
from planner import seam_grade_draw
from planner.seam_grade_draw import (
    _GRADE_OF_TYPE,
    SeamGrade,
    SeamGrades,
    draw_seam_grades,
    grade_weights,
    load_station_table,
)

_ROOT: Path = Path(__file__).resolve().parent.parent
_GENRES: Path = _ROOT / "data" / "genres"
_AFFECTS: Path = _ROOT / "data" / "rhetoric" / "affects"
_TABLE: str = "interior_cadence.yaml"
# One arrival at each station: Cm is the parallel mode of home (still home by pitch class, so it
# is the EXPOSITION, before the first departure), F# the farthest remove (six fifths), and the
# last C the return. G sits one fifth out and is the middle.
_ALL_STATIONS: list[tuple[int, str]] = [(1, "C"), (5, "Cm"), (9, "G"), (17, "F#"), (25, "C")]
_STATION_OF_BAR: dict[int, str] = {5: "exposition", 9: "middle", 17: "far_point", 25: "return"}
_SEEDS: range = range(400)
_SHARE_TOLERANCE: float = 0.10


def _doc(*, by_station: dict[str, object], per_work: dict[str, object]) -> dict:
    return {"cleaned": {"by_station": by_station, "per_work": per_work}}


def _rows(n: int) -> list[list[object]]:
    """*n* cleaned cadence rows; the loader counts them and never reads their fields."""
    return [[10 + i, "PAC", 5, "V"] for i in range(n)]


def _even_works(total: int, works: int = 4) -> dict[str, object]:
    """*total* rows spread over *works* works, none holding more than half."""
    return {f"BWV {900 + w}": _rows(total // works + (1 if w < total % works else 0)) for w in range(works)}


def _write(tmp: Path, doc: dict, *, slice_name: str = "fixture") -> Path:
    where: Path = tmp / slice_name / _TABLE
    where.parent.mkdir(parents=True, exist_ok=True)
    where.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return where


def _stations(**rows: object) -> dict[str, object]:
    """Every station, empty unless *rows* gives it a row."""
    return {station: rows.get(station, {}) for station in JOURNEY_STATIONS}


def _good_doc() -> dict:
    return _doc(by_station=_stations(middle={"PAC": 3, "IAC": 2}, far_point={"HC": 1}),
                per_work=_even_works(6))


# ---------------------------------------------------------------------------
# The loader: every refusal, each on an authored table
# ---------------------------------------------------------------------------


def check_a_good_table_loads(tmp_path: Path) -> None:
    table = load_station_table(slice_name="fixture", path=_write(tmp_path, _good_doc()))
    assert table == {"exposition": {}, "middle": {"PAC": 3, "IAC": 2},
                     "far_point": {"HC": 1}, "return": {}}


def check_a_missing_table_is_refused_naming_the_mine(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_interior_cadence.py --db"):
        load_station_table(slice_name="nowhere", path=tmp_path / "nowhere" / _TABLE)


@pytest.mark.parametrize("doc", [
    {"by_station": {}},
    {"cleaned": {"by_station": _stations()}},
    {"cleaned": {"per_work": {}}},
    {"cleaned": {"by_station": [], "per_work": {}}},
    ["not", "a", "mapping"],
])
def check_a_table_without_both_cleaned_halves_is_refused(tmp_path: Path, doc: object) -> None:
    where: Path = tmp_path / "fixture" / _TABLE
    where.parent.mkdir(parents=True)
    where.write_text(yaml.safe_dump(doc), encoding="utf-8")
    with pytest.raises(AssertionError, match="cleaned.by_station"):
        load_station_table(slice_name="fixture", path=where)


def check_an_unknown_station_is_refused(tmp_path: Path) -> None:
    by_station = dict(_stations(middle={"PAC": 6}), coda={})
    with pytest.raises(AssertionError, match="not exactly"):
        load_station_table(slice_name="fixture", path=_write(
            tmp_path, _doc(by_station=by_station, per_work=_even_works(6))))


def check_a_missing_station_is_refused(tmp_path: Path) -> None:
    by_station = {s: {"PAC": 2} for s in JOURNEY_STATIONS if s != "return"}
    with pytest.raises(AssertionError, match="not exactly"):
        load_station_table(slice_name="fixture", path=_write(
            tmp_path, _doc(by_station=by_station, per_work=_even_works(6))))


def check_a_type_outside_the_corpus_vocabulary_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="outside"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle={"PAC": 4, "Picardy": 2}), per_work=_even_works(6))))


def check_an_unknown_cadence_cannot_grade_a_seam(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="unclassified arrival cannot grade a seam"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle={"PAC": 4, "unknown": 2}), per_work=_even_works(6))))


@pytest.mark.parametrize("count", [1.5, "3", True, -1, None])
def check_a_count_that_is_not_a_non_negative_int_is_refused(tmp_path: Path, count: object) -> None:
    with pytest.raises(AssertionError, match="not a non-negative int"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle={"PAC": 6, "IAC": count}), per_work=_even_works(6))))


def check_a_station_that_is_not_a_mapping_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="must map cadence types to counts"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle=["PAC", "PAC"]), per_work=_even_works(2))))


def check_by_station_and_per_work_must_agree(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="disagree"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle={"PAC": 5}), per_work=_even_works(6))))


def check_a_per_work_value_that_is_not_a_row_list_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="list of cadence rows"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle={"PAC": 2}), per_work={"BWV 900": 2})))


def check_a_table_with_no_rows_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no cleaned rows"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(), per_work={"BWV 900": [], "BWV 901": []})))


def check_one_work_holding_more_than_half_the_rows_is_refused(tmp_path: Path) -> None:
    """The D1 bound: 4 of 7 rows in one work. The message names the work, the ruling and the
    proxy to declare."""
    per_work = {"BWV 900": _rows(4), "BWV 901": _rows(2), "BWV 902": _rows(1)}
    with pytest.raises(AssertionError, match=r"BWV 900 holds 4 of the 7.*S5\.1 item 8.*cadence_vocabulary"):
        load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
            by_station=_stations(middle={"PAC": 7}), per_work=per_work)))


def check_one_work_holding_exactly_half_the_rows_is_accepted(tmp_path: Path) -> None:
    per_work = {"BWV 900": _rows(3), "BWV 901": _rows(2), "BWV 902": _rows(1)}
    table = load_station_table(slice_name="fixture", path=_write(tmp_path, _doc(
        by_station=_stations(middle={"PAC": 6}), per_work=per_work)))
    assert table["middle"] == {"PAC": 6}


# ---------------------------------------------------------------------------
# The type -> grade map and the floor
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(("ctype", "grade"), [
    ("PAC", "approach"), ("IAC", "light"), ("plagal", "light"),
    ("HC", "dwell"), ("Phrygian", "dwell"), ("deceptive", "deceptive"),
])
def check_each_cadence_type_maps_to_its_grade(ctype: str, grade: str) -> None:
    assert grade_weights(types={ctype: 3}) == {grade: 3}


def check_the_map_covers_every_corpus_type_but_unknown() -> None:
    assert set(_GRADE_OF_TYPE) == set(CORPUS_CADENCE_TYPES) - {"unknown"}
    assert set(_GRADE_OF_TYPE.values()) == set(SEAM_GRADES)


def check_an_empty_station_takes_the_light_floor() -> None:
    assert grade_weights(types={}) == {"light": 1}
    assert grade_weights(types={"PAC": 0, "HC": 0}) == {"light": 1}


def check_types_sum_into_their_grade_and_zero_weights_drop() -> None:
    assert grade_weights(types={"IAC": 2, "plagal": 1, "HC": 0}) == {"light": 3}


def check_weights_follow_seam_grades_order_not_table_order() -> None:
    weights = grade_weights(types={"deceptive": 1, "HC": 2, "IAC": 3, "PAC": 4})
    assert list(weights) == list(SEAM_GRADES)


def check_grade_weights_refuses_an_ungraded_type() -> None:
    with pytest.raises(AssertionError, match="no grade"):
        grade_weights(types={"unknown": 1})


# ---------------------------------------------------------------------------
# The draw
# ---------------------------------------------------------------------------


def _fixture_slice(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, doc: dict,
                   slice_name: str = "fixture") -> str:
    _write(tmp_path, doc, slice_name=slice_name)
    monkeypatch.setattr(seam_grade_draw, "MINED_DIR", tmp_path)
    return slice_name


def check_the_draw_refuses_an_undeclared_vocabulary() -> None:
    with pytest.raises(AssertionError, match="cadence_vocabulary"):
        draw_seam_grades(woven=False, slice_name="", key_journey=[(1, "C"), (9, "G")], seed=1)


def check_the_draw_refuses_a_repeated_journey_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    with pytest.raises(AssertionError, match="repeats a key"):
        draw_seam_grades(woven=False, slice_name=name, key_journey=[(1, "C"), (9, "G"), (13, "G")], seed=1)


def check_the_draw_refuses_a_journey_out_of_bar_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUST REJECT: the draw takes one value per arrival in BAR order (D5); an unsorted journey
    would silently reorder the stream and every station with it."""
    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    with pytest.raises(AssertionError, match="ascending bar order"):
        draw_seam_grades(woven=False, slice_name=name, key_journey=[(1, "C"), (13, "G"), (9, "D")], seed=1)


def check_the_draw_refuses_a_slice_past_the_bound(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(by_station=_stations(middle={"PAC": 3}), per_work={"BWV 900": _rows(3)})
    name = _fixture_slice(tmp_path, monkeypatch, doc)
    with pytest.raises(AssertionError, match="does not suffice"):
        draw_seam_grades(woven=False, slice_name=name, key_journey=[(1, "C"), (9, "G")], seed=1)


def check_a_journey_with_no_interior_seam_draws_nothing(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    drawn = draw_seam_grades(woven=False, slice_name=name, key_journey=[(1, "C")], seed=7)
    assert drawn == SeamGrades(slice_name=name, grades=())


def check_each_seam_records_its_keys_and_station(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    drawn = draw_seam_grades(woven=False, slice_name=name, key_journey=_ALL_STATIONS, seed=3)
    assert [(g.arrival_bar, g.from_key, g.incoming, g.station) for g in drawn.grades] == [
        (5, "C", "Cm", "exposition"), (9, "Cm", "G", "middle"),
        (17, "G", "F#", "far_point"), (25, "F#", "C", "return")]
    assert drawn.grades[0].grade == "light"      # empty exposition: the floor
    assert drawn.grades[2].grade == "dwell"      # far point {HC: 1}: p = 1


def check_the_draw_replays_through_its_axis_stream_one_draw_per_seam(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every seam consumes exactly one draw, a p = 1 floor seam included: the replay below takes
    one `choices` per seam in bar order, and a seam that skipped its draw would shift every later
    grade on some of these seeds."""
    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    table = load_station_table(slice_name=name)
    for seed in range(60):
        drawn = draw_seam_grades(woven=False, slice_name=name, key_journey=_ALL_STATIONS, seed=seed)
        rng = axis_rng(seed=seed, salt=SEED_AXIS_SEAM_GRADE_SALT)
        for seam in drawn.grades:
            weights = grade_weights(types=table[seam.station])
            assert seam.grade == rng.choices(tuple(weights), weights=tuple(weights.values()))[0], seed
        assert draw_seam_grades(woven=False, slice_name=name, key_journey=_ALL_STATIONS, seed=seed) == drawn


def check_tied_counts_in_any_table_order_draw_identically(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A re-mine that reorders tied counts (Counter.most_common's first-encountered order) must
    not change a draw: the weights iterate in SEAM_GRADES order, never in YAML order."""
    one = _doc(by_station=_stations(middle={"PAC": 2, "IAC": 2, "HC": 2}), per_work=_even_works(6))
    two = _doc(by_station=_stations(middle={"HC": 2, "IAC": 2, "PAC": 2}), per_work=_even_works(6))
    _write(tmp_path, one, slice_name="first")
    _write(tmp_path, two, slice_name="second")
    monkeypatch.setattr(seam_grade_draw, "MINED_DIR", tmp_path)
    journey = [(1, "C"), (9, "G"), (13, "D"), (17, "Am"), (25, "C")]
    for seed in range(40):
        a = draw_seam_grades(woven=False, slice_name="first", key_journey=journey, seed=seed)
        b = draw_seam_grades(woven=False, slice_name="second", key_journey=journey, seed=seed)
        assert [g.grade for g in a.grades] == [g.grade for g in b.grades], seed


def check_the_draw_traces_the_table_and_the_grades(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lines: list[str] = []

    class _Recorder:
        def trace_decision(self, line: str) -> None:
            lines.append(line)

    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    drawn = draw_seam_grades(woven=False, slice_name=name, key_journey=_ALL_STATIONS, seed=5, tracer=_Recorder())
    assert lines[0] == (f"L1 SeamTable {name}: exposition=floor middle=light:2,approach:3 "
                        f"far_point=dwell:1 return=floor")
    assert lines[1] == f"L1 SeamGrades {name}: " + ", ".join(
        f"{g.incoming}@{g.arrival_bar} {g.grade} ({g.station})" for g in drawn.grades)


def check_the_woven_surface_draws_the_same_grades_and_stamps_every_seam_light(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Charter S5.1 item 18: the woven sinfonia stamps no first half until W8 S5. The surface never
    enters the draw, so each seed draws the SAME grades on either surface; only the stamp differs."""
    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    seen: set[str] = set()
    for seed in range(60):
        plain = draw_seam_grades(woven=False, slice_name=name, key_journey=_ALL_STATIONS, seed=seed)
        woven = draw_seam_grades(woven=True, slice_name=name, key_journey=_ALL_STATIONS, seed=seed)
        assert [g.grade for g in woven.grades] == [g.grade for g in plain.grades], seed
        assert all(g.woven and g.stamp == "light" for g in woven.grades), seed
        seen |= {g.grade for g in woven.grades}
    assert {"approach", "dwell"} <= seen, "the fixture must draw the grades the woven cap removes"


def check_the_ordinary_surface_stamps_the_drawn_grade_but_deceptive() -> None:
    """D7: an imitative arrival is an entry's tonic, which a deceptive landing cannot turn aside."""
    stamps = {grade: SeamGrade(arrival_bar=9, from_key="C", incoming="G", station="middle",
                               grade=grade).stamp for grade in SEAM_GRADES}
    assert stamps == {"light": "light", "approach": "approach", "dwell": "dwell", "deceptive": "light"}


def check_a_stamp_refuses_a_grade_outside_the_vocabulary() -> None:
    """Must reject: a record whose grade is no grade has no stamp."""
    with pytest.raises(AssertionError, match="not one of"):
        _ = SeamGrade(arrival_bar=9, from_key="C", incoming="G", station="middle", grade="heavy").stamp


def check_the_woven_draw_says_so_in_its_trace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lines: list[str] = []

    class _Recorder:
        def trace_decision(self, line: str) -> None:
            lines.append(line)

    name = _fixture_slice(tmp_path, monkeypatch, _good_doc())
    drawn = draw_seam_grades(woven=True, slice_name=name, key_journey=_ALL_STATIONS, seed=5,
                             tracer=_Recorder())
    assert lines[1] == f"L1 SeamGrades {name}: " + ", ".join(
        f"{g.incoming}@{g.arrival_bar} {g.grade} ({g.station})" for g in drawn.grades) + (
        " [woven: every seam stamps light until W8 S5]")


# ---------------------------------------------------------------------------
# SeamGrades.at
# ---------------------------------------------------------------------------


_ONE: SeamGrades = SeamGrades(slice_name="fixture", grades=(
    SeamGrade(arrival_bar=13, from_key="C", incoming="G", station="middle", grade="approach"),))


def check_at_returns_the_seam_drawn_for_the_bar() -> None:
    assert _ONE.at(arrival_bar=13, incoming="G") == _ONE.grades[0]


def check_at_refuses_a_bar_nothing_was_drawn_for() -> None:
    with pytest.raises(AssertionError, match="different key journey"):
        _ONE.at(arrival_bar=21, incoming="G")


def check_at_refuses_a_mismatched_incoming_key() -> None:
    with pytest.raises(AssertionError, match="different key journeys"):
        _ONE.at(arrival_bar=13, incoming="D")


# ---------------------------------------------------------------------------
# D018: the per-station distribution, over 400 seeds, against each committed table
# ---------------------------------------------------------------------------


def _max_share(where: Path) -> Fraction:
    per_work: dict = yaml.safe_load(where.read_text(encoding="utf-8"))["cleaned"]["per_work"]
    total: int = sum(len(rows) for rows in per_work.values())
    return Fraction(max(len(rows) for rows in per_work.values()), total)


_MINED_TABLES: list[Path] = sorted(MINED_DIR.glob(f"*/{_TABLE}"))
_DRAWABLE: list[str] = [p.parent.name for p in _MINED_TABLES if _max_share(p) <= Fraction(1, 2)]


@pytest.mark.parametrize("slice_name", _DRAWABLE)
def check_each_station_draws_the_tables_own_mix(slice_name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Compose-free, per station, before any stamp remap: every drawn grade has positive weight in
    its station's row, and each grade's share over 400 seeds lies within 0.10 of its weight share.

    The table is parsed ONCE and handed to every draw (the loader has its own checks above); the
    draw itself -- station, weights, stream -- runs unchanged for every seed."""
    table = load_station_table(slice_name=slice_name)
    monkeypatch.setattr(seam_grade_draw, "load_station_table",
                        lambda *, slice_name, path=None: table)
    tallies: dict[str, dict[str, int]] = {station: {} for station in JOURNEY_STATIONS}
    for seed in _SEEDS:
        for seam in draw_seam_grades(woven=False, slice_name=slice_name, key_journey=_ALL_STATIONS, seed=seed).grades:
            assert seam.station == _STATION_OF_BAR[seam.arrival_bar]
            tallies[seam.station][seam.grade] = tallies[seam.station].get(seam.grade, 0) + 1
    for station in JOURNEY_STATIONS:
        weights = grade_weights(types=table[station])
        total: int = sum(weights.values())
        assert set(tallies[station]) <= set(weights), (station, tallies[station], weights)
        for grade, weight in weights.items():
            share: float = tallies[station].get(grade, 0) / len(_SEEDS)
            assert abs(share - weight / total) <= _SHARE_TOLERANCE, (station, grade, share, weight / total)


# ---------------------------------------------------------------------------
# The data: the roster's declarations and the committed tables
# ---------------------------------------------------------------------------


def _seam_genres() -> list[Path]:
    return [p for p in sorted(_GENRES.glob("*.yaml"))
            if (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("confirm_key_seams") is True]


@pytest.mark.parametrize("genre_file", _seam_genres(), ids=lambda p: p.stem)
def check_every_seam_confirming_genre_declares_a_table_that_loads(genre_file: Path) -> None:
    declared: object = yaml.safe_load(genre_file.read_text(encoding="utf-8")).get("cadence_vocabulary")
    assert isinstance(declared, str) and declared, (
        f"{genre_file.name} sets confirm_key_seams but declares no cadence_vocabulary")
    assert any(load_station_table(slice_name=declared).values()), declared


@pytest.mark.parametrize("genre_file", _seam_genres(), ids=lambda p: p.stem)
def check_the_resolver_carries_each_declared_vocabulary_to_the_brief(genre_file: Path) -> None:
    """The declaration reaches the draw: `resolve` puts the genre file's `cadence_vocabulary` on the
    ResolvedBrief the imitative model hands to `draw_seam_grades`, beside the seam flag it serves."""
    declared: object = yaml.safe_load(genre_file.read_text(encoding="utf-8")).get("cadence_vocabulary")
    brief = resolve(genres_dir=_GENRES, affects_dir=_AFFECTS, brief={"genre": genre_file.stem})
    assert brief.confirm_key_seams is True
    assert brief.cadence_vocabulary == declared, (genre_file.name, brief.cadence_vocabulary)


@pytest.mark.parametrize("vocabulary", ["../inventions", "inventions/..", "a\\b", ".", ".."])
def check_the_resolver_refuses_a_vocabulary_that_is_a_path(vocabulary: str) -> None:
    """REJECT: the slice becomes a path component under data/mined/, so a separator or a dot
    component is refused at resolve time, by `brief_slice.slice_name`, naming the key."""
    genre: str = _seam_genres()[0].stem
    with pytest.raises(AssertionError, match=r"genre key `cadence_vocabulary: .*must name ONE folder"):
        resolve(genres_dir=_GENRES, affects_dir=_AFFECTS,
                brief={"genre": genre, "cadence_vocabulary": vocabulary})


@pytest.mark.parametrize("where", _MINED_TABLES, ids=lambda p: p.parent.name)
def check_every_committed_table_loads_or_fails_only_the_bound(where: Path) -> None:
    if _max_share(where) > Fraction(1, 2):
        with pytest.raises(AssertionError, match="does not suffice"):
            load_station_table(slice_name=where.parent.name)
        return
    assert set(load_station_table(slice_name=where.parent.name)) == set(JOURNEY_STATIONS)
