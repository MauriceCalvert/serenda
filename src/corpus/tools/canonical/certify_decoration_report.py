"""What the certify REPORT says about the decoration layer -- counts, not verdicts.

Split from `certify_decoration` under M008 (#0208). The seam is the one certify itself draws:
a VIOLATION is a claim the corpus is wrong, a REPORT LINE is a measurement a human reads to
see what the layer holds. They fail differently and they are read by different people, and
keeping them apart is why an empty layer can report its absence without that being a fault.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import scalar
from corpus.tools.canonical.decorate_schema import DECO_TABLES, deco_stamps



def _reports(conn: sqlite3.Connection) -> list[str]:
    """The legal states of a present layer, made visible (SPEC section 11 gates the report too)."""
    stamps = deco_stamps(conn)
    stamp = conn.execute(
        "SELECT pass, version, ran_at FROM tDerivation WHERE ID = ?",
        (min(stamps),)).fetchone() if stamps else None
    counts = ", ".join(f"{t}={scalar(conn, f'SELECT COUNT(*) FROM {t}')}"
                       for t in DECO_TABLES)
    withheld = conn.execute(
        "SELECT COUNT(*) FILTER (WHERE degrees = 0), COUNT(*) FILTER (WHERE metric = 0), "
        "COUNT(*) FROM (SELECT COUNT(degree) AS degrees, COUNT(beat_strength) AS metric "
        "FROM tNoteDeco GROUP BY movement)").fetchone()
    return [f"decoration layer: PRESENT, stamp "
            f"{'/'.join(map(str, stamp)) if stamp else 'none (layer empty)'}",
            f"decoration rows: {counts}",
            f"decorated movements: {int(withheld[2])}; degree withheld (no clean catalogue "
            f"key) on {int(withheld[0])}; metric withheld (metre refused) on "
            f"{int(withheld[1])}"]

