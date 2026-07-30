"""Invariants 5 and 6 -- derivation staleness and denormalised agreement (S10).

A stale stamp is REPORTED, not failed: a derived column computed under an older pass
version is legal, it just has to be visible (spec S10.5's "without being reported
stale"). What IS a failure: an `operator` pin whose stamp comes from a pass other
than `pin`, which means a recomputation overwrote a hand-made choice.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import Violation

_PIN_REASON = "operator"
_PIN_PASS = "pin"
# tMovement.derivation must name the pass that writes movements AND their windows.
# Phase 2 writes both atomically under one stamp, so the movement's stamp vouches for
# its encodings; a movement stamped by any other pass means something else created it
# and the encodings beneath it have no recorded provenance (operator ruling D11 --
# gated here rather than by adding a per-encoding stamp column).
_SEGMENT_PASS = "movement_segment"

# EVERY stamped column, not a sample: a staleness report that silently omits a column
# reads as "nothing is stale" when that column is. Module-level so a test can assert
# it still covers the schema -- otherwise the rule is a comment that drifts the next
# time a stamp column is added (as tSource.segment_stamp nearly did).
_STAMPED_COLUMNS = (("tNote.derivation", "tNote", "derivation", "load"),
                    ("tNote.quantise_stamp", "tNote", "quantise_stamp", "quantise"),
                    ("tTrack.derivation", "tTrack", "derivation", "load"),
                    ("tSegmentReject.stamp", "tSegmentReject", "stamp",
                     "movement_segment"),
                    ("tMovement.derivation", "tMovement", "derivation",
                     "movement_segment"),
                    ("tEncoding.quality_stamp", "tEncoding", "quality_stamp",
                     "quality"),
                    ("tEncoding.canonical_stamp", "tEncoding", "canonical_stamp",
                     "select"))


def check_derivation(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    current = {str(p): int(i) for p, i in conn.execute(
        "SELECT pass, MAX(ID) FROM tDerivation GROUP BY pass")}
    reports = [f"derivation passes: " + ", ".join(
        f"{p}={i}" for p, i in sorted(current.items()))]
    stale = _stale_counts(conn, current=current)
    reports += [f"stale {column} stamps: {count}" for column, count in stale if count]
    if not any(count for _, count in stale):
        reports.append("stale stamps: none")
    found = [Violation(invariant=5, subject=f"encoding {r[0]}", message=(
        f"is an operator pin but its canonical_stamp is pass {r[1]!r}, not "
        f"{_PIN_PASS!r} -- a recomputation overwrote a hand-pinned choice"))
        for r in conn.execute(
            "SELECT e.ID, d.pass FROM tEncoding e JOIN tDerivation d "
            "ON e.canonical_stamp = d.ID WHERE e.canonical_reason = ? AND d.pass != ?",
            (_PIN_REASON, _PIN_PASS))]
    return found, reports


def _stale_counts(conn: sqlite3.Connection, *,
                  current: dict[str, int]) -> list[tuple[str, int]]:
    counts = []
    for label, table, column, pass_name in _STAMPED_COLUMNS:
        newest = current.get(pass_name)
        if newest is None:
            continue
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table} x JOIN tDerivation d ON x.{column} = d.ID "
            f"WHERE d.pass = ? AND d.ID < ?", (pass_name, newest)).fetchone()[0]
        counts.append((label, int(count)))
    return counts


def check_window_provenance(conn: sqlite3.Connection) -> list[Violation]:
    """Every movement -- and so every window under it -- carries phase 2's stamp (D11)."""
    return [Violation(invariant=5, subject=f"movement {r[0]}", message=(
        f"is stamped by pass {r[1]!r}, not {_SEGMENT_PASS!r}; its {r[2]} encoding "
        f"window(s) therefore have no recorded provenance"))
        for r in conn.execute(
            "SELECT m.ID, d.pass, (SELECT COUNT(*) FROM tEncoding e "
            "WHERE e.movement = m.ID) FROM tMovement m "
            "JOIN tDerivation d ON m.derivation = d.ID WHERE d.pass != ?",
            (_SEGMENT_PASS,))]


def check_agreement(conn: sqlite3.Connection) -> list[Violation]:
    """Inv 6: the gate constant is a per-SOURCE fact, so it must agree across its
    encodings. The former `voices` vs `tVoice`-row-count clause went with the voice
    excision (spec S4, 2026-07-29) -- there is no denormalised voice count left."""
    return [Violation(invariant=6, subject=f"source {r[0]}", message=(
        f"has {r[1]} distinct gate_constant values across its encodings; the gate "
        f"shortfall is a per-source fact and must agree"))
        for r in conn.execute(
            "SELECT source, COUNT(DISTINCT gate_constant) FROM tEncoding "
            "WHERE gate_constant IS NOT NULL GROUP BY source "
            "HAVING COUNT(DISTINCT gate_constant) > 1")]
