"""Pure parser for docs/Tier6_Reference/bach_catalogue.yaml (ENT E16).

The file is a list of WORKS, each nesting the `movements:` it is made of. There is no
`kind` field: a record is a work because it is top-level and a movement because it is
nested, so the shape carries what the field used to assert and the two can never
disagree. A movement's `ordinal` IS `tMovement.ordinal` -- its position in the work --
so the join (catalog, number, ordinal) needs no bridging rule.

Nothing is skipped. The old reader counted records whose key did not normalise and
carried on; that was a quiet-loss mechanism dressed as tolerance, and it existed only
because the markdown conversion produced junk keys. A malformed record now THROWS with
the offending value in the message: the catalogue is generated and checked, so a record
this reader cannot understand is a defect in the file, not a fact about Bach.

The build consumes this ONCE, at build time (E11). After that the DB is authoritative
and nothing joins back here -- which is why the file may be, and is, a strict superset
of tWork.
"""
from __future__ import annotations

import collections
import os
import re
from dataclasses import dataclass

import yaml

# The integer plus any letter or suffix exactly as the catalogue writes it: 846a, 872a,
# 248I, 1052R. Case matters -- '248I' is a Christmas Oratorio part, '248i' is nothing.
_NUMBER = re.compile(r"^\d+[A-Za-z]*$")

_WORK_FIELDS = frozenset({
    "catalog", "number", "title", "section", "genre", "key", "scoring", "date",
    "time_sig_aggregate", "meter_aggregate", "score_keys_aggregate", "score_source",
    "movements"})
_MOVEMENT_FIELDS = frozenset({
    "ordinal", "title", "genre", "key", "scoring", "date",
    "time_sig", "meter", "score_keys", "score_source"})


@dataclass(frozen=True)
class CatalogueMovement:
    ordinal: int                 # position in the WORK -- tMovement.ordinal (E2)
    title: str                   # '' where the catalogue names none
    genre: str
    movement_key: str | None
    scoring: str | None
    composed: str | None
    time_sig: str | None         # this movement's OWN metre; the only metre E13 may use


@dataclass(frozen=True)
class CatalogueWork:
    catalog: str                 # 'BWV' | 'BWV Anh'
    catalog_number: str          # '846a', '248I', '1052R'
    title: str
    section: str                 # bibliographic bucket: 'organ', 'cantata', ...
    genre: str                   # musical form: 'fugue', ... '' where none is stated
    work_key: str | None
    scoring: str | None
    composed: str | None
    movements: tuple[CatalogueMovement, ...]


@dataclass(frozen=True)
class CatalogueParse:
    works: tuple[CatalogueWork, ...]


def _text(record: dict, field: str) -> str:
    """A field as a stripped string. The catalogue is external data, so a number where a
    string was meant (`number: 1027`) is coerced rather than crashing the build."""
    value = record.get(field)
    return "" if value is None else str(value).strip()


def _movement(raw: object, *, where: str) -> CatalogueMovement:
    assert isinstance(raw, dict), (
        f"{where}: a movement is a {type(raw).__name__}, not a mapping")
    unknown = sorted(set(raw) - _MOVEMENT_FIELDS)
    assert not unknown, (
        f"{where}: movement carries unknown field(s) {unknown} -- fix the spelling or "
        f"add the field to _MOVEMENT_FIELDS; a field this reader drops is a field the "
        f"build silently loses.")
    ordinal = raw.get("ordinal")
    assert isinstance(ordinal, int) and ordinal >= 1, (
        f"{where}: movement ordinal is {ordinal!r}; it must be an integer >= 1, because "
        f"it IS the movement's position in the work (tMovement.ordinal).")
    stated = [f for f in _MOVEMENT_FIELDS - {"ordinal"} if _text(raw, f)]
    assert stated, (
        f"{where}: movement {ordinal} states nothing but its ordinal -- a record that "
        f"carries no fact should not be in the file.")
    return CatalogueMovement(
        ordinal=ordinal, title=_text(raw, "title"), genre=_text(raw, "genre"),
        movement_key=_text(raw, "key") or None, scoring=_text(raw, "scoring") or None,
        composed=_text(raw, "date") or None, time_sig=_text(raw, "time_sig") or None)


def _work(raw: object, *, index: int) -> CatalogueWork:
    assert isinstance(raw, dict), (
        f"record {index} is a {type(raw).__name__}, not a mapping")
    unknown = sorted(set(raw) - _WORK_FIELDS)
    assert not unknown, (
        f"record {index} carries unknown field(s) {unknown} -- fix the spelling or add "
        f"the field to _WORK_FIELDS.")
    catalog, number = _text(raw, "catalog"), _text(raw, "number")
    assert catalog, f"record {index} states no catalog; a work is catalog + number (E1)"
    assert _NUMBER.match(number), (
        f"record {index} ({catalog} {number!r}): a catalogue number is digits followed "
        f"by any letter suffix, exactly as the catalogue writes it -- '846a', '248I'.")
    assert _text(raw, "section"), f"{catalog} {number}: states no section"
    movements = tuple(_movement(m, where=f"{catalog} {number}")
                      for m in raw.get("movements") or ())
    ordinals = [m.ordinal for m in movements]
    assert len(set(ordinals)) == len(ordinals), (
        f"{catalog} {number}: movement ordinals repeat ({sorted(ordinals)}) -- one work "
        f"cannot hold two movement {ordinals[0]}s, and tMovement enforces it.")
    return CatalogueWork(
        catalog=catalog, catalog_number=number, title=_text(raw, "title"),
        section=_text(raw, "section"), genre=_text(raw, "genre"),
        work_key=_text(raw, "key") or None, scoring=_text(raw, "scoring") or None,
        composed=_text(raw, "date") or None, movements=movements)


def parse_catalogue(path: str) -> CatalogueParse:
    """Every work in the file, in file order. Throws on anything it cannot read."""
    assert os.path.isfile(path), f"catalogue not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        records = yaml.safe_load(handle)
    assert isinstance(records, list), (
        f"{path}: expected a YAML list of works, got {type(records).__name__}")
    assert records, f"{path}: holds no works"
    works = tuple(_work(raw, index=index) for index, raw in enumerate(records, start=1))
    seen = collections.Counter((w.catalog, w.catalog_number) for w in works)
    duplicates = sorted(k for k, n in seen.items() if n > 1)
    assert not duplicates, (
        f"{path}: {len(duplicates)} work key(s) appear twice, e.g. {duplicates[:5]} -- "
        f"catalog + number is a work's whole identity (E1), so a repeat is two records "
        f"claiming to be one work.")
    return CatalogueParse(works=works)
