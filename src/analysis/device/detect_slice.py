"""DETECT one movement, or a whole slice: DB -> decorate -> DETECT -> the discovery schema.

The deterministic replacement for the model-discovery Workflow, and the reason the device leg can
sit inside a `.cmd` at all: `docs/detect_pass.md` documents this pass as producing byte-compatible
labels with no model step.

THE LIBRARY HALF, split back out of `tools/analysis/analyse.py`. The packaging refactor moved that
whole module -- callables included -- into `tools/`, which leaves a library function stranded in a
script: A010's own remedy is the opposite ("never move a library file: keep the callable in `src/`
and put the argv parsing in a `tools/` script that imports it"), and nothing outside `tools/` could
call DETECT until this split existed. The argv parsing stays there and imports these two.
"""
from __future__ import annotations

import sqlite3

from analysis.device.detect import detect_piece
from analysis.device.decorated_read import parse
from analysis.device.device_probe import decorate, piece_key
from analysis.io.corpus_reader import open_ro
from analysis.io.selection import Slice, select_movements


def analyse_piece(conn: sqlite3.Connection, pid: int) -> dict:
    """One movement id -> its DETECTed discovery-schema dict (decorate is deterministic).

    The home key comes from `piece_key`, i.e. from the CORPUS where the corpus states one:
    every label below is spelled against that tonic, so it is the one input here that moves
    all of them at once (#0232)."""
    tonic, mode = piece_key(conn, pid)
    return detect_piece(parse(decorate(conn, pid, tonic, mode)))


def run(sl: Slice, db_path: str) -> list[dict]:
    """DETECT every movement of a slice -> the discovery-schema list (a model drop-in)."""
    conn = open_ro(db_path)
    ids = sorted(select_movements(conn, sl).values())
    return [analyse_piece(conn, pid) for pid in ids]
