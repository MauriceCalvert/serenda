"""Movement selection over the canonical corpus -- the successor to `worksets`.

A legacy work-set did two jobs: pick a family of pieces, then DEDUP the duplicate
encodings down to one per index (the `most_tracks`/`max_id` tiebreak reproducing
`extract_features.canonical_set`). On `canonical.db` the second job is already done, and
done better: `tEncoding.is_canonical = 1` picks one encoding per movement by the S6
quality vector, and `vMovement` exposes exactly those 1,226 canonical movements. So the
tiebreak machinery is not repointed here -- it is DELETED. Selection is now only "which
movements", never "which encoding of this movement".

Ids are addressed by CATALOGUE, never by row id. Movement ids do not survive a rebuild
(S13), so a descriptor pinning raw ids goes stale silently the next time the corpus is
built -- which is exactly how the six legacy work-sets died. `BWV 846` does not go stale.
A `Slice` therefore names a catalogue and optional numbers, and resolves to ids at read
time against the corpus in front of it.

GENRE is the other address, and it is what makes "analyse Bach's allemandes" a slice
rather than a hand-listed set of numbers and ordinals. There are two levels of it and
they are different questions, so they are two filters:

- `--genre` reads `vMovement.genre` -- the MOVEMENT's own genre (`allemande`, `gigue`,
  `chorale`), which is what a dance-family analysis wants;
- `--work-genre` reads `vMovement.work_genre` -- the WORK's genre (`prelude-and-fugue`,
  `suite`, `concerto`), which is what a repertoire-family analysis wants.

Both are CATALOGUE-authored (`docs/Tier6_Reference/bach_catalogue.yaml`) and drawn from a
DECLARED vocabulary: `tGenre`, seeded from `genre_vocabulary.yaml` and gated by certify
invariant 16 since 2026-08-03. `--genre`'s legal values are therefore queryable --
`SELECT genre FROM tGenre WHERE container = 0` -- rather than being whatever a writer put
in the column; `--work-genre` additionally admits the containers and the `-and-` compounds.

Nothing here infers either from a title. That is deliberate and it is the whole design decision:
`title_authority` is `filename` or `track_name` for 883 of the corpus's 1,322 movements,
i.e. the title is whatever the source file happened to be called -- one is an email
address, another carries C.P.E. Bach's Wq numbering. A title->genre map over that would
be a fixer over unauthored data, inventing a genre the catalogue never asserted. Where a
movement genre is missing the fix belongs in the catalogue, at source -- and the
2026-08-02 pass did that, taking movement genre from a projected 192 to 523 of 1,322 at
the next rebuild.

Which means a genre slice is a LOWER BOUND wherever the catalogue is thin, and that bound
is announced rather than left to be discovered (`coverage_note`): `--genre prelude`
returning 15 movements must not read as "Bach wrote 15 preludes". The bound is not uniform
across families, and the catalogue's own header records which are empty by DECISION
(concerto and trio-sonata movement names are tempo marks; the vocal type words are ruled
out of `genre` entirely -- operator, 2026-08-02) and which by DEFECT (findings 0252, 0253,
0254).
"""
from __future__ import annotations

import argparse
import logging
import os
import sqlite3
from dataclasses import dataclass, replace

logger = logging.getLogger("analysis.selection")

# The corpus every analysis tool reads when nothing names another. bach.db is retired
# read-only and its ids are dead (S12); canonical.db is the live Bach corpus.
DEFAULT_DB = "canonical.db"

# `Slice` field -> the `vMovement` column it filters. The column names are fixed HERE and
# never come from a caller: they are interpolated into SQL, so an open string would be an
# injection seam in a module every analysis tool imports.
_GENRE_FIELDS: dict[str, str] = {"genre": "genre", "work_genre": "work_genre"}


@dataclass(frozen=True)
class Slice:
    """A named set of canonical movements. `catalog` empty = every catalogue;
    `numbers` empty = every number in it. Ordinals select movements within a work
    (1 = first movement); empty = all of them. `genre` is the movement's own genre and
    `work_genre` its work's; empty = unfiltered, and the two AND together with the rest.
    `max_actuators` bounds the TEXTURE (see `add_slice_args`); 0 = unbounded."""
    name: str
    catalog: str = ""
    numbers: tuple[int, ...] = ()
    ordinals: tuple[int, ...] = ()
    genre: str = ""
    work_genre: str = ""
    limit: int = 0                       # 0 = unlimited; a smoke-run cap, not a filter
    max_actuators: int = 0               # 0 = unbounded; a texture FILTER, not a cap
    voice_roles: str = "keyboard_2hand"  # how features.py splits streams (S10.3)


