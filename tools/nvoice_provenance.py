"""Where a staged run goes, and the stamp that says which corpus it read.

A topic is a NAME: separators and dot names are refused explicitly, because `os.sep` alone is the
backslash on Windows and a forward-slashed `../` would escape the folder (CLAUDE.md).

Populations are stamped as catalogue triples AND as the ids they resolved to, so a later reader can
see both what was asked for and what it reached. An input artefact's own stamp, as its production loader
returns it, is recorded in the same shape (`corpus_record`), so a run can compare the corpus its input was
mined on with the one it reads.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Mapping, Sequence

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.paths import mined_dir
from axis_draw.axis_artefact import CorpusStampFields
from nvoice_movement_key import MovementKey, resolve
from nvoice_settings import CAVEAT_0471, NVOICE_SLICE, PROVENANCE_FILE


_PATH_SEPARATORS = ("/", "\\")

_NOT_NAMES = (".", "..")

def staged_dir(topic: str) -> Path:
    """`data/mined/nvoice/<topic>/`. A topic is a NAME: separators and dot names are refused explicitly."""
    assert isinstance(topic, str) and topic, "staged_dir: a topic needs a name"
    assert not any(sep in topic for sep in _PATH_SEPARATORS), f"staged_dir: {topic!r} is a path, not a name"
    assert topic not in _NOT_NAMES, f"staged_dir: {topic!r} names data/mined/nvoice or its parent, not a topic"
    return Path(mined_dir(NVOICE_SLICE)) / topic


def corpus_record(stamp: CorpusStampFields) -> dict[str, object]:
    """A LOADED artefact's corpus stamp (production's `CorpusStampFields`, which a mined-YAML loader returns) in
    `to_json`'s record shape, so it compares equal to the live stamp a run writes and is staged beside it."""
    return {"schema": stamp.schema, "db_label": stamp.db_label, "derivations": list(stamp.derivations)}


def write_provenance(out_dir: Path, *, conn: sqlite3.Connection, db_path: str, tool: str,
                     populations: Mapping[str, Sequence[MovementKey]],
                     extra: Mapping[str, object] | None = None) -> Path:
    """`<out_dir>/provenance.json`: the corpus stamp, the populations as triples, and their live ids."""
    assert tool and populations, "write_provenance: name the tool and at least one population"
    keys = sorted({k for members in populations.values() for k in members})
    ids = resolve(conn, keys)
    record: dict[str, object] = {
        "tool": tool, "corpus": to_json(stamp_of(conn, db_path)), "movements": sorted(ids.values()),
        "populations": {name: [k.as_triple() for k in members] for name, members in populations.items()},
        "caveats": [CAVEAT_0471]}
    clash = sorted(set(record) & set(extra or {}))
    assert not clash, f"write_provenance: extra keys {clash} would overwrite the provenance record"
    record.update(extra or {})
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / PROVENANCE_FILE
    path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return path
