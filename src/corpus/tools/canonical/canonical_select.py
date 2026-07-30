"""Phase 6 (spec S6/S8): is_canonical, with a stored reason and a stamp.

Two rules govern the write and both are about not lying later. An `operator` pin is
never recomputed (S10.5) -- the pass reads it, keeps it, and counts it. And a
selection that WOULD change under a newer version is REPORTED, not swapped: improving
the quality vector must not silently alter which music the corpus presents (spec S6,
the #0204 lesson applied to content). `--adopt` is the explicit act of accepting the
new winners.
"""
from __future__ import annotations

import logging
import os
import sqlite3
from dataclasses import dataclass

import yaml

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.selection_engine import choose, load_rules

logger = logging.getLogger("canonical_select")

SELECT_PASS = "select"
SELECT_VERSION = "1.0.0"
PIN_PASS = "pin"
PIN_REASON = "operator"

# MUST stay identical to selection_engine.RANKABLE plus the bookkeeping columns
# (ID/source/path/is_canonical/canonical_reason). The engine's load-time assert
# promises a ranked key names "a column the selector reads"; a key admitted by
# RANKABLE but absent HERE would compare every candidate equal and vanish without a
# word -- the exact failure that assert exists to prevent. `tracks` and
# `nonbinary_durations` were in RANKABLE and missing here (found while excising
# `voices`, 2026-07-29); no shipped rule named either, so nothing selected differently.
_COLUMNS = ("ID", "source", "path", "notes", "tracks", "grid_class",
            "onsets_displaced", "duration_doubt", "metre_reliable", "gate_constant",
            "onset_dispersion", "tempo_events", "nonbinary_durations", "is_junk",
            "is_canonical", "canonical_reason")


@dataclass(frozen=True)
class SelectReport:
    derivation: int
    selected: int
    would_change: tuple[str, ...]
    pinned: int


def select_canonical(conn: sqlite3.Connection, *, rules_path: str, pins_path: str,
                     ran_at: str, adopt: bool = False) -> SelectReport:
    rules = load_rules(rules_path)
    pins = _load_pins(pins_path)
    derivation = mint_derivation(conn, pass_name=SELECT_PASS,
                                 version=SELECT_VERSION, ran_at=ran_at)
    pin_stamp = mint_derivation(conn, pass_name=PIN_PASS, version=SELECT_VERSION,
                                ran_at=ran_at)
    selected, pinned = 0, 0
    would_change: list[str] = []
    for movement, key in _movements(conn):
        candidates = _candidates(conn, movement=movement, pins=pins, key=key)
        if not candidates:
            continue
        held = _pinned_winner(candidates)
        winner, reason = (held, PIN_REASON) if held else choose(candidates,
                                                                rules=rules)
        stamp = pin_stamp if reason == PIN_REASON else derivation
        pinned += int(reason == PIN_REASON)
        previous = [c for c in candidates if c["is_canonical"]]
        if previous and previous[0]["ID"] != winner["ID"] and not adopt:
            would_change.append(
                f"{key}: keeps {previous[0]['path']} (stored "
                f"{previous[0]['canonical_reason']}); this run would pick "
                f"{winner['path']} ({reason})")
            continue
        _write_winner(conn, movement=movement, winner=winner, reason=reason,
                      stamp=stamp)
        selected += 1
    logger.info("phase 6: %d canonical (%d pinned), %d would change",
                selected, pinned, len(would_change))
    return SelectReport(derivation=derivation, selected=selected,
                        would_change=tuple(would_change), pinned=pinned)


def _load_pins(path: str) -> dict[str, str]:
    assert os.path.isfile(path), f"operator pins not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and "pins" in raw, (
        f"{path}: expected a mapping with a 'pins' key (an empty list is fine)")
    entries = raw["pins"] or []
    return {str(e["movement"]): str(e["source"]) for e in entries}


def _movements(conn: sqlite3.Connection) -> list[tuple[int, str]]:
    return [(int(r[0]), f"{r[1]}/{r[2]}/{r[3]}/{r[4]}") for r in conn.execute(
        "SELECT m.ID, w.catalog, w.catalog_number, w.variant, m.ordinal "
        "FROM tMovement m JOIN tWork w ON m.work = w.ID ORDER BY m.ID")]


def _candidates(conn: sqlite3.Connection, *, movement: int, pins: dict[str, str],
                key: str) -> list[dict]:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    rows = cur.execute(
        "SELECT e.*, s.path AS path FROM tEncoding e JOIN tSource s "
        "ON e.source = s.ID WHERE e.movement = ? ORDER BY e.ID", (movement,))
    candidates = [{c: r[c] for c in _COLUMNS} for r in rows]
    pinned_path = pins.get(key)
    for candidate in candidates:
        candidate["pinned"] = pinned_path is not None and \
            os.path.normcase(str(candidate["path"])) == os.path.normcase(pinned_path)
    assert pinned_path is None or any(c["pinned"] for c in candidates), (
        f"operator pin for {key} names {pinned_path!r}, which is not an encoding of "
        f"that movement -- fix the pin or the path; a pin may not select nothing."
    )
    assert pinned_path is None or any(c["pinned"] and not c["is_junk"]
                                      for c in candidates), (
        f"operator pin for {key} names {pinned_path!r}, whose encoding is JUNK "
        f"(junk_notes/notes > JUNK_MAX). Invariant S10.3 requires the canonical to "
        f"be non-junk, so certify would reject this build. Pin a clean encoding, or "
        f"take the junk criterion to the operator -- do not weaken the gate here."
    )
    return [c for c in candidates if not c["is_junk"]]


def _pinned_winner(candidates: list[dict]) -> dict | None:
    """The pin for this movement, read from operator_pins.yaml -- the declaration.

    Only a DECLARED pin counts. S10.5's immunity is against RECOMPUTATION: re-running
    the pass over an unchanged pins file never moves the pin, however the quality
    vector shifts. It is not immunity against the operator -- if the pin is taken out
    of the file, the movement returns to the rule table, because otherwise the file
    that exists to control the choice could set a pin and never release one.
    """
    declared = [c for c in candidates if c["pinned"]]
    return declared[0] if declared else None


def _write_winner(conn: sqlite3.Connection, *, movement: int, winner: dict,
                  reason: str, stamp: int) -> None:
    """Clear every other encoding of the movement, then mark the winner.

    The clear is UNCONDITIONAL, including over a stale `operator` row. Exempting
    pins here would leave TWO canonical encodings on one movement whenever a pin is
    moved or removed -- an S10.3 violation written by the very code that is supposed
    to honour the pin. Immunity lives in the SELECTION (a pin always wins its
    movement, _pinned_winner), not in the write.
    """
    conn.execute(
        "UPDATE tEncoding SET is_canonical = 0, canonical_reason = NULL, "
        "canonical_stamp = NULL WHERE movement = ? AND ID != ?",
        (movement, winner["ID"]))
    conn.execute(
        "UPDATE tEncoding SET is_canonical = 1, canonical_reason = ?, "
        "canonical_stamp = ? WHERE ID = ?", (reason, stamp, winner["ID"]))
