"""Driver: prepare the args payload the analysis workflows consume (move C).

Given a slice it (1) computes the feature table, (2) dumps each movement's opening
(.note text, from the DB), whole-piece form digest, Tier-2 report and projected feature
row under `data/mined/<name>/payload/`, and (3) writes `args.json` -- the roster, the
agent-phase sample, and the feature table, and nothing else.

A workflow script has no filesystem access, but its AGENTS do, so the payload is addressed
rather than handed over: each per-movement file is opened by the agent that needs it, and
a workflow is launched with `{repo_root, slice}` alone (#0276). `analysis.workflow_args`
holds that contract -- the layout, the projection, and the loader that proves a folder
still satisfies both. The frozen DATA_CANONICAL/DATA_FEATS snapshots are long gone. Then:

    tools\\analyse.cmd --genre allemande --name allemande    (phase 8 calls prepare)
    Workflow(src/analysis/workflows/opening.js, args={repo_root, slice: "allemande"})
    Workflow(src/analysis/workflows/form.js,    args=<same>)

The slice is named on the command line -- catalogue, numbers, ordinals, genre,
work-genre -- and resolved against the corpus at read time (`analysis.io.selection`).
There is no `--workset`: the stored descriptors pinned raw piece ids, which do not
survive a corpus rebuild.

Imports resolve from the checkout's own editable install (pyproject.toml, A010), which
setup.cmd / wt.cmd create. There is no PYTHONPATH to set and no path bootstrap: one that
named a directory would bind this module to whichever checkout that path happened to be.
"""
from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import asdict

from analysis.io.barring import partition_barrable
from analysis.io.stream_window import partition_splittable
from analysis.io.corpus_reader import note_text, open_ro
from analysis.io.reader import load_any
from analysis.features.features import features
from analysis.features.feature_types import Feat
from analysis.form.form_digest import digest
from analysis.form.tier2_report import report
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)
from analysis.workflow_args import (ADDRESS_KEYS, FORM, OPENING, PROJECT, TIER2,
                                    args_path, load_args, payload_dir, payload_path,
                                    write_feat_rows)
from analysis.workflow_sample import SAMPLE_CAP, spanning_sample


def _project(feat: Feat) -> dict:
    """The workflow's short-key row. The map is the CONTRACT and lives with the loader that
    validates against it (`analysis.workflow_args.PROJECT`), so a field cannot be added to
    one side and go unnoticed on the other."""
    full = asdict(feat)
    return {short: full[field] for field, short in PROJECT.items()}


# The CATALOGUE address of a movement -- the one identity that survives a rebuild (#0226).
# `piece_id` does not, so a payload keyed only on it cannot express a relation BETWEEN
# movements: the agent could not be asked how a WTC prelude prepares its own fugue, which
# for that repertoire is the central question. `(catalog, number, ordinal)` can.
_ADDRESS = ("SELECT catalog, catalog_number, ordinal, movement_title, genre, work_genre "
            "FROM vMovement WHERE ID = :movement")


def _address(conn: sqlite3.Connection, pid: int) -> dict:
    """`{cat, num, ord, title, genre, work_genre}` -- or `{}` on a legacy DB, which has no
    `vMovement` and therefore no catalogue address to give."""
    if not _has_vmovement(conn):
        return {}
    row = conn.execute(_ADDRESS, {"movement": pid}).fetchone()
    assert row is not None, (
        f"movement {pid} has no vMovement row, so the slice that selected it and the "
        f"payload that describes it disagree about which corpus they are reading.")
    address = {"cat": str(row[0] or ""), "num": str(row[1] or ""), "ord": int(row[2] or 0),
               "title": str(row[3] or ""), "genre": str(row[4] or ""),
               "work_genre": str(row[5] or "")}
    assert tuple(address) == ADDRESS_KEYS, (
        f"the catalogue address written here is {tuple(address)} but the workflow "
        f"contract states {ADDRESS_KEYS} -- one side was edited without the other.")
    return address


def _has_vmovement(conn: sqlite3.Connection) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'view' "
                        "AND name = 'vMovement'").fetchone() is not None


def _write(path: str, text: str) -> str:
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return os.path.abspath(path)


