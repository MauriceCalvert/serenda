"""Canonical-schema reader for build_samples (#0248): the Bach source is canonical.db.

build_samples' native reader is the LEGACY composer schema (vPiece / tTrack). Bach now lives in
canonical.db, whose surface is vMovement (movements, not pieces -- there is deliberately no vPiece);
its notes are keyed to tActuator, not tTrack. This module supplies the SAME two shapes build_samples
consumes -- a per-movement metadata map and a per-movement list of (offset, duration, track, bar,
beat, midi) tuples -- so note_format's pure emit layer (header_lines / data_lines / safe_stem) is
reused unchanged.

Only inferpitch/infermode/timenum/timeden reach the analysis loader (notesload); the rest of the
.note header is legibility. The mapping decisions this reader makes (#0248 step 1):
  * InferPitch/InferMode <- vMovement.key ("C major" -> "C","major"). Canonical spells the tonic with
    a Unicode accidental, so it is ASCII-folded (C# / Ab) to match build_key's names. A MODAL or
    AMBIGUOUS key ("C Dorian", "A major / G major") the major/minor .note header cannot carry is
    withheld as "missing" -- notesload then infers no key and keeps the opening's notes, exactly as a
    legacy missing key behaved.
  * Tempo is "missing": canonical dropped tempo entire (CLAUDE.md). Polyphony is "missing" too -- a
    legacy inference flag with no canonical column.
  * Tracks <- actuator count; Instruments <- the tActuatorInstrument relation (absent = "missing").
  * Offset and Duration are EXACT Fractions: the offset from the ticks themselves ((onset_tick - origin_tick) over
    4 ppq, asserted equal to the stored Offset), the duration recovered exactly from its stored float
    (`_stored_fraction`). `note_format` writes them in lowest terms, so a read-back lands on the very tick.
  * A METRE-REFUSED movement (no bar/beat) is skipped -- it has no metric frame for a .note opening,
    the same withholding every bar-keyed Tier-2 pass makes.
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

from corpus.tools.canonical.quantise_grid import whole_notes

_MISSING = "missing"      # the sentinel notesload._get reads as absent (legacy vPiece COALESCE)
# A bound on a stored Duration's denominator: twice the largest 4 * ppq in the corpus (16384 ppq), so every
# tick-derived value is inside it (`_stored_fraction`).
_DENOMINATOR_BOUND: int = 1 << 17
_SHARP, _FLAT = "\u266f", "\u266d"    # L026: ASCII source, glyph built from its code point


def is_canonical(conn: sqlite3.Connection) -> bool:
    """True when this DB is a canonical corpus (has vMovement), not a legacy composer DB (vPiece)."""
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'view' AND name = 'vMovement'").fetchone()
    return row is not None


def _tonic_mode(key: str | None) -> tuple[str, str]:
    """(InferPitch, InferMode) from a canonical key label, or ("missing","missing") when it is
    absent, modal, or ambiguous -- anything the major/minor .note header cannot express."""
    if key is None or " " not in key:
        return _MISSING, _MISSING
    tonic, mode = key.rsplit(" ", 1)
    tonic = tonic.replace(_SHARP, "#").replace(_FLAT, "b")
    if mode not in ("major", "minor") or " " in tonic:
        return _MISSING, _MISSING
    return tonic, mode


def _or_missing(value: object) -> object:
    return _MISSING if value is None else value


def _instruments(conn: sqlite3.Connection) -> dict[int, list[str]]:
    """movement -> its actuators' instruments (tActuatorInstrument; an actuator with no row = none)."""
    out: dict[int, list[str]] = {}
    for movement, instrument in conn.execute(
            "SELECT a.movement, i.instrument FROM tActuator a "
            "JOIN tActuatorInstrument i ON i.actuator = a.ID ORDER BY a.movement, a.ordinal"):
        out.setdefault(int(movement), []).append(str(instrument))
    return out


