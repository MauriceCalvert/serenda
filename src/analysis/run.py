"""Driver: prepare the args payload the analysis workflows consume (move C).

Given a slice it (1) computes the feature table, (2) dumps each piece's opening
(.note text, from the DB) and whole-piece form digest under analysis/runs/<name>/,
and (3) writes args.json bundling the projected feats + digest paths. A workflow
script has no filesystem access, so everything it needs arrives through this payload;
the frozen DATA_CANONICAL/DATA_FEATS snapshots are gone (regenerated each run). Then:

    tools\\analyse.cmd --genre allemande --name allemande    (phase 8 calls prepare)
    Workflow(src/analysis/workflows/opening.js, args=<runs/allemande/args.json>)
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

# Feat field -> the short key the workflow indexes by f.n (the old DATA_FEATS shape).
#
# `mode` and `key_auth` joined it at #0255. The anchor in `form.js`/`opening.js` has always
# tested `f.key_auth` and this projection has never carried it, so the anchor returned ''
# for every movement ever prepared -- a socket built in July 2026 and fed exactly once, by
# a hand-enriched args.json. `key` alone is not enough for it: the agent is asked to
# produce a home key AND a mode, and an anchor stating the tonic while the mode is left to
# judgement is where #0232 measured the disagreements (17 of 77, "almost all of them the
# MODE").
_PROJECT = {
    # `tempo` is NOT projected. The canonical corpus drops tempo entire (E13), so
    # `Feat.tempo` is 0 for every movement it can read -- and 0 is not "no tempo", it is a
    # number an agent would compare against. The PICK phase still asks for one and now says
    # plainly that it is an authoring proposal rather than a reading.
    "num": "n", "key": "key", "mode": "mode", "key_auth": "key_auth", "metre": "metre",
    "homorhythm": "homo", "fastest_currency": "curr", "running_share": "run",
    "treble_axis_share": "axis", "treble_max_pedal_run": "ped",
    "bass_step": "bassstep", "bass_leap": "bassleap", "imitation_lag": "imit",
    "treble_onsets": "treb", "bass_onsets": "bass",
    # The onsets in NEITHER named stream (#0256). `args.json` used to carry the two counts
    # without `total_notes`, so the shortfall was not computable from the payload the
    # model-interpretation leg actually reads: a reader saw 68:39 with no way to learn that
    # 21 further notes existed in the window (D003).
    "unnamed_onsets": "unnamed",
}


def _project(feat: Feat) -> dict:
    full = asdict(feat)
    return {short: full[field] for field, short in _PROJECT.items()}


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
    return {"cat": str(row[0] or ""), "num": str(row[1] or ""), "ord": int(row[2] or 0),
            "title": str(row[3] or ""), "genre": str(row[4] or ""),
            "work_genre": str(row[5] or "")}


def _has_vmovement(conn: sqlite3.Connection) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'view' "
                        "AND name = 'vMovement'").fetchone() is not None


def _write(path: str, text: str) -> str:
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return os.path.abspath(path)


def prepare(sl: Slice, db_path: str, out_dir: str, *, limit: int = 128) -> dict:
    """The payload for one slice, over the movements this corpus can actually bar.

    The barrable partition is applied HERE rather than being expected from a caller
    (#0227). Both callers -- the engine's phase 8 and the standalone `run_cli` -- reach
    this function, and the engine's phase 2 has already dropped the unbarred movements;
    re-applying it is idempotent and costs one query, whereas trusting the caller left
    `run_cli` reading whatever the slice named. The filter belongs where the read is.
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
    op_dir = os.path.join(out_dir, "opening")
    fm_dir = os.path.join(out_dir, "form")
    t2_dir = os.path.join(out_dir, "tier2")
    for directory in (op_dir, fm_dir, t2_dir):
        os.makedirs(directory, exist_ok=True)
    feats: list[dict] = []
    openings: dict[str, str] = {}
    forms: dict[str, str] = {}
    tier2: dict[str, str] = {}
    for i, pid in sorted(chosen.items()):
        feats.append(dict(_project(features(conn, i, pid, limit=limit, roles=sl.voice_roles)),
                          **_address(conn, pid)))
        openings[str(i)] = _write(os.path.join(op_dir, f"{i}.note"),
                                  note_text(load_any(conn, pid, limit=limit)))
        forms[str(i)] = _write(os.path.join(fm_dir, f"{i}.txt"), digest(conn, i, pid))
        tier2[str(i)] = _write(os.path.join(t2_dir, f"{i}.txt"), report(conn, pid))
    assert feats, f"slice {sl.name}: no features; refusing to launch a workflow on nothing"
    # src/analysis/run.py -> two hops to the repo root.
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return {"workset": sl.name, "label": sl.name, "repo_root": repo_root,
            "db": os.path.basename(db_path), "nums": sorted(chosen), "feats": feats,
            "opening_notes": openings, "form_digests": forms, "tier2_reports": tier2}