def prepare(sl: Slice, db_path: str, folder: str, *, limit: int = 128,
            sample: int | None = None) -> dict:
    """The payload for one slice, over the movements this corpus can actually bar.

    `folder` is the slice's own data home -- `data/mined/<name>` -- and everything lands
    under `<folder>/payload/` through `analysis.workflow_args`. It used to be whatever
    directory the caller chose, and the two callers chose differently: the engine passed
    `<slice>/payload` and `run_cli` passed `<slice>`, so the standalone driver wrote the
    digests one level up from where the engine put them and where the workflow now looks.
    One layout, one module that defines it.

    The barrable partition is applied HERE rather than being expected from a caller
    (#0227). Both callers -- the engine's phase 8 and the standalone `run_cli` -- reach
    this function, and the engine's phase 2 has already dropped the unbarred movements;
    re-applying it is idempotent and costs one query, whereas trusting the caller left
    `run_cli` reading whatever the slice named. The filter belongs where the read is.

    `args.json` is written HERE too, and read straight back through `load_args`. Both
    callers used to serialise the returned dict themselves -- two writers for one artefact
    (L017) -- and neither checked what it had written. The round-trip is the gate that
    makes the workflow's launch-time assumption true rather than hoped for.
    """
    conn = open_ro(db_path)
    chosen = select_movements(conn, sl)
    barrable = set(partition_barrable(conn, tuple(sorted(chosen.values()))).barrable)
    chosen = {index: pid for index, pid in chosen.items() if pid in barrable}
    assert chosen, (
        f"slice {sl.name!r}: every selected movement is unbarred, so there is no "
        f"bar-anchored payload to build. The corpus could not determine their metre and "
        f"declined to invent one -- see analysis.io.barring.")
    # The second partition, and it is applied HERE for the reason the barrable one is: both
    # callers reach this function, and trusting a caller to have filtered leaves `run_cli`
    # reading whatever the slice named. A movement whose opening window holds one stream
    # has no treble/bass pair, so `features` refuses it (#0256) -- meeting that refusal one
    # movement at a time would abort a whole payload on a single organ prelude.
    splittable = set(partition_splittable(
        conn, tuple(sorted(chosen.values())), limit=limit).splittable)
    chosen = {index: pid for index, pid in chosen.items() if pid in splittable}
    assert chosen, (
        f"slice {sl.name!r}: every selected movement exposes ONE stream in its first "
        f"{limit} notes, so no feature row has a treble/bass pair to measure -- see "
        f"analysis.io.stream_window.")
    for kind in (OPENING, FORM, TIER2):
        os.makedirs(payload_dir(folder, kind), exist_ok=True)
    feats: list[dict] = []
    for i, pid in sorted(chosen.items()):
        feats.append(dict(_project(features(conn, i, pid, limit=limit, roles=sl.voice_roles)),
                          **_address(conn, pid)))
        _write(payload_path(folder, OPENING, i), note_text(load_any(conn, pid, limit=limit)))
        _write(payload_path(folder, FORM, i), digest(conn, i, pid))
        _write(payload_path(folder, TIER2, i), report(conn, pid))
    assert feats, f"slice {sl.name}: no features; refusing to launch a workflow on nothing"
    # The per-movement feature row, written beside the movement's other payload files so
    # the PROFILE agent opens its own row instead of the script carrying 92 of them
    # (#0276). The aggregate below is the same objects, for the one phase that wants the
    # whole table.
    write_feat_rows(folder, feats)
    # No `repo_root`, and no `{id -> absolute path}` maps. They were two thirds of this
    # file, they are derivable from the address a workflow is launched with, and the
    # absolute paths pinned a COMMITTED slice folder to one checkout: the preludes' were
    # rooted in `serenda-wt\preludes`, a worktree, which is by construction temporary.
    # The movements the AGENT phase reads, chosen to span the texture space (#0277). The
    # payload still describes every movement -- the roster, the digests and the feature rows
    # are all written for the whole slice -- so raising the cap and re-launching costs a
    # workflow run and not a re-mine, and a lens phase can still cite a movement the sample
    # does not profile.
    cap = SAMPLE_CAP if sample is None else sample
    payload = {"workset": sl.name, "label": sl.name, "db": os.path.basename(db_path),
               "nums": sorted(chosen), "sample": spanning_sample(feats, cap),
               "feats": feats}
    _write(args_path(folder), json.dumps(payload, indent=2))
    load_args(folder)
    return payload
