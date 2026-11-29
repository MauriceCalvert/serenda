"""Mine the BINARY PLAN table -- the key journey inside two repeated halves -- from an expert-annotated corpus.

    python tools/research/mine_binary_plan.py [--db corpus/scarlatti.db] [--out data/mined/scarlatti_binary/binary_plan.yaml]

Reads each movement's repeat map (`tScoreMeasure`) and its experts' chord labels with their LOCAL key
(`tScoreChord`) -- given facts, transcribed (dcml_programme.md S7), so no Tier-2 currency gate applies -- and writes
the table `planner.binary_plan_load` reads: the first-half fraction of every movement with a double bar, and per mode
the medials' counts, how often B reopens in the medial key, and the settle and regain samples
(`analysis.binary_journey`; design `docs/Tier3_Design/scarlatti_genre.md` S2.6, S4 G1).
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import yaml

from analysis.binary_journey import BinaryRow, binary_row, binary_table
from analysis.io.corpus_provenance import stamp_of, to_json

_REPO: Path = Path(__file__).resolve().parents[2]
_HEADER: str = (
    "# The binary plan: the key journey inside two repeated halves, measured from expert local keys.\n"
    "# Written by tools/research/mine_binary_plan.py (scarlatti_genre.md S2.6); never hand-edited. Read by\n"
    "# planner/binary_plan_load. Fractions: first_half of the piece, settle of the first half, regain of the second.\n")


def _rows(conn: sqlite3.Connection) -> list[BinaryRow]:
    """Every movement's measured journey (a movement with no double bar is skipped)."""
    rows: list[BinaryRow] = []
    for (movement,) in conn.execute("select distinct movement from tScoreChord order by movement"):
        part: int = conn.execute("select min(part) from tScoreMeasure where movement = ?", (movement,)).fetchone()[0]
        measures = [(int(mc), int(tick), nxt) for mc, tick, nxt in conn.execute(
            "select mc, at_tick, next from tScoreMeasure where movement = ? and part = ? order by mc",
            (movement, part))]
        chords = [tuple(int(v) for v in r) for r in conn.execute(
            "select at_tick, key_pc, key_minor, root_pc from tScoreChord where movement = ? order by at_tick, seq",
            (movement,))]
        row: BinaryRow | None = binary_row(measures=measures, chords=chords)
        if row is not None:
            rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(_REPO / "corpus" / "scarlatti.db"))
    parser.add_argument("--out", default=str(_REPO / "data" / "mined" / "scarlatti_binary" / "binary_plan.yaml"))
    args = parser.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    table: dict[str, object] = {"corpus_stamp": to_json(stamp_of(conn, args.db)), **binary_table(_rows(conn))}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_HEADER + yaml.safe_dump(table, sort_keys=False, default_flow_style=None, width=118),
                   encoding="utf-8", newline="\n")
    print(f"wrote {out}: {table['population']} movements")


if __name__ == "__main__":
    main()
