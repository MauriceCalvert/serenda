"""Phase 7 -- Certify. Run the acceptance validators (spec S6) over the final clean DB
and build the clean-DB report (counts by occasion / voice-count / key, plus the
deletion / split / dedup tallies threaded through from earlier phases).

Hard guarantees (assert): no note outside the physical compass [21,108]; every piece
carries a time signature; every written ``voice`` is a valid S/A/T/B label. Softer
findings (un-nameable / un-voiceable pieces, residual dup clusters) are counted and
surfaced in the report for operator review, not fatal -- they are the spec's
"flag, never mislabel" population.
"""
from __future__ import annotations

import collections
import itertools
import re
import sqlite3

from tools.bach_clean.classify import PERIOD
from tools.bach_clean.constants import (
    COMPASS_MAX, COMPASS_MIN, DEDUP_TOL, ROUNDTRIP_TOL, SKIP_META)

_NAME_RE = re.compile(r"^BWV\d{4} \w+ in [A-G][" + chr(0x266F) + chr(0x266D) + r"]? (Major|Minor)$")
_VALID_VOICES = frozenset({"S", "A", "T", "B"})


def certify(conn: sqlite3.Connection, phase_reports: dict[str, dict]) -> str:
    """Validate + render the report. Asserts the hard guarantees; returns report text."""
    _assert_compass(conn)
    _assert_every_piece_has_meter(conn)
    _assert_voices_valid(conn)
    _assert_instruments_period(conn)
    _assert_bars_scrubbed(conn)
    _assert_requantise_roundtrip(conn)
    _assert_duration_within_span(conn)
    return _render(conn, phase_reports)


def _assert_compass(conn: sqlite3.Connection) -> None:
    bad = conn.execute("SELECT COUNT(*) FROM tNote WHERE midiNote < ? OR midiNote > ?",
                       (COMPASS_MIN, COMPASS_MAX)).fetchone()[0]
    assert bad == 0, f"{bad} notes outside compass [{COMPASS_MIN},{COMPASS_MAX}]"


def _assert_every_piece_has_meter(conn: sqlite3.Connection) -> None:
    missing = conn.execute(
        "SELECT COUNT(*) FROM tPiece p WHERE NOT EXISTS "
        "(SELECT 1 FROM tTimeSignature s WHERE s.piece = p.ID)").fetchone()[0]
    assert missing == 0, f"{missing} kept pieces have no time signature"


def _assert_bars_scrubbed(conn: sqlite3.Connection) -> None:
    """Every piece's max bar fits its offset span -- the segment-aware rebar derives bar
    from Offset, so no stray garbage bar can inflate max(bar) (#0155/#0189). The bound uses
    the smallest plausible bar (a bar shorter than 1/4 whole note is not a real metre)."""
    bad = conn.execute(
        "SELECT COUNT(*) FROM (SELECT MAX(n.bar) mb, MAX(n.Offset) mo FROM tNote n "
        "JOIN tTrack t ON n.track = t.ID GROUP BY t.piece) WHERE mb > 4 * mo + 20").fetchone()[0]
    assert bad == 0, f"{bad} pieces keep an out-of-span bar (rebar failed to derive from Offset)"


def _assert_requantise_roundtrip(conn: sqlite3.Connection) -> None:
    """Every requantised note reproduces its own raw timing (requantisation spec S9, R1).

    This is the gate against the failure that costs months: a mis-recognition shifts notes
    slightly, nothing crashes, and harmony/cadence analysis goes quietly wrong. Skipped
    pieces are EXEMPT by name rather than by silence -- a piece nobody touched must not be
    what makes this pass. The snapped value is the exact rational the raw value already sat
    on, so the residual is float representation only, orders below ROUNDTRIP_TOL.
    """
    marks = ",".join("?" * len(SKIP_META))
    bad = conn.execute(
        "SELECT COUNT(*) FROM tNote n JOIN tTrack t ON n.track = t.ID "
        f"WHERE t.piece NOT IN (SELECT piece FROM tMeta WHERE type IN ({marks})) "
        "AND ABS(n.Offset - n.rawOffset) > ?",
        (*SKIP_META, ROUNDTRIP_TOL)).fetchone()[0]
    assert bad == 0, (f"{bad} requantised notes do not reproduce their rawOffset within "
                      f"{ROUNDTRIP_TOL} -- recognition wrote an onset the raw axis does not "
                      "support")


