"""Driver: prepare the args payload the analysis workflows consume (move C).

Given a work-set it (1) computes the feature table, (2) dumps each piece's opening
(.note text, from the DB) and whole-piece form digest under analysis/runs/<workset>/,
and (3) writes args.json bundling the projected feats + digest paths. A workflow
script has no filesystem access, so everything it needs arrives through this payload;
the frozen DATA_CANONICAL/DATA_FEATS snapshots are gone (regenerated each run). Then:

    PYTHONPATH=src python -m analysis.run --workset telemann_fantaisie
    Workflow(analysis/workflows/opening.js, args=<runs/telemann_fantaisie/args.json>)
    Workflow(analysis/workflows/form.js,    args=<same>)

`src` must be on the path: since the import-root collapse the harness lives under
src/ and only pytest.ini's `pythonpath` puts it there, so a bare `python -m` fails.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict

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
    conn = open_ro(db_path)
    chosen = select_movements(conn, sl)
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


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare workflow args for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the run dir and payload")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", default=None, help="run dir (default analysis/runs/<name>)")
    ap.add_argument("--limit", type=int, default=128, help="opening window in notes")
    add_slice_args(ap)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = args.out or os.path.join(here, "runs", args.name)
    os.makedirs(out_dir, exist_ok=True)
    payload = prepare(slice_from_ns(args, name=args.name),
                      os.path.join(args.corpus, args.db), out_dir, limit=args.limit)
    args_path = _write(os.path.join(out_dir, "args.json"),
                       json.dumps(payload, indent=2))
    print(f"prepared {len(payload['feats'])} pieces -> {args_path}", file=sys.stdout)


if __name__ == "__main__":
    main()