def default_corpus() -> str:
    """The corpus dir: $SERENDA_CORPUS, else <repo>/corpus (the DBs are gitignored, so a
    worktree points at the main checkout). This module lives in src/analysis/io/, so the
    repo root is THREE levels up."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.environ.get("SERENDA_CORPUS") or os.path.normpath(
        os.path.join(here, "..", "..", "..", "corpus"))


def add_slice_args(ap: argparse.ArgumentParser) -> None:
    """The slice flags, added identically by every analysis CLI (A007). No `--workset`:
    the six named descriptors were deleted as unreliable (they pinned dead bach.db ids),
    and a slice is named on the command line until curated ones are redone.

    `--max-actuators` is the one filter that is not a catalogue address, and it earns its
    place because `Slice.voice_roles` is fixed at `keyboard_2hand`: a movement carrying
    five, six or seven actuators is an ORGAN or consort texture, and splitting it into two
    keyboard hands is not a coarser reading of it but a wrong one. `--genre prelude` is the
    live example -- it resolves 126 movements, of which 29 are the BWV 531-569 organ
    preludes with a pedal line. Bounding the texture is therefore part of naming a
    genre-COHERENT slice, not a convenience, and unlike `--limit-movements` it is a filter
    with a musical meaning rather than a smoke-run cap: it selects on what the corpus
    STATES (`vMovement.actuators`), so it re-resolves across a rebuild like every other
    clause here.
    """
    ap.add_argument("--catalog", default="", help="catalogue, e.g. BWV; default all")
    ap.add_argument("--numbers", default="", help="catalogue numbers, comma-separated")
    ap.add_argument("--ordinals", default="", help="movement ordinals, comma-separated")
    ap.add_argument("--genre", default="",
                    help="the MOVEMENT's catalogue genre, e.g. allemande; default all")
    ap.add_argument("--work-genre", default="",
                    help="the WORK's catalogue genre, e.g. prelude-and-fugue; default all")
    ap.add_argument("--limit-movements", type=int, default=0,
                    help="cap the slice after ordering (a smoke run); 0 = no cap")
    ap.add_argument("--max-actuators", type=int, default=0,
                    help="keep only movements with at most this many actuators; 0 = all")


def _ints(raw: str, *, flag: str) -> tuple[int, ...]:
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    bad = [p for p in parts if not p.lstrip("-").isdigit()]
    assert not bad, f"{flag}: expected comma-separated integers, got {bad}"
    return tuple(int(p) for p in parts)


def slice_from_ns(ns: argparse.Namespace, *, name: str) -> Slice:
    """Build the `Slice` an `add_slice_args` parser collected."""
    return Slice(name=name, catalog=str(ns.catalog),
                 numbers=_ints(ns.numbers, flag="--numbers"),
                 ordinals=_ints(ns.ordinals, flag="--ordinals"),
                 genre=str(ns.genre), work_genre=str(ns.work_genre),
                 limit=int(ns.limit_movements),
                 max_actuators=int(ns.max_actuators))


def _has_column(conn: sqlite3.Connection, column: str) -> bool:
    return any(row[1] == column for row in conn.execute("PRAGMA table_info(vMovement)"))


def genre_vocabulary(conn: sqlite3.Connection, field: str) -> tuple[str, ...]:
    """Every genre the corpus in front of us actually carries, in catalogue spelling.

    The vocabulary is READ from the corpus rather than hardcoded here: a genre list in
    this module would be a second source of truth that goes stale the first time the
    catalogue gains a dance, and would then reject a genre the corpus holds.
    """
    column = _GENRE_FIELDS[field]
    assert _has_column(conn, column), (
        f"vMovement has no {column!r} column, so this corpus cannot be addressed by "
        f"{field}. The genre columns are canonical-schema fields written from the "
        f"catalogue at build time; a legacy composer DB has neither.")
    rows = conn.execute(
        f"SELECT DISTINCT {column} FROM vMovement "
        f"WHERE COALESCE({column}, '') <> '' ORDER BY {column}").fetchall()
    return tuple(str(r[0]) for r in rows)


def genre_coverage(conn: sqlite3.Connection, field: str) -> tuple[int, int]:
    """`(movements carrying this genre, movements in the corpus)`."""
    column = _GENRE_FIELDS[field]
    row = conn.execute(
        f"SELECT SUM(CASE WHEN COALESCE({column}, '') <> '' THEN 1 ELSE 0 END), COUNT(*) "
        f"FROM vMovement").fetchone()
    return int(row[0] or 0), int(row[1] or 0)


def _resolve_genre(conn: sqlite3.Connection, field: str, wanted: str) -> str:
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


def coverage_note(conn: sqlite3.Connection, sl: Slice) -> str:
    """The bound a genre slice carries, or `''` when it names no genre.

    A genre filter can only ever find movements the catalogue gave a genre to, so on a
    thin catalogue the slice is a LOWER BOUND on the family. Saying so is the difference
    between an analysis of Bach's preludes and an analysis of the preludes Bach's
    catalogue happens to label -- and `select_movements` says it whether or not the
    caller asks, because the caller who most needs to hear it is the one who did not
    think to.
    """
    parts: list[str] = []
    for field in _GENRE_FIELDS:
        if not getattr(sl, field):
            continue
        carrying, total = genre_coverage(conn, field)
        if carrying >= total:
            continue
        parts.append(
            f"{field}: {total - carrying} of {total} movements carry no {field} in the "
            f"catalogue, so slice {sl.name!r} is a LOWER BOUND on that family")
    return "; ".join(parts)


def _where(sl: Slice) -> tuple[str, dict[str, object]]:
    clauses: list[str] = []
    params: dict[str, object] = {}
    if sl.catalog:
        clauses.append("catalog = :catalog")
        params["catalog"] = sl.catalog
    for field, values in (("catalog_number", sl.numbers), ("ordinal", sl.ordinals)):
        if not values:
            continue
        keys = [f"{field}_{i}" for i, _ in enumerate(values)]
        clauses.append(f"{field} IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, values)))
    for field, column in _GENRE_FIELDS.items():
        wanted = getattr(sl, field)
        if not wanted:
            continue
        clauses.append(f"{column} = :{field}")
        params[field] = wanted
    if sl.max_actuators:
        clauses.append("actuators <= :max_actuators")
        params["max_actuators"] = sl.max_actuators
    return (" WHERE " + " AND ".join(clauses) if clauses else ""), params


def select_movements(conn: sqlite3.Connection, sl: Slice) -> dict[int, int]:
    """`{movement id -> movement id}` for the slice, ordered by catalogue position.

    The identity mapping keeps the shape the work-set API returned (`{index -> id}`), so
    consumers keep indexing by a stable key; for canonical the movement id IS the index,
    because the catalogue fields that would make a prettier one are not unique across
    variants. Empty is an ERROR, never an empty analysis reported as success.

    A named genre is resolved against the corpus's own vocabulary FIRST, so an unknown
    genre fails naming the vocabulary rather than falling through to the generic empty
    result -- the two have different fixes (spell it right vs the corpus lacks it).
    """
    for field in _GENRE_FIELDS:
        wanted = getattr(sl, field)
        if wanted:
            sl = replace(sl, **{field: _resolve_genre(conn, field, wanted)})
    assert sl.max_actuators >= 0, (
        f"slice {sl.name!r}: max_actuators must be >= 0 (0 = unbounded), got "
        f"{sl.max_actuators}")
    bound = coverage_note(conn, sl)
    if bound:
        logger.warning("%s", bound)
    where, params = _where(sl)
    rows = conn.execute(
        f"SELECT ID FROM vMovement{where} ORDER BY catalog, catalog_number, ordinal, ID",
        params).fetchall()
    assert rows, (
        f"slice {sl.name!r}: no canonical movement matches "
        f"catalog={sl.catalog or '<any>'} numbers={list(sl.numbers) or '<any>'} "
        f"ordinals={list(sl.ordinals) or '<any>'} genre={sl.genre or '<any>'} "
        f"work_genre={sl.work_genre or '<any>'} "
        f"max_actuators={sl.max_actuators or '<any>'}. Every one of those filters is ANDed, "
        f"and vMovement holds only the CANONICAL encoding of each movement, so check "
        f"the catalogue spelling before the filter."
    )
    chosen = [int(r[0]) for r in rows]
    assert sl.limit >= 0, f"slice {sl.name!r}: limit must be >= 0, got {sl.limit}"
    if sl.limit:
        chosen = chosen[:sl.limit]
    return {mid: mid for mid in chosen}
