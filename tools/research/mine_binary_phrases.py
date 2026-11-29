"""Mine the PHRASE PLAN table -- where a binary movement closes inside each half -- from an expert-annotated corpus.

    python tools/research/mine_binary_phrases.py [--db corpus/scarlatti.db] [--out data/mined/scarlatti_binary/binary_phrases.yaml]

Reads each movement's repeat map (`tScoreMeasure`) and its experts' cadence marks (`tScoreMark`) -- given facts,
transcribed (dcml_programme.md S7) -- through `analysis.phrase_cadences`, and writes the table `planner.binary_phrases_load`
reads: the sample of bars between successive cadences, per third of the half the interior closes' counts by type
(HC / PAC / IAC / DC), and the phrases' MATERIAL -- new or returning -- by third of the piece, with the rhyme (design `docs/Tier3_Design/scarlatti_phrase_design.md` S2.1, P1).
"""
from __future__ import annotations

import argparse
import sqlite3
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.phrase_cadences import halves_of, phrase_table
from analysis.phrase_heads import HEAD_NOTES, head_table
from analysis.phrase_returns import material_table
from analysis.phrase_texture import texture_table
from planner.binary_phrases_load import RANGE_BANDS, range_band
from scarlatti_phrase_heads import _heads as head_rows
from scarlatti_phrase_returns import _one as phrase_rows
from scarlatti_chord_context import _one as context_rows
from scarlatti_line_leaps import leap_counts
from scarlatti_line_shape import _one as line_rows
from scarlatti_phrase_texture import _one as texture_rows

_REPO: Path = Path(__file__).resolve().parents[2]
_HEADER: str = (
    "# The phrase plan: where a binary movement closes inside each half, measured from expert cadence marks.\n"
    "# Written by tools/research/mine_binary_phrases.py (scarlatti_phrase_design.md S2.1, P1); never hand-edited. Read by\n"
    "# planner/binary_phrases_load. gaps: bars between successive cadences (the half's start the first boundary);\n"
    "# interior: per third of the half, the interior closes by type (the evaded close, 3%, has no gesture).\n"
    "# material: per third of the piece, the expert phrases new / returning the previous / an earlier phrase\n"
    "# (analysis.phrase_returns at 0.4); rhyme: of the second half's last-third phrases, those returning a phrase of\n"
    "# the first half's last third. texture: per hand, over the NEW phrases, how many chord, where the first chord\n"
    "# falls, and the persistence sample (the share of bars from it to the phrase's end that chord; P3).\n"
    "# contour: the expert phrases' peak positions and their ranges (semitones) by length; leaps: the upper line's\n"
    "# chord tones reached by a leap after a leap and after a step (P4). heads: the NEW phrases with a 4-note head,\n"
    "# those opening on an earlier phrase's head exactly, and of those the piece's first phrase's (H1).\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(_REPO / "corpus" / "scarlatti.db"))
    parser.add_argument("--out", default=str(_REPO / "data" / "mined" / "scarlatti_binary" / "binary_phrases.yaml"))
    parser.add_argument("--workers", type=int, default=16)
    args = parser.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    halves = [h for (m,) in conn.execute("select ID from tMovement order by ID").fetchall()
              for h in halves_of(conn=conn, movement=m)]
    movements = [int(m) for (m,) in conn.execute("select ID from tMovement order by ID").fetchall()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = [r for rs in pool.map(phrase_rows, [(args.db, m, False) for m in movements]) for r in rs]
        hands = list(pool.map(texture_rows, [(args.db, m) for m in movements]))
        shapes = [p for r in pool.map(line_rows, [(args.db, m, 0) for m in movements]) for p in r["phrases"]]
        catalog = dict(conn.execute("select m.ID, w.catalog_number from tMovement m join tFile f on f.ID = m.file "
                                    "join tWork w on w.ID = f.work").fetchall())
        leaps = leap_counts(list(pool.map(context_rows, [(args.db, m, int(catalog[m])) for m in movements])))
        heads = head_table([(r["kinds"], r["heads"][HEAD_NOTES])
                            for r in pool.map(head_rows, [(args.db, m) for m in movements])])
    table: dict[str, object] = {"corpus_stamp": to_json(stamp_of(conn, args.db)), **phrase_table(halves),
                                **material_table(rows),
                                **texture_table(upper=[r for h in hands for r in h[0]],
                                                lower=[r for h in hands for r in h[1]]),
                                "contour": {"peak": sorted(round(p["peak"], 3) for p in shapes),
                                            "range": {band: sorted(int(p["range"]) for p in shapes
                                                                   if range_band(bars=p["bars"]) == band)
                                                      for band in RANGE_BANDS}},
                                "leaps": {k: {"leaps": leaps[f"chord_tone_{k}"][0], "onsets": leaps[f"chord_tone_{k}"][1]}
                                          for k in ("after_leap", "after_step")},
                                **heads}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_HEADER + yaml.safe_dump(table, sort_keys=False, default_flow_style=None, width=118),
                   encoding="utf-8", newline="\n")
    print(f"wrote {out}: {table['population']} halves")


if __name__ == "__main__":
    main()
