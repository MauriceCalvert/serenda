"""The W3 seam-grade DRAW: how each interior key arrival is approached (fingerprints_w3_seams.md).

The population is S0's mined interior-cadence table (`data/mined/<slice>/interior_cadence.yaml`,
`cleaned.by_station`): at each journey STATION, how often Bach confirms an area with each cadence
TYPE. A type is read as the grade of approach it implies (`_GRADE_OF_TYPE`), and each interior
arrival draws its grade from its own station's row -- one draw per arrival, in bar order, on its
own axis stream, so a seam's grade never depends on which other seams a carried cadence takes.

The slice is the genre's `cadence_vocabulary`. A slice's table SUFFICES when no single work holds
more than half of its cleaned rows (charter S5.1 item 8, the bound stated with W3): what corrupts a
categorical mix is one piece dominating it, not a work count. A table past the bound is refused
here, so a genre that declares it fails at compose time and is told to declare the proxy instead.

This module draws; `harmonic_planner_seam_grade` stamps. Each record also says what its surface
can carry (`SeamGrade.stamp`): an imitative arrival is an entry's tonic, which a deceptive landing
cannot turn aside (D7), and the WOVEN sinfonia stamps every seam light until W8 S5 lets the weave
draw against the grid (charter S5.1 item 18, ruled 2026-09-23). The draw itself never reads the
surface, so a seam's drawn grade is the same on either. The L1 `SeamTable` line is the weights,
the L1 `SeamGrades` line the draw -- what Chaz checks against the table; the stamp's L2h lines are
what he checks against the grid.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from axis_draw.axis_streams import axis_rng
from common.constants import (
    CORPUS_CADENCE_TYPES,
    JOURNEY_STATIONS,
    MINED_DIR,
    SEAM_GRADES,
    SEED_AXIS_SEAM_GRADE_SALT,
)
from planner.development_stations import seam_station
from tracer import NULL_TRACER, Tracer

StationTable = dict[str, dict[str, int]]

_TABLE: str = "interior_cadence.yaml"
# A cadence TYPE -> the grade of approach it implies. A full close is prepared (approach); an
# imperfect or plagal one is the light pivot; a half close -- the Phrygian included, which tCadence
# rates at the half cadence's strength -- is the elided half-cadence feel (dwell). `unknown` has no
# grade and the loader refuses it.
_GRADE_OF_TYPE: dict[str, str] = {
    "PAC": "approach", "IAC": "light", "plagal": "light",
    "HC": "dwell", "Phrygian": "dwell", "deceptive": "deceptive",
    # An EVADED close (DCML's EC, only an expert score names one) withholds its arrival as the
    # deceptive close does: the same grade.
    "evaded": "deceptive",
}
_FLOOR: dict[str, int] = {"light": 1}     # an empty station: the ruled floor, the plain pivot
# What an imitative EPISODE seam stamps of each drawn grade (D7): the arrival is an entry's tonic
# statement, which a deceptive landing cannot turn aside, so `deceptive` stamps the light pivot.
_EPISODE_STAMP: dict[str, str] = {
    "light": "light", "approach": "approach", "dwell": "dwell", "deceptive": "light",
}
# The woven surface's one stamp (charter S5.1 item 18): no first half, only the light pivot.
_WOVEN_STAMP: str = "light"
assert set(_EPISODE_STAMP) == set(SEAM_GRADES), (
    f"_EPISODE_STAMP maps {sorted(_EPISODE_STAMP)}, SEAM_GRADES is {SEAM_GRADES}: every grade needs a stamp")
_MAX_WORK_SHARE: Fraction = Fraction(1, 2)


@dataclass(frozen=True)
class SeamGrade:
    """One interior arrival's drawn grade, where on the journey it stands, and whether its surface
    is the woven sinfonia's (default False: an ordinary imitative episode)."""
    arrival_bar: int
    from_key: str
    incoming: str
    station: str
    grade: str
    woven: bool = False

    @property
    def stamp(self) -> str:
        """The grade the imitative stamp WRITES: the drawn one, save that `deceptive` stamps light
        (D7) and a woven surface stamps every seam light (charter S5.1 item 18)."""
        assert self.grade in _EPISODE_STAMP, (
            f"seam grade {self.grade!r} at bar {self.arrival_bar} is not one of {tuple(_EPISODE_STAMP)}")
        return _WOVEN_STAMP if self.woven else _EPISODE_STAMP[self.grade]


