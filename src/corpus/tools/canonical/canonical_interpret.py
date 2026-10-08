"""Phase 9: the Tier-2 interpretation pass over the decorated canonical corpus.

A canonical-corpus PHASE, for the same reason decoration is one (operator ruling 2026-07-30,
"extend the canonical pipeline"): it WRITES the corpus, and A009 allows `analysis -> corpus` but
never the reverse, so it cannot live under `analysis/`.

Idempotent and SEPARATELY INVOCABLE: `interpret_all` rebuilds the Tier-2 tables and repopulates
them from an existing corpus, so a Tier-2 change costs one pass, not a re-import of 1,884 sources
and not a re-run of decoration.

Invoked through `tools/corpus/canonical_interpret_cli.py` (A010: src/ is library code, and a
module that is both a library and a program is pulled in two directions).

TIER 2 IS CALIBRATED, NOT EXACT (E008). Every row carries method + confidence + run_date, and
re-running MAY move labels -- the deliberate opposite of Tier 1's byte-determinism. That is why
this is a separate phase from decoration rather than more of it: the two have different contracts,
and a consumer must be able to tell which one it is reading.

THE LAYER ORDER IS A DEPENDENCY ORDER, and every step withholds rather than defaults:

    T1 key areas   <- Tier-1 notes + the CATALOGUE home key      (needs bars)
    T2 harmony     <- Tier-1 notes + metre map + T1 key areas    (needs T1)
    T3 roles       <- Tier-1 notes/tVertical + T2 harmony        (needs T2)
    T4 cadences    <- Tier-1 degrees + T3 local degrees          (needs bars + a key)
    T5 cells       <- Tier-1 mel_interval                        (offset-based: ALL movements)
    T5 themes      <- Tier-1 mel_interval + T4 cadence onsets    (offset-based: ALL movements)
    T6 classes     <- T4 + T5 + Tier-1 figures/metrics           (every movement, honest conf)

T5 THEMES READS T4, BUT IS NOT GATED BY IT. The three mechanical roles come off the interval
string alone; only `ritornello` -- and the cadence veto on `episode` -- needs a seam to sit at.
So a movement T4 withheld still gets its head, subjects, answer and countersubject, and simply
carries no returns. That is why themes stays offset-based and runs for every movement, while
running AFTER the layer it consults.

Running a later layer without an earlier one is not defended against by a table check here: the
driver runs them in order, and each layer's own report names how many movements it skipped and
why. That cascade is the point -- 92 movements have no trusted metre (2026-08-03 corpus), so they
have no bars, so they have no key areas, so they have no harmony and no roles. Reported at every
step, invented at none.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import (interpret_cadences, interpret_classes, interpret_read,
                                    interpret_roles, interpret_schema, interpret_theme_build,
                                    interpret_tonal, interpret_vocabulary)
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.decorate_schema import DECO_TABLES, present_tables

logger = logging.getLogger("canonical_interpret")

INTERPRET_PASS = "interpret"
# 2.0.0 -- Tier 2 stopped reading the catalogue. `catalogue_path` is gone from this pass and
# from T6: the work genre comes from `tWork.genre` through `vMovement` (E16), because E11
# makes the DB authoritative after the build and forbids a standing catalogue join. The
# layer's rows are keyed on `actuator` rather than a `(track, channel)` label with it.
# 2.1.0 -- T5's verify tail (findings 0190/0191): `tTheme.role` gains ritornello / episode /
# countersubject, `tTheme.actuator` is NULL for the movement-scoped episode, and T6 gains the
# three structural scans that reach the ambiguous tail (bass ostinato, medial bipartition, head
# returns). Labels move, which is exactly what `run_date` exists to mark.
# 2.2.0 -- the menuet is ONE occasion (#0223). `interpret_occasion._FORMS` normalises `minuet`
# onto `menuet`, as it already did for giga/gigue and chaconne/ciacona, and the unreachable
# `minuet` member is dropped from `interpret_class._DANCE`. One movement's `occasion` moves
# (menuet 28 -> 29, minuet 1 -> 0, measured on the 2026-07-31 corpus); no form, texture or
# idiom label moves, because both spellings already took the same `_DANCE` branch.
# 3.0.0 -- T2 harmony is the beat-windowed chord identifier (harmonic_grammar_campaign.md
# section 5.7): the window is the notated beat, pitch classes weigh their sounding duration,
# spans coalesce on ROOT with one quality decision per run, ambiguous windows are absorbed,
# and an under-determined window is WITHHELD. tHarmony moves wholesale (BWV 846/1: 8.37
# spans/bar -> ~1/bar) and every T3 role judged against it moves with it -- the labels'
# largest deliberate migration since the layer existed, which is what the major bump marks.
INTERPRET_VERSION = "3.2.0"   # 3.1: DCML labels transcribed (S2); 3.2: S4 key confirmation, local-mode cadences


def interpret_all(conn: sqlite3.Connection, *,
                  run_date: str) -> dict[str, dict[str, int]]:
    """Rebuild and repopulate every Tier-2 table; returns each layer's report.

    STAMPS THE LAYER: one `tDerivation` row (pass 'interpret', version INTERPRET_VERSION),
    REPLACED on every run so the DB always states which interpret code last wrote it. The
    ROWS stay date-stamped rather than derivation-keyed (E008, module docstring above) -- the
    stamp marks the SNAPSHOT, and it is what lets certify and the analysis engine refuse a
    Tier-2 layer the code has moved past instead of silently consuming it."""
    missing = sorted(set(DECO_TABLES) - present_tables(conn))
    assert not missing, (
        f"this corpus has no complete decoration layer (missing {missing}), and Tier 2 is built "
        f"ENTIRELY on Tier 1 -- every melodic interval, metric weight and home-key degree it "
        f"reads comes from there. Run canonical_decorate first (phase 8).")
    movements = len(interpret_read.movements(conn))
    interpret_schema.rebuild(conn)
    conn.execute("DELETE FROM tDerivation WHERE pass = ?", (INTERPRET_PASS,))
    mint_derivation(conn, pass_name=INTERPRET_PASS, version=INTERPRET_VERSION,
                    ran_at=run_date)
    reports = {
        "T1_keyareas": interpret_tonal.build_key_areas(conn, run_date=run_date),
        "T2_harmony": interpret_tonal.build_harmony(conn, run_date=run_date),
        "T3_roles": interpret_roles.build_roles(conn, run_date=run_date),
        "T4_cadences": interpret_cadences.build_cadences(conn, run_date=run_date),
        "T5_cells": interpret_vocabulary.build_cells(conn, run_date=run_date),
        "T5_themes": interpret_theme_build.build_themes(conn, run_date=run_date),
        "T6_classes": interpret_classes.build_classes(conn, run_date=run_date),
    }
    logger.info("interpret: %d canonical movements, run_date %s", movements, run_date)
    return reports
