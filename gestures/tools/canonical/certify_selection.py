"""Invariants 3 and 4 -- selection and ordinal identity (spec S10.3/S10.4).

Ordinal CONTIGUITY is deliberately not gated: renumbering a lone middle movement to 1
would destroy the identity `work + ordinal` carries (BWV147 exists in the sources only
as movement 10) and would silently re-key everything when a fuller source lands. What
is gated: ordinals >= 1, unique within a work, and every movement has at least one
encoding -- a movement exists BECAUSE notes exist.
"""
from __future__ import annotations

import sqlite3

from tools.canonical.certify_types import Violation

# The S6 rule-name roster; a reason outside it means a rule table wrote something the
# spec does not define, so a consumer could not interpret the choice. `path_order` is
# the deterministic terminus (operator ruling D5, 2026-07-28).
_REASONS = frozenset({"operator", "quantise_quality", "most_voices", "named_source",
                      "only_encoding", "path_order"})


def check_selection(conn: sqlite3.Connection) -> list[Violation]:
    found: list[Violation] = []
    for movement, in conn.execute("SELECT ID FROM tMovement ORDER BY ID").fetchall():
        rows = conn.execute(
            "SELECT ID, is_junk, is_canonical, canonical_reason FROM tEncoding "
            "WHERE movement = ? ORDER BY ID", (movement,)).fetchall()
        clean = [r for r in rows if not r[1]]
        canonical = [r for r in rows if r[2]]
        if not clean:
            found += [Violation(invariant=3, subject=f"movement {movement}",
                                message="every encoding is junk, yet one is marked "
                                        "canonical") for _ in canonical[:1]]
            continue
        found += _one_canonical(movement=movement, clean=clean, canonical=canonical)
    return found


def _one_canonical(*, movement: int, clean: list, canonical: list) -> list[Violation]:
    subject = f"movement {movement}"
    if len(canonical) != 1:
        return [Violation(invariant=3, subject=subject, message=(
            f"has {len(canonical)} canonical encodings; exactly one is required "
            f"({len(clean)} non-junk candidates)"))]
    chosen = canonical[0]
    if chosen[3] is None or str(chosen[3]) not in _REASONS:
        return [Violation(invariant=3, subject=subject, message=(
            f"canonical encoding {chosen[0]} carries reason {chosen[3]!r}, which is "
            f"not one of {sorted(_REASONS)}"))]
    if chosen[1]:
        return [Violation(invariant=3, subject=subject, message=(
            f"canonical encoding {chosen[0]} is junk while {len(clean)} clean "
            f"sibling(s) exist -- the clean encoding must win (S5)"))]
    return []


def check_ordinals(conn: sqlite3.Connection) -> list[Violation]:
    found = [Violation(invariant=4, subject=f"movement {r[0]}", message=(
        f"has ordinal {r[1]}; ordinals are 1-based identities"))
        for r in conn.execute("SELECT ID, ordinal FROM tMovement WHERE ordinal < 1")]
    found += [Violation(invariant=4, subject=f"work {r[0]}", message=(
        f"has {r[2]} movements sharing ordinal {r[1]} -- ordinal is an identity"))
        for r in conn.execute(
            "SELECT work, ordinal, COUNT(*) FROM tMovement GROUP BY work, ordinal "
            "HAVING COUNT(*) > 1")]
    found += [Violation(invariant=4, subject=f"movement {r[0]}", message=(
        "has no encoding -- a movement exists because notes exist"))
        for r in conn.execute(
            "SELECT ID FROM tMovement WHERE ID NOT IN "
            "(SELECT movement FROM tEncoding)")]
    return found
