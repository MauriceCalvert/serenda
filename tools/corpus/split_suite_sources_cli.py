"""Split whole-suite MIDI sources into one corpus source per movement (#0461).

    .venv\\Scripts\\python.exe tools\\corpus\\split_suite_sources_cli.py
        --sources E:\\Music\\midi\\Bach --out <existing directory>
        [--table src/corpus/tools/cello_suite_split.yaml]

Each suite in the table is read from --sources and its movements are written to --out, which
must already exist and hold none of the names about to be written: this tool never overwrites.
Every file carries its own provenance as a text event at tick 0 (source, source ticks, upbeat,
repair). Placing the files in the source folder, and taking the whole-suite files out of it,
edits the operator's folder and is done by hand, never by this tool.
"""
from __future__ import annotations

import argparse
import logging
import os

import mido

from corpus.tools.suite_split import split_movement
from corpus.tools.suite_split_table import (SplitMovement, SplitSuite, load_split_table,
                                            output_name)

logger = logging.getLogger("split_suite_sources")

_HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = os.path.normpath(os.path.join(_HERE, "..", "..", "src", "corpus", "tools",
                                       "cello_suite_split.yaml"))


def provenance(suite: SplitSuite, movement: SplitMovement) -> str:
    ranges = ", ".join(f"{lo}-{hi}" for lo, hi in movement.segments)
    parts = [f"Repair: {movement.repair}" if movement.repair else "No repair."]
    if movement.seams:
        moved = ", ".join(f"{tick}{shift:+d}" for tick, shift in movement.seams)
        parts.append(f"Section entries moved onto the bar grid (source tick, ticks): {moved} (#0474).")
    if movement.dropped_metres:
        dropped = ", ".join(str(tick) for tick in movement.dropped_metres)
        parts.append(f"Time signatures dropped at source ticks {dropped} (#0474).")
    return (f"Movement {movement.ordinal} ({movement.title}) of BWV {suite.bwv}, split from "
            f"{suite.source} source ticks {ranges} by tools/corpus/split_suite_sources_cli.py "
            f"(#0461). Upbeat {movement.pickup} ticks. " + " ".join(parts))


def split_all(*, table: str, sources: str, out: str) -> list[str]:
    assert os.path.isdir(sources), f"source directory not found: {sources!r}"
    assert os.path.isdir(out), f"output directory not found: {out!r} -- create it first"
    written = []
    for suite in load_split_table(table):
        path = os.path.join(sources, suite.source)
        assert os.path.isfile(path), f"{path} not found: the table names a source the folder lacks"
        source = mido.MidiFile(path)
        for movement in suite.movements:
            target = os.path.join(out, output_name(suite, movement))
            assert not os.path.exists(target), f"{target} exists; this tool never overwrites"
            split_movement(source, movement, provenance(suite, movement)).save(target)
            written.append(target)
    return written


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Split whole-suite MIDI sources per movement.")
    parser.add_argument("--sources", required=True, help="directory holding the suite sources")
    parser.add_argument("--out", required=True, help="existing directory to write movements to")
    parser.add_argument("--table", default=_TABLE, help="the split table (YAML)")
    args = parser.parse_args()
    for name in split_all(table=args.table, sources=args.sources, out=args.out):
        logger.info("wrote %s", name)
