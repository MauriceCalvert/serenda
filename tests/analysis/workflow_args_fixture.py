"""A complete, valid slice folder -- the fixture every workflow-contract test breaks.

Shared because three test modules need the same folder and a copy in each is how two of
them would drift from `analysis.workflow_args` without failing (L017). Same role as
`analysis_slice_fixture.py` and `provenance_fixture.py` beside it.

Hermetic: no corpus DB, so these run in a worktree, which is where the work is done.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from analysis.workflow_args import (ADDRESS_KEYS, KINDS, PAYLOAD, PROJECT, args_path,
                                    payload_path, write_feat_rows)

# Three movements is enough for every shape the loader checks: a roster with an interior
# element to drop, an ordering to break, and a file to delete.
NUMS = [7, 42, 913]


def row(num: int) -> dict:
    """A feature row carrying exactly the contract's fields and nothing else."""
    made = {short: 0 for short in PROJECT.values()}
    made.update({key: "" for key in ADDRESS_KEYS})
    made["n"] = num
    made["ord"] = 1
    made["key"], made["mode"], made["key_auth"] = "C", "major", "catalogue"
    made["imit"] = None                      # `null` in 62 of the preludes' 92 rows
    made["curr"] = "16th"                    # a STRING that is sometimes "0.0417"
    made["work_genre"] = ""                  # empty in 5 of 92 -- and legal
    return made


def slice_folder(folder: Path, *, nums: list[int] | None = None) -> Path:
    """The valid folder. Every reject fixture is this, then broken one way."""
    listed = NUMS if nums is None else nums
    feats = [row(n) for n in listed]
    for kind in KINDS:
        os.makedirs(os.path.join(str(folder), PAYLOAD, kind), exist_ok=True)
    for num in listed:
        for kind in KINDS:
            Path(payload_path(str(folder), kind, num)).write_text("x", encoding="utf-8")
    write_feat_rows(str(folder), feats)
    payload = {"workset": folder.name, "label": folder.name, "db": "canonical.db",
               "nums": listed, "sample": listed, "feats": feats}
    Path(args_path(str(folder))).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return folder


def rewrite(folder: Path, mutate) -> None:
    """Break the folder's `args.json` in one named way."""
    payload = json.loads(Path(args_path(str(folder))).read_text(encoding="utf-8"))
    mutate(payload)
    Path(args_path(str(folder))).write_text(json.dumps(payload), encoding="utf-8")
