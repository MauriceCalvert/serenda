"""A STAGED SLICE as a population: `data/mined/<slice>/provenance.json` -> movement ids.

The one reader of a staged slice's movement list, extracted when a second mine needed the
same population as the first (`tools/research/mine_chord_quality.py`, `tools/research/mine_seventh_realisation.py`
-- S18 and finding #0291 measure the same 96 preludes, and two answers about one table must
not come from two spellings of "which movements").

The stamp check is the whole reason this is not three lines of json. Movement ids are
assigned by the corpus build (S13), so a slice staged against an earlier generation
addresses DIFFERENT music through the same ids -- present, not absent, so membership cannot
catch it. Identity can, and it is checked before a single id is used.

It lives beside `selection.py` rather than in it because it answers a different question
-- and because that module was over the M008 cap until the #0523 work split its genre and
source halves into `selection_genre` and `selection_source`: `selection`
resolves a slice from the CATALOGUE against the corpus in front of it, while this reads back
the population a mining run actually staged. Both are addressed by name; only one is a
record of something that already happened.
"""
from __future__ import annotations

import json
import os
import sqlite3

from analysis.io.corpus_provenance import from_json, stamp_of
from analysis.io.paths import mined_dir

_PROVENANCE = "provenance.json"
_WORK_QUERY = "SELECT ID, catalog, catalog_number FROM vMovement WHERE ID IN ({places})"


def provenance_path(*, slice_name: str) -> str:
    """`data/mined/<slice>/provenance.json`, absolute -- the slice's own record of its run."""
    return os.path.join(mined_dir(slice_name), _PROVENANCE)


def slice_movements(*, conn: sqlite3.Connection, db: str,
                    slice_name: str) -> dict[int, str]:
    """`{movement id -> "BWV 846"}` for a staged slice, its corpus stamp checked first."""
    path = provenance_path(slice_name=slice_name)
    assert os.path.isfile(path), (
        f"slice {slice_name!r} has no {path}; a slice is addressed through its staged "
        f"directory, and one that was never mined cannot be a population")
    with open(path, encoding="utf-8") as handle:
        raw = json.load(handle)
    staged = from_json(raw.get("corpus"), source=path)
    live = stamp_of(conn, db)
    assert staged == live, (
        f"{path} was staged against a DIFFERENT corpus generation than {db}:\n"
        f"  slice: {staged.derivations}\n  db:    {live.derivations}\n"
        f"These ids may therefore address different music. Re-mine the slice; artefacts "
        f"are regenerated, never repointed.\n"
        f"What MOVES an id is a ROSTER change: the 2026-09-17 cello split shifted every id "
        f"above ~375 by +37 (#0523). A SAME-ROSTER rebuild does not -- 598 of 598 staged "
        f"ids re-selected to the same id across the 2026-09-21 rebuild. This gate cannot "
        f"tell the two apart from a stamp, so it refuses both: check which happened before "
        f"concluding the slice's numbers are wrong.")
    ids = raw.get("movements")
    assert isinstance(ids, list) and ids, (
        f"{path}: `movements` must be a non-empty list, got {type(ids).__name__}")
    query = _WORK_QUERY.format(places=",".join("?" * len(ids)))
    works = {int(mid): f"{catalog} {number}"
             for mid, catalog, number in conn.execute(query, ids)}
    assert len(works) == len(ids), (
        f"{path}: {len(ids) - len(works)} of {len(ids)} movement ids are absent from "
        f"{db} despite a matching corpus stamp -- the slice or the DB is corrupt")
    return works


def works_to_movements(works: dict[int, str]) -> dict[str, int]:
    """Invert `slice_movements`: `{"BWV 846" -> movement id}`.

    A measurement keyed by catalogue number needs the key to name ONE movement, and a
    multi-movement work would key twice through the same string -- silently, keeping
    whichever came last. The four slices this campaign measures are single-movement works,
    so the collision is refused by name rather than guarded against by ordinal."""
    out: dict[str, int] = {}
    for movement, work in sorted(works.items()):
        assert work not in out, (
            f"work {work!r} contributes more than one movement to this slice "
            f"(ids {out[work]} and {movement}); a measurement keyed by catalogue number "
            f"needs one movement per key -- slice by ordinal, or key by movement id")
        out[work] = movement
    return out


def work_sort_key(work: str) -> tuple[str, int, str]:
    """Catalogue order for a `"BWV 846"` key: by catalogue, then NUMERICALLY.

    Sorted as text, `BWV 1007` falls between `BWV 100` and `BWV 101`, which puts a cello
    suite in the middle of the organ works in every artefact this campaign writes."""
    catalog, _, number = work.partition(" ")
    digits: str = "".join(ch for ch in number if ch.isdigit())
    return (catalog, int(digits) if digits else 0, number)
