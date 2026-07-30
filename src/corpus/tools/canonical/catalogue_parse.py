"""Pure parser for docs/Tier6_Reference/bach_catalogue.md work rows (spec S9).

The catalogue is markdown tables of 11 cells: BWV | Kind | Date | Title | Key |
Scoring | Time sig | Meter | Score keys | Score source | DB ids. Only Kind=work rows
create works (population design S1a); movement/section rows never do. A work row
whose BWV cell does not normalise to (number, letter, variant) -- multi-token cells,
'161, v2'-style oddities -- is skipped and counted, never guessed at.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

# integer + optional letter suffix + optional dotted version: '1', '846a', '4.2'
_WORK_KEY = re.compile(r"^(\d+)([a-z]?)(?:\.(\d+))?$")
_CELLS_EXPECTED = 11


@dataclass(frozen=True)
class CatalogueWork:
    catalog_number: str          # integer + letter as written: '846a'
    variant: str                 # '.1' / '.2' or ''
    title: str
    work_key: str | None
    scoring: str | None
    composed: str | None
    catalog_row: int             # 1-based line number -- the file's only stable id


@dataclass(frozen=True)
class CatalogueParse:
    works: tuple[CatalogueWork, ...]     # file order, every parseable work row
    unparseable_rows: tuple[int, ...]    # work rows whose BWV cell fits no key


def _row_cells(line: str) -> tuple[str, ...] | None:
    if not line.startswith("|"):
        return None
    cells = tuple(c.strip() for c in line.strip().strip("|").split("|"))
    if len(cells) != _CELLS_EXPECTED:
        return None
    if cells[0] == "BWV" or set(cells[0]) <= {"-", ":", " "}:
        return None
    return cells


def parse_catalogue(path: str) -> CatalogueParse:
    assert os.path.isfile(path), f"catalogue not found: {path!r}"
    works: list[CatalogueWork] = []
    unparseable: list[int] = []
    with open(path, encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, start=1):
            cells = _row_cells(line)
            if cells is None or cells[1] != "work":
                continue
            match = _WORK_KEY.match(cells[0])
            if match is None:
                unparseable.append(lineno)
                continue
            number, letter, version = match.groups()
            works.append(CatalogueWork(
                catalog_number=number + letter,
                variant=f".{version}" if version else "",
                title=cells[3],
                work_key=cells[4] or None,
                scoring=cells[5] or None,
                composed=cells[2] or None,
                catalog_row=lineno))
    assert works, (
        f"{path}: no parseable work rows -- the catalogue's table layout changed; "
        f"fix _row_cells to match it."
    )
    return CatalogueParse(works=tuple(works), unparseable_rows=tuple(unparseable))