def load_meta(conn: sqlite3.Connection) -> dict:
    """Per-movement .note header map keyed by movement id -- one value per META_FIELDS field plus
    sourceFile, the shape header_lines/safe_stem read."""
    instruments = _instruments(conn)
    conn.row_factory = sqlite3.Row
    meta: dict = {}
    for m in conn.execute("SELECT ID, sourceFile, notes, time_num, time_den, key, actuators "
                          "FROM vMovement"):
        tonic, mode = _tonic_mode(m["key"])
        instr = instruments.get(int(m["ID"]), [])
        meta[int(m["ID"])] = {
            "sourceFile": m["sourceFile"], "Notes": m["notes"], "Polyphony": _MISSING,
            "InferPitch": tonic, "InferMode": mode,
            "TimeNum": _or_missing(m["time_num"]), "TimeDen": _or_missing(m["time_den"]),
            "Tempo": _MISSING, "Tracks": m["actuators"],
            "NumInstruments": len(instr), "Instruments": ",".join(instr) or _MISSING,
        }
    return meta


def load_notes(conn: sqlite3.Connection, limit: int | None, piece_id: int | None) -> dict:
    """Notes per movement as (offset, duration, track, bar, beat, midi), ordered within each
    movement by (onset_tick, -midi, duration) to match the legacy reader's tie-break. `track` is the
    actuator ordinal (the voice separator). Reads the base note surface (tNote -> tActuator),
    restricted to PREFERRED movements (join vMovement) with JUNK notes (tNoteJunk) excluded; the raw
    tNote.Duration is always present, where vNoteStrict NULLs it on duration-doubt (the .note carries
    no doubt flag, so the doubt-nulled surface is the wrong one here). Metre-refused notes (no bar) are
    excluded, so a movement with no metre yields none. Named params so nothing is interpolated.
    """
    and_piece = "AND a.movement = :piece" if piece_id is not None else ""
    cap = "" if limit is None else "WHERE rn <= :limit"
    sql = f"""
        SELECT movement, rel_tick, ppq, Offset, Duration, actuator_ordinal, bar, beat, midiNote FROM (
            SELECT a.movement AS movement, n.onset_tick - m.origin_tick AS rel_tick, f.ppq, n.Offset,
                   n.Duration, a.ordinal AS actuator_ordinal, n.bar, n.beat, n.midiNote,
                   ROW_NUMBER() OVER (PARTITION BY a.movement
                       ORDER BY n.onset_tick, n.midiNote DESC, n.Duration) AS rn
            FROM tNote n
            JOIN tActuator a ON a.ID = n.actuator
            JOIN vMovement v ON v.ID = a.movement
            JOIN tMovement m ON m.ID = a.movement
            JOIN tFile f ON f.ID = m.file
            LEFT JOIN tNoteJunk j ON j.note = n.ID
            WHERE n.bar IS NOT NULL AND j.note IS NULL {and_piece}
        ) {cap} ORDER BY movement, rn
    """
    params = {k: v for k, v in (("piece", piece_id), ("limit", limit)) if v is not None}
    notes: dict = {}
    for movement, rel_tick, ppq, offset, duration, track, bar, beat, midi in conn.execute(sql, params):
        exact = whole_notes(tick=int(rel_tick), ppq=int(ppq))
        assert float(exact) == offset, (
            f"movement {movement}: Offset {offset} is not (onset_tick - origin_tick) / (4 ppq) = {exact}; the quantise "
            f"stamp and the ticks disagree -- rebuild canonical.db (tools/corpus/build_canonical.cmd)")
        notes.setdefault(int(movement), []).append((exact, _stored_fraction(duration), track, bar, beat, midi))
    return notes


def _stored_fraction(value: float) -> Fraction:
    """The exact whole-note value a stored REAL was written from. `canonical_quantise` computes every Duration as a
    Fraction over the file's ticks and stores its float; the rational with denominator at most `_DENOMINATOR_BOUND`
    nearest that float is that Fraction, because two such rationals lie at least 1 / bound^2 apart (5.8e-11), far
    beyond a double's error on any duration. The round trip is asserted, so a value from anywhere else fails loudly."""
    exact = Fraction(value).limit_denominator(_DENOMINATOR_BOUND)
    assert float(exact) == value, (
        f"stored duration {value!r} is no Fraction with denominator <= {_DENOMINATOR_BOUND}; it was not written by "
        f"canonical_quantise from a tick count -- rebuild canonical.db")
    return exact
