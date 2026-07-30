"""Pure parser for docs/Tier6_Reference/bach_catalogue.yaml work records (spec S9).

The catalogue was markdown tables of 11 cells until 2026-07-30; it is now a YAML list,
sorted by BWV, each record carrying `bwv`, `kind`, `section`, `genre`, `title` and the
optional `key`/`scoring`/`date`/`time_sig`/`meter`/`score_keys`/`score_source`. The move
was made because the markdown lines ran to 494 characters and were truncated on the right
when read, and because a BWV-sorted file cannot carry genre in its section headings.

Two things carry over unchanged, because they are the contract and not the format:

  * only `kind: work` records create works (population design S1a); movement and section
    records never do;
  * a record whose `bwv` does not normalise to (number, letter, variant) -- multi-token
    cells, '161, v2'-style oddities -- is SKIPPED and counted, never guessed at.

Two fields are new: `section` (bibliographic -- cantata, organ, keyboard ...) and `genre`
(musical form -- fugue, gavotte, prelude-and-fugue ...). Genre is empty for 124 of 1901
records where the title states none; empty is a real answer, not a gap to fill, since the
alternative is re-deriving it from the section it was supposed to be independent of.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

import yaml

# integer + optional letter suffix + optional dotted version: '1', '846a', '4.2'
_WORK_KEY = re.compile(r"^(\d+)([a-z]?)(?:\.(\d+))?$")


@dataclass(frozen=True)
class CatalogueWork:
    catalog_number: str          # integer + letter as written: '846a'
    variant: str                 # '.1' / '.2' or ''
    title: str
    section: str                 # bibliographic bucket: 'organ', 'cantata', ...
    genre: str                   # musical form: 'fugue', 'prelude-and-fugue', '' if none
    work_key: str | None
    scoring: str | None
    composed: str | None
    catalog_row: int             # 1-based record index -- the file's stable id


@dataclass(frozen=True)
class CatalogueParse:
    works: tuple[CatalogueWork, ...]     # file order, every parseable work record
    unparseable_rows: tuple[int, ...]    # work records whose bwv fits no key


def _text(record: dict, field: str) -> str:
    """A field as a stripped string. The catalogue is external data, so a number where a
    string was meant (`bwv: 1027`) is coerced rather than crashing the build."""
    value = record.get(field, "")
    return "" if value is None else str(value).strip()


def parse_catalogue(path: str) -> CatalogueParse:
    assert os.path.isfile(path), f"catalogue not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        records = yaml.safe_load(handle)
    assert isinstance(records, list), (
        f"{path}: expected a YAML list of catalogue records, got "
        f"{type(records).__name__}")
    works: list[CatalogueWork] = []
    unparseable: list[int] = []
    for index, record in enumerate(records, start=1):
        assert isinstance(record, dict), (
            f"{path}: record {index} is a {type(record).__name__}, not a mapping")
        if _text(record, "kind") != "work":
            continue
        match = _WORK_KEY.match(_text(record, "bwv"))
        if match is None:
            unparseable.append(index)
            continue
        number, letter, version = match.groups()
        works.append(CatalogueWork(
            catalog_number=number + letter,
            variant=f".{version}" if version else "",
            title=_text(record, "title"),
            section=_text(record, "section"),
            genre=_text(record, "genre"),
            work_key=_text(record, "key") or None,
            scoring=_text(record, "scoring") or None,
            composed=_text(record, "date") or None,
            catalog_row=index))
    assert works, (
        f"{path}: no parseable work records -- every record was skipped. Either the file "
        f"lost its `kind: work` entries or its `bwv` values stopped normalising."
    )
    return CatalogueParse(works=tuple(works), unparseable_rows=tuple(unparseable))