@dataclass(frozen=True)
class SeamGrades:
    """Every interior arrival's drawn grade, in bar order, and the slice they were drawn from."""
    slice_name: str
    grades: tuple[SeamGrade, ...]

    def at(self, *, arrival_bar: int, incoming: str) -> SeamGrade:
        """The grade drawn for the arrival at *arrival_bar*, whose incoming key must agree."""
        found: list[SeamGrade] = [g for g in self.grades if g.arrival_bar == arrival_bar]
        assert len(found) == 1, (
            f"{len(found)} seam grades drawn for bar {arrival_bar} (drawn at "
            f"{[g.arrival_bar for g in self.grades]}): the grades were drawn over a different key "
            f"journey than the grid is planned on")
        assert found[0].incoming == incoming, (
            f"the grade drawn for bar {arrival_bar} enters {found[0].incoming}, the grid's seam "
            f"enters {incoming}: the draw and the grid read different key journeys")
        return found[0]


def _counts(*, where: Path, station: str, types: object) -> dict[str, int]:
    """One station's `{type: count}` row, every type and count checked (external data)."""
    assert isinstance(types, dict), (
        f"{where}: station {station!r} must map cadence types to counts, got {types!r}")
    for ctype, count in types.items():
        assert ctype in CORPUS_CADENCE_TYPES, (
            f"{where}: station {station!r} holds type {ctype!r}, outside {CORPUS_CADENCE_TYPES}; "
            f"the table and the corpus disagree on the vocabulary -- re-mine the slice")
        assert ctype != "unknown", (
            f"{where}: station {station!r} holds {count} `unknown` cadence(s) -- an unclassified "
            f"arrival cannot grade a seam; the mine must classify it or drop it")
        assert type(count) is int and count >= 0, (
            f"{where}: station {station!r} type {ctype!r} has count {count!r}, not a non-negative int")
    return dict(types)


def _assert_share(*, where: Path, per_work: dict, total: int) -> None:
    """The D1 bound: no single work may hold more than half of the cleaned rows."""
    assert total > 0, (
        f"{where}: the table holds no cleaned rows and grades nothing -- declare a slice with rows")
    work, rows = max(per_work.items(), key=lambda item: len(item[1]))
    assert Fraction(len(rows), total) <= _MAX_WORK_SHARE, (
        f"{where}: {work} holds {len(rows)} of the {total} cleaned rows ({len(rows) / total:.0%}), "
        f"past the half the draw may rest on one piece -- its own table does not suffice (charter "
        f"S5.1 item 8); declare the proxy in the genre YAML, `cadence_vocabulary: inventions`")


def load_station_table(*, slice_name: str, path: Path | None = None) -> StationTable:
    """`cleaned.by_station` of *slice_name*'s interior-cadence table, every station present."""
    where: Path = path if path is not None else MINED_DIR / slice_name / _TABLE
    assert where.is_file(), (
        f"missing {where}: the genre's cadence_vocabulary names the {slice_name!r} slice, whose "
        f"interior cadences grade the key seams -- run "
        f"`tools/research/mine_interior_cadence.py --db <canonical.db> --slice {slice_name}`")
    doc: object = yaml.safe_load(where.read_text(encoding="utf-8"))
    cleaned: object = doc.get("cleaned") if isinstance(doc, dict) else None
    assert isinstance(cleaned, dict) and all(
        isinstance(cleaned.get(key), dict) for key in ("by_station", "per_work")), (
        f"{where} must carry `cleaned.by_station` and `cleaned.per_work` mappings; re-mine the slice")
    by_station: dict = cleaned["by_station"]
    assert set(by_station) == set(JOURNEY_STATIONS), (
        f"{where}: stations {sorted(by_station)} are not exactly {list(JOURNEY_STATIONS)}")
    table: StationTable = {
        station: _counts(where=where, station=station, types=by_station[station])
        for station in JOURNEY_STATIONS}
    per_work: dict = cleaned["per_work"]
    assert all(isinstance(rows, list) for rows in per_work.values()), (
        f"{where}: every `cleaned.per_work` value must be a list of cadence rows")
    total: int = sum(len(rows) for rows in per_work.values())
    assert sum(sum(types.values()) for types in table.values()) == total, (
        f"{where}: by_station counts {sum(sum(t.values()) for t in table.values())} cadences, "
        f"per_work lists {total} rows -- the two halves of the table disagree; re-mine the slice")
    _assert_share(where=where, per_work=per_work, total=total)
    return table


