"""Phase 2 -- Scope deletes. Remove every piece the plan marks out of scope
(non-JSB, modern/pad instrument, <2 or >4 tracks, out-of-compass junk notes,
whole-book collection). FK ``ON DELETE CASCADE`` removes the piece's tracks, notes,
time-signatures and meta with it.
"""
from __future__ import annotations

import collections
import sqlite3

from tools.bach_clean.plan import PiecePlan


def run(conn: sqlite3.Connection, plans: dict[int, PiecePlan]) -> dict[str, int]:
    """Delete out-of-scope pieces; return a {reason: count} deletion log."""
    log: dict[str, int] = collections.Counter()
    doomed = [(pl.piece_id,) for pl in plans.values() if not pl.kept]
    for pl in plans.values():
        if not pl.kept:
            log[pl.delete_reason] += 1
    conn.executemany("DELETE FROM tPiece WHERE ID = ?", doomed)
    conn.commit()
    return dict(log)


def validate(conn: sqlite3.Connection, plans: dict[int, PiecePlan]) -> None:
    """Every surviving piece must be one the plan kept (spec S2 validator)."""
    survivors = {p for (p,) in conn.execute("SELECT ID FROM tPiece")}
    kept_ids = {pl.piece_id for pl in plans.values() if pl.kept}
    assert survivors == kept_ids, (
        f"scope survivors != planned-kept: "
        f"{len(survivors)} vs {len(kept_ids)} (symmetric diff "
        f"{len(survivors ^ kept_ids)}) -- a delete cascaded wrong or a plan is stale")
