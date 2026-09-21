"""The GENRE half of a slice descriptor: which genres the corpus in front of us actually
carries, how much of it they label, and the lower bound a genre slice therefore is.

Split out of `selection` for M008. The division is a real one rather than a size cut:
`selection` answers *which movements*, and this module answers the prior question *is
this genre a genre this corpus states, and what does asking for it leave out*. Every
name here is re-exported by `selection`, so no importer moves.

Nothing here infers a genre from a title -- `selection`'s own docstring states why, and
the reason belongs beside the selection story rather than duplicated here.
"""
from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from analysis.io.selection import Slice

# `Slice` field -> the `vMovement` column it filters. The column names are fixed HERE and
# never come from a caller: they are interpolated into SQL, so an open string would be an
# injection seam in a module every analysis tool imports.
GENRE_FIELDS: dict[str, str] = {"genre": "genre", "work_genre": "work_genre"}


def has_column(conn: sqlite3.Connection, column: str) -> bool:
    return any(row[1] == column for row in conn.execute("PRAGMA table_info(vMovement)"))


def genre_vocabulary(conn: sqlite3.Connection, field: str) -> tuple[str, ...]:
    """Every genre the corpus in front of us actually carries, in catalogue spelling.

    The vocabulary is READ from the corpus rather than hardcoded here: a genre list in
    this module would be a second source of truth that goes stale the first time the
    catalogue gains a dance, and would then reject a genre the corpus holds.
    """
    column = GENRE_FIELDS[field]
    assert has_column(conn, column), (
        f"vMovement has no {column!r} column, so this corpus cannot be addressed by "
        f"{field}. The genre columns are canonical-schema fields written from the "
        f"catalogue at build time; a legacy composer DB has neither.")
    rows = conn.execute(
        f"SELECT DISTINCT {column} FROM vMovement "
        f"WHERE COALESCE({column}, '') <> '' ORDER BY {column}").fetchall()
    return tuple(str(r[0]) for r in rows)


def genre_coverage(conn: sqlite3.Connection, field: str) -> tuple[int, int]:
    """`(movements carrying this genre, movements in the corpus)`."""
    column = GENRE_FIELDS[field]
    row = conn.execute(
        f"SELECT SUM(CASE WHEN COALESCE({column}, '') <> '' THEN 1 ELSE 0 END), COUNT(*) "
        f"FROM vMovement").fetchone()
    return int(row[0] or 0), int(row[1] or 0)


def resolve_genre(conn: sqlite3.Connection, field: str, wanted: str) -> str:
    """The catalogue's own spelling of `wanted`, or a throw naming the vocabulary.

    Case and surrounding space are the caller's typing, not a different genre, so they
    are normalised. Anything else that fails to match is a TYPO and must be loud: the
    silent alternative returns nothing, which is indistinguishable from a corpus that
    genuinely holds no such genre.
    """
    vocabulary = genre_vocabulary(conn, field)
    hit = [known for known in vocabulary if known.lower() == wanted.strip().lower()]
    assert hit, (
        f"{field}={wanted!r} is not a genre this corpus carries. It holds "
        f"{len(vocabulary)}: {', '.join(vocabulary)}.")
    return hit[0]


def coverage_note(conn: sqlite3.Connection, sl: "Slice") -> str:
    """The bound a genre slice carries, or `''` when it names no genre.

    A genre filter can only ever find movements the catalogue gave a genre to, so on a
    thin catalogue the slice is a LOWER BOUND on the family. Saying so is the difference
    between an analysis of Bach's preludes and an analysis of the preludes Bach's
    catalogue happens to label -- and `select_movements` says it whether or not the
    caller asks, because the caller who most needs to hear it is the one who did not
    think to.
    """
    parts: list[str] = []
    for field in GENRE_FIELDS:
        if not getattr(sl, field):
            continue
        carrying, total = genre_coverage(conn, field)
        if carrying >= total:
            continue
        parts.append(
            f"{field}: {total - carrying} of {total} movements carry no {field} in the "
            f"catalogue, so slice {sl.name!r} is a LOWER BOUND on that family")
    return "; ".join(parts)
