"""A cello movement's played source: re-split from its whole-suite file by the #0461 machinery.

Part of `tools/corpus/solo_strings_commit.py`. The six cello suites reach the corpus as whole-suite
files (`bwv1007.mid` .. `bwv1012.mid`, ppq 384) cut into movements by `cello_suite_split.yaml` --
five playback errors removed (#0461), eleven off-grid section entries moved onto the bar grid and two
metre toggles dropped (#0474). The split is run here, in memory, with the split CLI's own provenance
text, so a movement the table does not touch re-splits byte-identical to the corpus's split file
(33 of 42) and the nine #0474 movements come out of the corrected table (violin_prelude.md S5; the
1007/2 B1 seam removed 2026-09-23). The whole-suite file must still have the sha the table names.
"""
from __future__ import annotations

import hashlib
import io
import os
from functools import lru_cache

import mido

from corpus.tools.suite_split import split_movement
from corpus.tools.suite_split_table import SplitSuite, load_split_table
from split_suite_sources_cli import provenance


@lru_cache(maxsize=None)
def _suites(table: str) -> tuple[SplitSuite, ...]:
    return load_split_table(table)


@lru_cache(maxsize=None)
def _suite_bytes(path: str) -> bytes:
    assert os.path.isfile(path), f"whole-suite source {path} not found: pass --cello-suites"
    with open(path, "rb") as handle:
        return handle.read()


def resplit(*, suites_dir: str, table: str, source: dict, ordinal: int) -> tuple[bytes, dict]:
    """(the movement's split-file bytes, where they came from) for the suite the row names."""
    suite = next((s for s in _suites(table) if s.source == source["suite"]), None)
    assert suite is not None, f"{source['suite']} is not a suite of {table}"
    data = _suite_bytes(os.path.join(suites_dir, suite.source))
    sha = hashlib.sha256(data).hexdigest()
    assert sha == source["sha256"], f"{suite.source} is sha {sha}, the commit table says {source['sha256']}"
    movement = next(m for m in suite.movements if m.ordinal == ordinal)
    split = split_movement(mido.MidiFile(file=io.BytesIO(data)), movement, provenance(suite, movement))
    buffer = io.BytesIO()
    split.save(file=buffer)
    out = buffer.getvalue()
    return out, {"whole_suite": os.path.join(suites_dir, suite.source), "whole_suite_sha256": sha,
                 "split_sha256": hashlib.sha256(out).hexdigest(), "split_segments": [list(s) for s in movement.segments],
                 "split_seams": [list(s) for s in movement.seams], "split_dropped_metres": list(movement.dropped_metres),
                 "split_repair": movement.repair, "split_pickup_ticks": movement.pickup}