def grade_weights(*, types: dict[str, int]) -> dict[str, int]:
    """One station's type counts -> grade weights, in SEAM_GRADES order, zero weights dropped; an
    empty station takes the floor."""
    assert set(types) <= set(_GRADE_OF_TYPE), (
        f"types {sorted(set(types) - set(_GRADE_OF_TYPE))} have no grade; load the table first")
    weights: dict[str, int] = {
        grade: sum(n for ctype, n in types.items() if _GRADE_OF_TYPE[ctype] == grade)
        for grade in SEAM_GRADES}
    return {grade: w for grade, w in weights.items() if w > 0} or dict(_FLOOR)


def _table_line(*, slice_name: str, table: StationTable) -> str:
    cells: list[str] = [
        f"{station}=" + ("floor" if not any(table[station].values()) else ",".join(
            f"{grade}:{w}" for grade, w in grade_weights(types=table[station]).items()))
        for station in JOURNEY_STATIONS]
    return f"L1 SeamTable {slice_name}: {' '.join(cells)}"


def draw_seam_grades(
    *, slice_name: str, key_journey: list[tuple[int, str]], seed: int, woven: bool,
    tracer: Tracer = NULL_TRACER,
) -> SeamGrades:
    """Draw every interior arrival's grade from its station's row of *slice_name*'s table. *woven*
    names the surface the grades will be stamped on (the woven sinfonia's stamps light, charter
    S5.1 item 18); it never enters the draw, so the same seed draws the same grades either way."""
    assert slice_name, (
        "the genre confirms its key seams but declares no `cadence_vocabulary:` -- name the slice "
        "whose data/mined/<slice>/interior_cadence.yaml grades them (a thin genre declares the "
        "`inventions` proxy, charter S5.1 item 8)")
    keys: list[str] = [key for _bar, key in key_journey]
    assert all(a != b for a, b in zip(keys, keys[1:])), (
        f"key journey {key_journey} repeats a key at consecutive arrivals: a seam must change key")
    assert all(a < b for (a, _k), (b, _j) in zip(key_journey, key_journey[1:])), (
        f"key journey {key_journey} is not in strictly ascending bar order: the draw consumes one "
        f"value per arrival in bar order (D5), so an unsorted journey would reorder every station")
    table: StationTable = load_station_table(slice_name=slice_name)
    rng: random.Random = axis_rng(seed=seed, salt=SEED_AXIS_SEAM_GRADE_SALT)
    grades: list[SeamGrade] = []
    for (_bar, from_key), (bar, incoming) in zip(key_journey, key_journey[1:]):
        station: str = seam_station(key_journey=key_journey, arrival_bar=bar)
        weights: dict[str, int] = grade_weights(types=table[station])
        grade: str = rng.choices(tuple(weights), weights=tuple(weights.values()))[0]
        grades.append(SeamGrade(
            arrival_bar=bar, from_key=from_key, incoming=incoming, station=station, grade=grade,
            woven=woven))
    tracer.trace_decision(_table_line(slice_name=slice_name, table=table))
    tracer.trace_decision(f"L1 SeamGrades {slice_name}: " + (", ".join(
        f"{g.incoming}@{g.arrival_bar} {g.grade} ({g.station})" for g in grades)
        or "no interior arrival") + (" [woven: every seam stamps light until W8 S5]" if woven else ""))
    return SeamGrades(slice_name=slice_name, grades=tuple(grades))
