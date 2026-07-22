"""Driver -- the deterministic, re-runnable bach_clean pipeline (spec S7).

Reads the pristine ``bach.db``, emits ``bach_clean.db`` by running the seven ordered
phases on a fresh copy. No RNG, no source mutation. Run from the repo root (so the
catalogue / genres reference paths resolve), pointing at the main-checkout corpus:

    PYTHONPATH=<worktree>/gestures python -m tools.bach_clean.build \
        --source gestures/corpus/bach.db --target gestures/corpus/bach_clean.db
"""
from __future__ import annotations

import argparse
import os
import sys

from tools.bach_clean import (
    catalogue, dbio, p1_identity, p2_scope, p3_segment, p4_voice, p5_dedup,
    p6_hygiene, p7_certify)
from tools.bach_clean.constants import CATALOGUE_MD, GENRES_DIR
from tools.bach_clean.occasions import known_set


def build(source: str, target: str, catalogue_md: str, genres_dir: str) -> str:
    """Run the whole pipeline; return the certify report text."""
    cat = catalogue.parse(catalogue_md)
    known = known_set(dbio.genre_stems(genres_dir))     # validated occasion vocabulary
    assert known, "empty occasion vocabulary -- data/genres missing?"

    dbio.copy_source(source, target)                    # Phase 0: scaffold
    conn = dbio.connect(target)
    dbio.add_columns(conn)

    plans = p1_identity.run(conn, cat)                  # Phase 1
    reports: dict[str, dict] = {}
    reports["2 scope"] = p2_scope.run(conn, plans)      # Phase 2
    p2_scope.validate(conn, plans)
    reports["3 segment"] = p3_segment.run(conn, plans)  # Phase 3
    reports["4 voice"] = p4_voice.run(conn)             # Phase 4
    reports["5 dedup"] = p5_dedup.run(conn)             # Phase 5
    reports["6 hygiene"] = p6_hygiene.run(conn)         # Phase 6
    report = p7_certify.certify(conn, reports)          # Phase 7
    conn.close()
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Build bach_clean.db from bach.db")
    ap.add_argument("--source", default=os.path.join("gestures", "corpus", "bach.db"))
    ap.add_argument("--target", default=os.path.join("gestures", "corpus", "bach_clean.db"))
    ap.add_argument("--catalogue", default=CATALOGUE_MD)
    ap.add_argument("--genres", default=GENRES_DIR)
    ap.add_argument("--report", default=None, help="write the certify report here too")
    args = ap.parse_args()
    report = build(args.source, args.target, args.catalogue, args.genres)
    sys.stdout.write(report + "\n")     # CLI entry point (L016: not library print)
    if args.report is not None:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(report + "\n")


if __name__ == "__main__":
    main()
