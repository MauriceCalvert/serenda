"""Mine the PHRASE PLAN table -- where a binary movement closes inside each half -- from an expert-annotated corpus.

    python tools/mine_binary_phrases.py [--db corpus/scarlatti.db] [--out data/mined/scarlatti_binary/binary_phrases.yaml]

Reads each movement's repeat map (`tScoreMeasure`) and its experts' cadence marks (`tScoreMark`) -- given facts,
transcribed (dcml_programme.md S7) -- through `analysis.phrase_cadences`, and writes the table `planner.binary_phrases_load`
reads: the sample of bars between successive cadences, and per third of the half the interior closes' counts by type
(HC / PAC / IAC / DC; design `docs/Tier3_Design/scarlatti_phrase_design.md` S2.1, P1).
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.phrase_cadences import halves_of, phrase_table

_REPO: Path = Path(__file__).resolve().parent.parent
_HEADER: str = (
    "# The phrase plan: where a binary movement closes inside each half, measured from expert cadence marks.\n"
    "# Written by tools/mine_binary_phrases.py (scarlatti_phrase_design.md S2.1, P1); never hand-edited. Read by\n"
    "# planner/binary_phrases_load. gaps: bars between successive cadences (the half's start the first boundary);\n"
    "# interior: per third of the half, the interior closes by type (the evaded close, 3%, has no gesture).\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(_REPO / "corpus" / "scarlatti.db"))
    parser.add_argument("--out", default=str(_REPO / "data" / "mined" / "scarlatti_binary" / "binary_phrases.yaml"))
    args = parser.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    halves = [h for (m,) in conn.execute("select ID from tMovement order by ID").fetchall()
              for h in halves_of(conn=conn, movement=m)]
    table: dict[str, object] = {"corpus_stamp": to_json(stamp_of(conn, args.db)), **phrase_table(halves)}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_HEADER + yaml.safe_dump(table, sort_keys=False, default_flow_style=None, width=118),
                   encoding="utf-8", newline="\n")
    print(f"wrote {out}: {table['population']} halves")


if __name__ == "__main__":
    main()
