"""One pass over every source name, indexed for phase 2's cross-source questions.

Three questions need the WHOLE roster, not one file: does another source of this work
carry a movement ordinal (so a suffix-less file is a combined encoding, not movement
1)? how many movements do the split siblings attest (the marker count oracle)? and
does this work's series contain a `_00` (so all its ordinals shift +1)? Answering
them per file would re-parse 1892 names per file; the index answers each in O(1).
"""
from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass, field

from corpus.tools.canonical.source_names import (MovementRules, SourceName,
                                          parse_source_name)
from corpus.tools.canonical.work_identify import WorkMatch, resolve_foreign, resolve_work


@dataclass(frozen=True)
class SourceIndex:
    names: dict[int, SourceName]
    works: dict[int, int | None]
    ambiguities: tuple[str, ...]
    _ordinals: dict[tuple[str, str], set[int]] = field(default_factory=dict)
    _work_numbers: dict[int, tuple[str, str]] = field(default_factory=dict)
    _shift_groups: frozenset[str] = frozenset()

    def ordered_sources(self) -> list[tuple[int, SourceName]]:
        return sorted(self.names.items(), key=lambda kv: kv[1].path)

    def work_of(self, source_id: int) -> int | None:
        return self.works[source_id]

    def shifts_ordinals(self, name: SourceName) -> bool:
        return bool(name.shift_group) and name.shift_group in self._shift_groups

    def attested_movement_count(self, *, work_id: int) -> int | None:
        """How many distinct ordinals this work's OTHER files claim (None if none)."""
        found = self._ordinals.get(self._work_numbers.get(work_id, ("", "")), set())
        return len(found) or None

    def is_single_movement(self, conn: sqlite3.Connection, *, work_id: int,
                           source_id: int, rules: MovementRules) -> bool:
        """A suffix-less file is movement 1 only if nothing says the work is bigger."""
        if self.attested_movement_count(work_id=work_id) is not None:
            return False
        title = conn.execute("SELECT title FROM tWork WHERE ID = ?",
                             (work_id,)).fetchone()[0]
        words = {w.strip(",.;:()").lower() for w in str(title).split()}
        return not words & {t.lower() for t in rules.multi_movement_titles}


_BWV = "BWV"


def _match_work(conn: sqlite3.Connection, *, name: SourceName) -> WorkMatch:
    """Catalogue lookup for BWV; filename-minted identity for the other catalogues."""
    if name.catalog == _BWV:
        return resolve_work(conn, number=name.number, letter=name.letter)
    return resolve_foreign(conn, catalog=name.catalog, number=name.number,
                           title=_work_title(name=name))


def _work_title(*, name: SourceName) -> str:
    """A foreign work's title: the filename's leading segment, its collection name."""
    stem = os.path.splitext(os.path.basename(name.path))[0]
    return stem.split(" - ")[0].strip()


def build_index(conn: sqlite3.Connection, *, rules: MovementRules) -> SourceIndex:
    names: dict[int, SourceName] = {}
    works: dict[int, int | None] = {}
    ordinals: dict[str, set[int]] = {}
    work_numbers: dict[int, str] = {}
    shifts: set[str] = set()
    ambiguities: list[str] = []
    for source_id, path in conn.execute("SELECT ID, path FROM tSource ORDER BY path"):
        name = parse_source_name(str(path), rules=rules)
        names[int(source_id)] = name
        # Keyed by (number, letter): BWV818 and BWV818a are DIFFERENT works, so a
        # variant must not inherit its base work's ordinals and be mistaken for a
        # multi-movement one (or vice versa).
        if name.ordinal is not None:
            ordinals.setdefault((name.number, name.letter), set()).add(name.ordinal)
        if name.ordinal == 0 and name.shift_group:
            shifts.add(name.shift_group)
        if not name.number:
            works[int(source_id)] = None
            continue
        match = _match_work(conn, name=name)
        works[int(source_id)] = match.work_id
        if match.work_id is not None:
            work_numbers.setdefault(match.work_id, (name.number, name.letter))
        if match.note and match.work_id is not None:
            ambiguities.append(f"{path}: {match.note}")
    return SourceIndex(names=names, works=works, ambiguities=tuple(ambiguities),
                       _ordinals=ordinals, _work_numbers=work_numbers,
                       _shift_groups=frozenset(shifts))