def _assert_duration_within_span(conn: sqlite3.Connection) -> None:
    """No rewritten note sounds past the next onset in its own voice (spec D8).

    `Duration <= IOI` is true by construction of the recovery, so this gate exists to catch
    the construction being broken, not the data. It is the invariant whose 0.53% violation
    rate condemned gate-only recovery (spec S3.6), so it must never be quietly relaxed.
    Only rewritten pieces are checked -- a piece left on the binary ladder never claimed it.
    """
    rows = conn.execute(
        "SELECT t.piece, n.voice, n.Offset, n.Duration FROM tNote n JOIN tTrack t ON "
        "n.track = t.ID WHERE n.durationDoubt IS NOT NULL "
        "ORDER BY t.piece, n.voice, n.Offset").fetchall()
    bad = 0
    for (_, _), group in itertools.groupby(rows, key=lambda r: (r[0], r[1])):
        seq = list(group)
        for (_, _, onset, dur), (_, _, nxt, _) in zip(seq, seq[1:]):
            bad += nxt > onset + 1e-9 and dur > nxt - onset + 1e-7
    assert bad == 0, (f"{bad} rewritten notes sound past the next onset in their own voice; "
                      "the recovery's IOI cap has been broken")


def _assert_voices_valid(conn: sqlite3.Connection) -> None:
    bad = conn.execute(
        "SELECT COUNT(*) FROM tNote WHERE voice IS NOT NULL AND voice NOT IN ('S','A','T','B')"
    ).fetchone()[0]
    assert bad == 0, f"{bad} notes carry an invalid voice label"


def _assert_instruments_period(conn: sqlite3.Connection) -> None:
    names = {n for (n,) in conn.execute(
        "SELECT DISTINCT i.name FROM tTrack t JOIN tInstrument i ON t.instrument = i.ID")}
    intruders = names - PERIOD
    assert not intruders, f"non-period instruments survived scope: {sorted(intruders)}"


def _render(conn: sqlite3.Connection, phase_reports: dict[str, dict]) -> str:
    pieces = conn.execute("SELECT COUNT(*) FROM tPiece").fetchone()[0]
    named = conn.execute("SELECT COUNT(*) FROM tPiece WHERE name IS NOT NULL").fetchone()[0]
    bad_names = [nm for (nm,) in conn.execute("SELECT name FROM tPiece WHERE name IS NOT NULL")
                 if not _NAME_RE.match(nm)]
    by_occ = conn.execute(
        "SELECT value, COUNT(*) FROM tMeta WHERE type='occasion' GROUP BY value ORDER BY 2 DESC"
    ).fetchall()
    by_voices = conn.execute(
        "SELECT voices, COUNT(*) FROM (SELECT t.piece, COUNT(DISTINCT n.voice) AS voices "
        "FROM tNote n JOIN tTrack t ON n.track=t.ID GROUP BY t.piece) GROUP BY voices ORDER BY 1"
    ).fetchall()
    residual = _residual_dup_clusters(conn)
    lines = ["bach_clean.db -- certify report", "=" * 40,
             f"pieces (rows)        : {pieces}",
             f"named (valid `name`) : {named}",
             f"flagged (name NULL)  : {pieces - named}",
             f"malformed names      : {len(bad_names)} {bad_names[:5]}",
             f"residual dup clusters: {residual}", ""]
    for label, rep in phase_reports.items():
        lines.append(f"[{label}] {rep}")
    lines.append("")
    lines.append("voice-count distribution: " + ", ".join(f"{v}->{n}" for v, n in by_voices))
    lines.append("occasions:")
    lines += [f"  {n:5d}  {occ}" for occ, n in by_occ]
    assert not bad_names, f"{len(bad_names)} pieces have a malformed name, e.g. {bad_names[:3]}"
    return "\n".join(lines)


def _residual_dup_clusters(conn: sqlite3.Connection) -> int:
    """Count surviving (BWV, occasion) groups still holding a within-2% note-count pair
    (should be 0 after dedup, modulo pieces flagged distinct)."""
    groups: dict[tuple, list[int]] = collections.defaultdict(list)
    for bwv, occ, notes in conn.execute(
            "SELECT (SELECT value FROM tMeta WHERE piece=p.ID AND type='bwv' LIMIT 1),"
            "       (SELECT value FROM tMeta WHERE piece=p.ID AND type='occasion' LIMIT 1),"
            "       (SELECT COUNT(*) FROM tNote n JOIN tTrack t ON n.track=t.ID WHERE t.piece=p.ID)"
            " FROM tPiece p"):
        if bwv is not None and occ is not None:
            groups[(bwv, occ)].append(int(notes))
    residual = 0
    for counts in groups.values():
        counts.sort()
        for a, b in zip(counts, counts[1:]):
            if abs(a - b) <= DEDUP_TOL * max(a, b, 1):
                residual += 1
                break
    return residual
