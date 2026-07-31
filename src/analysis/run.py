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
from dataclasses import asdict

from analysis.io.barring import partition_barrable
from analysis.io.corpus_reader import note_text, open_ro
from analysis.io.reader import load_any
from analysis.features.features import features
from analysis.features.feature_types import Feat
from analysis.form.form_digest import digest
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

# Feat field -> the short key the workflow indexes by f.n (the old DATA_FEATS shape).
_PROJECT = {
    "num": "n", "key": "key", "metre": "metre", "tempo": "tempo",
    "homorhythm": "homo", "fastest_currency": "curr", "running_share": "run",
    "rh_axis_share": "axis", "rh_max_pedal_run": "ped", "lh_step": "lhstep",
    "lh_leap": "lhleap", "imitation_lag": "imit", "rh_onsets": "rho", "lh_onsets": "lho",
}


def _project(feat: Feat) -> dict:
    full = asdict(feat)
    return {short: full[field] for field, short in _PROJECT.items()}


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
    op_dir = os.path.join(out_dir, "opening")
    fm_dir = os.path.join(out_dir, "form")
    os.makedirs(op_dir, exist_ok=True)
    os.makedirs(fm_dir, exist_ok=True)
    feats: list[dict] = []
    openings: dict[str, str] = {}
    forms: dict[str, str] = {}
    for i, pid in sorted(chosen.items()):
        feats.append(_project(features(conn, i, pid, limit=limit, roles=sl.voice_roles)))
        openings[str(i)] = _write(os.path.join(op_dir, f"{i}.note"),
                                  note_text(load_any(conn, pid, limit=limit)))
        forms[str(i)] = _write(os.path.join(fm_dir, f"{i}.txt"), digest(conn, i, pid))
    assert feats, f"slice {sl.name}: no features; refusing to launch a workflow on nothing"
    # src/analysis/run.py -> two hops to the repo root.
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return {"workset": sl.name, "label": sl.name, "repo_root": repo_root,
            "db": os.path.basename(db_path), "nums": sorted(chosen), "feats": feats,
            "opening_notes": openings, "form_digests": forms}
