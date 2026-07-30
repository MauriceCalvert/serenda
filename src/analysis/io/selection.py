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
"""
from __future__ import annotations

import argparse
import os
import sqlite3
from dataclasses import dataclass

# The corpus every analysis tool reads when nothing names another. bach.db is retired
# read-only and its ids are dead (S12); canonical.db is the live Bach corpus.
DEFAULT_DB = "canonical.db"


@dataclass(frozen=True)
class Slice:
    """A named set of canonical movements. `catalog` empty = every catalogue;
    `numbers` empty = every number in it. Ordinals select movements within a work
    (1 = first movement); empty = all of them."""
    name: str
    catalog: str = ""
    numbers: tuple[int, ...] = ()
    ordinals: tuple[int, ...] = ()
    limit: int = 0                       # 0 = unlimited; a smoke-run cap, not a filter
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
    and a slice is named on the command line until curated ones are redone."""
    ap.add_argument("--catalog", default="", help="catalogue, e.g. BWV; default all")
    ap.add_argument("--numbers", default="", help="catalogue numbers, comma-separated")
    ap.add_argument("--ordinals", default="", help="movement ordinals, comma-separated")
    ap.add_argument("--limit-movements", type=int, default=0,
                    help="cap the slice after ordering (a smoke run); 0 = no cap")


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
                 limit=int(ns.limit_movements))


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
    return (" WHERE " + " AND ".join(clauses) if clauses else ""), params


def select_movements(conn: sqlite3.Connection, sl: Slice) -> dict[int, int]:
    """`{movement id -> movement id}` for the slice, ordered by catalogue position.

    The identity mapping keeps the shape the work-set API returned (`{index -> id}`), so
    consumers keep indexing by a stable key; for canonical the movement id IS the index,
    because the catalogue fields that would make a prettier one are not unique across
    variants. Empty is an ERROR, never an empty analysis reported as success.
    """
    where, params = _where(sl)
    rows = conn.execute(
        f"SELECT ID FROM vMovement{where} ORDER BY catalog, catalog_number, ordinal, ID",
        params).fetchall()
    assert rows, (
        f"slice {sl.name!r}: no canonical movement matches "
        f"catalog={sl.catalog or '<any>'} numbers={list(sl.numbers) or '<any>'} "
        f"ordinals={list(sl.ordinals) or '<any>'}. vMovement holds only the CANONICAL "
        f"encoding of each movement, so check the catalogue spelling before the filter."
    )
    chosen = [int(r[0]) for r in rows]
    assert sl.limit >= 0, f"slice {sl.name!r}: limit must be >= 0, got {sl.limit}"
    if sl.limit:
        chosen = chosen[:sl.limit]
    return {mid: mid for mid in chosen}
