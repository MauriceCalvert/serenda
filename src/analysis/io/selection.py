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

from analysis.io.selection_genre import (GENRE_FIELDS, coverage_note, genre_coverage,
                                         genre_vocabulary, has_column, resolve_genre)
from analysis.io.selection_source import solo_string_clause

logger = logging.getLogger("analysis.selection")

# Re-exported so `selection` stays the one import site for slice selection (A007): the
# genre vocabulary moved to `selection_genre` for M008, not out of the public surface.
__all__ = ["DEFAULT_DB", "GENRE_FIELDS", "Slice", "add_slice_args", "coverage_note",
           "default_corpus", "genre_coverage", "genre_vocabulary", "has_column",
           "resolve_genre", "select_movements", "slice_from_ns"]

# The corpus every analysis tool reads when nothing names another. bach.db is retired
# read-only and its ids are dead (S12); canonical.db is the live Bach corpus.
DEFAULT_DB = "canonical.db"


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
    admit_solo_string: bool = False      # see `selection_source` (operator, #0523)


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

    `--admit-solo-string` is the same argument at the other end of the corpus, and it is
    an OPT-IN because forgetting it must be safe: unset, an unaccompanied violin or cello
    stays out of a keyboard population (`selection_source`, operator ruling 2026-09-21).
    A census that reads pitches rather than a treble/bass pair sets it and says so in its
    own provenance, which is the whole point of its being a descriptor field.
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
    ap.add_argument("--admit-solo-string", action="store_true",
                    help="admit unaccompanied violin/cello sources (default: refused)")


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
                 max_actuators=int(ns.max_actuators),
                 admit_solo_string=bool(ns.admit_solo_string))


def _where(sl: Slice, *, source: tuple[str, dict[str, object]]) -> tuple[str, dict[str, object]]:
    """The slice's WHERE, seeded with the SOURCE clause `select_movements` resolved."""
    clauses: list[str] = [clause for clause in (source[0],) if clause]
    params: dict[str, object] = dict(source[1])
    if sl.catalog:
        clauses.append("catalog = :catalog")
        params["catalog"] = sl.catalog
    for field, values in (("catalog_number", sl.numbers), ("ordinal", sl.ordinals)):
        if not values:
            continue
        keys = [f"{field}_{i}" for i, _ in enumerate(values)]
        clauses.append(f"{field} IN ({', '.join(':' + k for k in keys)})")
        params.update(dict(zip(keys, values)))
    for field, column in GENRE_FIELDS.items():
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

    Solo-string sources are refused unless the slice ADMITS them (`selection_source`,
    operator ruling 2026-09-21 / #0523). It is a default rather than a flag on purpose: a
    flag is a thing to forget, and forgetting it puts six unaccompanied cello preludes
    back inside a keyboard prelude population without anybody deciding to.
    """
    for field in GENRE_FIELDS:
        wanted = getattr(sl, field)
        if wanted:
            sl = replace(sl, **{field: resolve_genre(conn, field, wanted)})
    assert sl.max_actuators >= 0, (
        f"slice {sl.name!r}: max_actuators must be >= 0 (0 = unbounded), got "
        f"{sl.max_actuators}")
    bound = coverage_note(conn, sl)
    if bound:
        logger.warning("%s", bound)
    source = ("", {}) if sl.admit_solo_string else solo_string_clause(conn, slice_name=sl.name)
    where, params = _where(sl, source=source)
    rows = conn.execute(
        f"SELECT ID FROM vMovement{where} ORDER BY catalog, catalog_number, ordinal, ID",
        params).fetchall()
    assert rows, (
        f"slice {sl.name!r}: no canonical movement matches "
        f"catalog={sl.catalog or '<any>'} numbers={list(sl.numbers) or '<any>'} "
        f"ordinals={list(sl.ordinals) or '<any>'} genre={sl.genre or '<any>'} "
        f"work_genre={sl.work_genre or '<any>'} "
        f"max_actuators={sl.max_actuators or '<any>'} "
        f"admit_solo_string={sl.admit_solo_string}. Every one of those filters is ANDed, "
        f"and vMovement holds only the CANONICAL encoding of each movement, so check "
        f"the catalogue spelling before the filter."
    )
    chosen = [int(r[0]) for r in rows]
    assert sl.limit >= 0, f"slice {sl.name!r}: limit must be >= 0, got {sl.limit}"
    if sl.limit:
        chosen = chosen[:sl.limit]
    return {mid: mid for mid in chosen}
