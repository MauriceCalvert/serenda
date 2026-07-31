"""Phase 9: the Tier-2 interpretation pass over the decorated canonical corpus.

A canonical-corpus PHASE, for the same reason decoration is one (operator ruling 2026-07-30,
"extend the canonical pipeline"): it WRITES the corpus, and A009 allows `analysis -> corpus` but
never the reverse, so it cannot live under `analysis/`.

Idempotent and SEPARATELY INVOCABLE: `interpret_all` rebuilds the Tier-2 tables and repopulates
them from an existing corpus, so a Tier-2 change costs one pass, not a re-import of 1,884 sources
and not a re-run of decoration.

    python -m corpus.tools.canonical.canonical_interpret --db corpus/canonical.db \\
        [--run-date 2026-07-30]

TIER 2 IS CALIBRATED, NOT EXACT (E008). Every row carries method + confidence + run_date, and
re-running MAY move labels -- the deliberate opposite of Tier 1's byte-determinism. That is why
this is a separate phase from decoration rather than more of it: the two have different contracts,
and a consumer must be able to tell which one it is reading.

THE LAYER ORDER IS A DEPENDENCY ORDER, and every step withholds rather than defaults:

    T1 key areas   <- Tier-1 notes + the CATALOGUE home key      (needs bars)
    T2 harmony     <- Tier-1 tSlice + T1 key areas               (needs T1)
    T3 roles       <- Tier-1 notes/tVertical + T2 harmony        (needs T2)
    T4 cadences    <- Tier-1 degrees + T3 local degrees          (needs bars + a key)
    T5 vocabulary  <- Tier-1 mel_interval                        (offset-based: ALL movements)
    T6 classes     <- T4 + T5 + Tier-1 figures/metrics           (every movement, honest conf)

Running a later layer without an earlier one is not defended against by a table check here: the
driver runs them in order, and each layer's own report names how many movements it skipped and
why. That cascade is the point -- 24 movements have no trusted metre, so they have no bars, so they
have no key areas, so they have no harmony and no roles. Reported at every step, invented at none.
"""
from __future__ import annotations

import argparse
import datetime
import logging
import os
import sqlite3
import sys

from corpus.tools.canonical import (interpret_cadences, interpret_classes, interpret_read,
                                    interpret_roles, interpret_schema, interpret_tonal,
                                    interpret_vocabulary)
from corpus.tools.canonical.decorate_schema import DECO_TABLES, present_tables

logger = logging.getLogger("canonical_interpret")

INTERPRET_PASS = "interpret"
INTERPRET_VERSION = "1.0.0"
_HERE = os.path.dirname(os.path.abspath(__file__))
_CATALOGUE = os.path.normpath(os.path.join(
    _HERE, "..", "..", "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))


def interpret_all(conn: sqlite3.Connection, *, run_date: str,
                  catalogue_path: str = _CATALOGUE) -> dict[str, dict[str, int]]:
    """Rebuild and repopulate every Tier-2 table; returns each layer's report."""
    missing = sorted(set(DECO_TABLES) - present_tables(conn))
    assert not missing, (
        f"this corpus has no complete decoration layer (missing {missing}), and Tier 2 is built "
        f"ENTIRELY on Tier 1 -- every melodic interval, metric weight and home-key degree it "
        f"reads comes from there. Run canonical_decorate first (phase 8).")
    movements = len(interpret_read.movements(conn))
    interpret_schema.rebuild(conn)
    reports = {
        "T1_keyareas": interpret_tonal.build_key_areas(conn, run_date=run_date),
        "T2_harmony": interpret_tonal.build_harmony(conn, run_date=run_date),
        "T3_roles": interpret_roles.build_roles(conn, run_date=run_date),
        "T4_cadences": interpret_cadences.build_cadences(conn, run_date=run_date),
        "T5_cells": interpret_vocabulary.build_cells(conn, run_date=run_date),
        "T5_themes": interpret_vocabulary.build_themes(conn, run_date=run_date),
        "T6_classes": interpret_classes.build_classes(
            conn, catalogue_path=catalogue_path, run_date=run_date),
    }
    logger.info("interpret: %d canonical movements, run_date %s", movements, run_date)
    return reports


def main() -> None:
    """The runner edge (A008): the wall clock is read HERE and nowhere below.

    `--run-date` is optional so `build_canonical.cmd` can invoke the phase without inventing a
    date in batch; `interpret_all` still requires one as data, and a test pins it.
    """
    ap = argparse.ArgumentParser(description="Interpret a canonical corpus (Tier 2, phase 9).")
    ap.add_argument("--db", required=True, help="canonical.db to interpret IN PLACE")
    ap.add_argument("--run-date", default=None,
                    help="ISO date stamp for this snapshot (default: today)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_date = args.run_date or datetime.date.today().isoformat()
    conn = sqlite3.connect(args.db, timeout=60)
    reports = interpret_all(conn, run_date=run_date)
    for layer, report in reports.items():
        print(f"{layer}: {report}", file=sys.stdout)


if __name__ == "__main__":
    main()
