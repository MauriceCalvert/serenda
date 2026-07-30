"""Invariant 11 -- FIELD DISCIPLINE: every column of every table, declared and checked.

The ten older invariants are structural: loss, partition, selection, provenance,
agreement, junk budget, determinism. Not one of them looks at a VALUE. A velocity of
999, a midiNote of -5, a negative tick or a duration of zero all certified GREEN --
and a NULL never had to justify itself. That gap is what let a strict view withhold
703,233 durations the corpus itself calls exact without anything noticing.

So each column carries two declarations, as data (A003):

  licence  the predicate under which the column may be NULL. NEVER means it may not
           be, whether or not the schema says NOT NULL -- a column that is nullable
           only because a later pass fills it must still be full in a FINISHED corpus.
  domain   the predicate every non-NULL value must satisfy.

The third check is the one that keeps the other two honest: COVERAGE. The declared
(table, column) set must equal the live schema's exactly. Add a column without
declaring it and certify fails, so "every field is checked" is falsifiable rather than
a claim that quietly decays -- the same trick that caught tSource.segment_stamp
missing from the staleness roster.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.certify_types import Violation

NEVER = None  # the column may not be NULL in a finished corpus


@dataclass(frozen=True)
class FieldRule:
    table: str
    column: str
    licence: str | None   # NULL allowed only where this holds; NEVER = not allowed
    domain: str | None    # every non-NULL value must satisfy this; None = anything


def _r(table: str, column: str, licence: str | None = NEVER,
       domain: str | None = None) -> FieldRule:
    return FieldRule(table=table, column=column, licence=licence, domain=domain)


# A note's bar/beat may be absent only where the metre could not be established --
# which is exactly what metre_reliable records, so the two must agree.
_NO_RELIABLE_METRE = """
NOT EXISTS (SELECT 1 FROM tEncoding e JOIN tTrack t ON t.source = e.source
            WHERE t.ID = x.track AND x.onset_tick >= e.tick_lo
              AND x.onset_tick < e.tick_hi AND e.metre_reliable = 1)
"""
_UNMEASURED = "1 = 1"        # legitimately unknown: catalogue gaps, unmeasurable facts
_TEXT_NONEMPTY = "x.\"{c}\" <> ''"

RULES: tuple[FieldRule, ...] = (
    # ---- tWork: catalogue facts. Some are genuinely unknown; identity never is.
    _r("tWork", "ID", domain="x.ID > 0"),
    _r("tWork", "catalog", domain="x.catalog <> ''"),
    _r("tWork", "catalog_number", domain="x.catalog_number <> ''"),
    _r("tWork", "variant"),
    # A CATALOGUE STUB -- an entry whose row is blank but for its number -- may have no
    # title; BWV 231, 244a and 1071 are the three, and all carry 0 movements. Inventing
    # a title to satisfy the check would be the S10.2 laundering sin. A title missing
    # from a work that DOES carry catalogue data stays a violation, which is the case
    # a blanking bug would produce.
    _r("tWork", "title", domain=("x.title <> '' OR (x.work_key IS NULL "
                                 "AND x.scoring IS NULL AND x.composed IS NULL)")),
    _r("tWork", "work_key", licence=_UNMEASURED),
    _r("tWork", "scoring", licence=_UNMEASURED),
    _r("tWork", "composed", licence=_UNMEASURED),
    _r("tWork", "catalog_row", licence=_UNMEASURED, domain="x.catalog_row > 0"),
    # ---- tDerivation
    _r("tDerivation", "ID", domain="x.ID > 0"),
    _r("tDerivation", "pass", domain="x.pass <> ''"),
    _r("tDerivation", "version", domain="x.version <> ''"),
    _r("tDerivation", "ran_at", domain="x.ran_at <> ''"),
    # ---- tMovement
    _r("tMovement", "ID", domain="x.ID > 0"),
    _r("tMovement", "work", domain="EXISTS (SELECT 1 FROM tWork w WHERE w.ID = x.work)"),
    _r("tMovement", "ordinal", domain="x.ordinal >= 1"),
    _r("tMovement", "title"),
    _r("tMovement", "boundary_authority",
       domain="x.boundary_authority IN ('filename','midi_marker','catalogue','operator')"),
    _r("tMovement", "boundary_confidence",
       domain="x.boundary_confidence >= 0 AND x.boundary_confidence <= 1"),
    _r("tMovement", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    # ---- tSource
    _r("tSource", "ID", domain="x.ID > 0"),
    _r("tSource", "path", domain="x.path <> ''"),
    _r("tSource", "sha256", domain="length(x.sha256) = 64"),
    _r("tSource", "ppq", domain="x.ppq > 0"),
    _r("tSource", "midi_format", domain="x.midi_format IN (0,1,2)"),
    _r("tSource", "imported", domain="x.imported <> ''"),
    # ---- tSegmentReject
    _r("tSegmentReject", "source",
       domain="EXISTS (SELECT 1 FROM tSource s WHERE s.ID = x.source)"),
    _r("tSegmentReject", "kind",
       domain="x.kind IN ('unidentified','unsegmented','empty_windows')"),
    _r("tSegmentReject", "detail", domain="x.detail <> ''"),
    _r("tSegmentReject", "stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.stamp)"),
    # ---- tTrack
    _r("tTrack", "ID", domain="x.ID > 0"),
    _r("tTrack", "source",
       domain="EXISTS (SELECT 1 FROM tSource s WHERE s.ID = x.source)"),
    _r("tTrack", "number", domain="x.number >= 0"),
    _r("tTrack", "name"),                       # '' is legal: a chunk may be unnamed
    _r("tTrack", "junk_reason", licence="1 = 1",  # NULL = the chunk sounds
       domain="x.junk_reason IN ('no_notes','meta_only')"),
    _r("tTrack", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    # ---- tEncoding: the quality vector is filled by phase 5 on EVERY encoding
    _r("tEncoding", "ID", domain="x.ID > 0"),
    _r("tEncoding", "movement",
       domain="EXISTS (SELECT 1 FROM tMovement m WHERE m.ID = x.movement)"),
    _r("tEncoding", "source",
       domain="EXISTS (SELECT 1 FROM tSource s WHERE s.ID = x.source)"),
    _r("tEncoding", "tick_lo", domain="x.tick_lo >= 0 AND x.tick_lo < x.tick_hi"),
    _r("tEncoding", "tick_hi", domain="x.tick_hi > x.tick_lo"),
    _r("tEncoding", "tracks", domain="x.tracks >= 1"),
    # 16 is the MIDI channel space; a movement cannot sound on more distinct channels
    # than exist, and one that sounds at all uses at least one.
    _r("tEncoding", "channels", domain="x.channels >= 1 AND x.channels <= 16"),
    _r("tEncoding", "notes", domain="x.notes >= 1"),
    _r("tEncoding", "junk_notes",
       domain="x.junk_notes >= 0 AND x.junk_notes <= x.notes"),
    _r("tEncoding", "is_junk", domain="x.is_junk IN (0,1)"),
    _r("tEncoding", "onsets_displaced",
       domain="x.onsets_displaced >= 0 AND x.onsets_displaced <= x.notes"),
    _r("tEncoding", "duration_doubt",
       domain="x.duration_doubt >= 0 AND x.duration_doubt <= x.notes"),
    _r("tEncoding", "grid_class", domain="x.grid_class IN ('coarse','fine','flagged')"),
    _r("tEncoding", "gate_constant",
       licence="1 = 1",                        # NULL = no consecutive pair to measure
       domain="x.gate_constant >= -1"),
    _r("tEncoding", "tempo_events", domain="x.tempo_events >= 0"),
    _r("tEncoding", "onset_dispersion", domain="x.onset_dispersion >= 0"),
    _r("tEncoding", "metre_reliable", domain="x.metre_reliable IN (0,1)"),
    _r("tEncoding", "nonbinary_durations",
       domain="x.nonbinary_durations >= 0 AND x.nonbinary_durations <= x.notes"),
    _r("tEncoding", "quality_stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.quality_stamp)"),
    _r("tEncoding", "is_canonical", domain="x.is_canonical IN (0,1)"),
    _r("tEncoding", "canonical_reason", licence="x.is_canonical = 0",
       domain="x.canonical_reason <> ''"),
    _r("tEncoding", "canonical_stamp", licence="x.is_canonical = 0",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.canonical_stamp)"),
    # ---- tNote
    _r("tNote", "ID", domain="x.ID > 0"),
    _r("tNote", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tNote", "midiNote", domain="x.midiNote BETWEEN 0 AND 127"),
    _r("tNote", "channel", domain="x.channel BETWEEN 0 AND 15"),
    _r("tNote", "velocity", domain="x.velocity BETWEEN 1 AND 127"),
    _r("tNote", "onset_tick", domain="x.onset_tick >= 0"),
    _r("tNote", "release_tick", domain="x.release_tick >= x.onset_tick"),
    _r("tNote", "rawOffset", domain="x.rawOffset >= 0"),
    _r("tNote", "Offset", domain="x.Offset >= 0"),
    _r("tNote", "Duration", domain="x.Duration > 0"),
    _r("tNote", "bar", licence=_NO_RELIABLE_METRE, domain="x.bar >= 1"),
    _r("tNote", "beat", licence=_NO_RELIABLE_METRE, domain="x.beat >= 1"),
    _r("tNote", "durationDoubt", domain="x.durationDoubt IN (0,1)"),
    _r("tNote", "derivation",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.derivation)"),
    _r("tNote", "quantise_stamp",
       domain="EXISTS (SELECT 1 FROM tDerivation d WHERE d.ID = x.quantise_stamp)"),
    # ---- the sparse note relations
    _r("tNoteJunk", "note",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note)"),
    _r("tNoteJunk", "reason",
       domain="x.reason IN ('zero_duration','percussion','out_of_range')"),
    _r("tNoteReleaseDoubt", "note",
       domain="EXISTS (SELECT 1 FROM tNote n WHERE n.ID = x.note)"),
    _r("tNoteReleaseDoubt", "doubt",
       domain="x.doubt IN ('overlap_truncated','hanging')"),
    # ---- per-chunk event streams
    _r("tTimeSignature", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tTimeSignature", "seq", domain="x.seq >= 0"),
    _r("tTimeSignature", "at_tick", domain="x.at_tick >= 0"),
    _r("tTimeSignature", "num", domain="x.num >= 1"),
    _r("tTimeSignature", "den", domain="x.den >= 1"),
    _r("tTempo", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tTempo", "seq", domain="x.seq >= 0"),
    _r("tTempo", "at_tick", domain="x.at_tick >= 0"),
    _r("tTempo", "usec_per_quarter", domain="x.usec_per_quarter > 0"),
    _r("tKeySignature", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tKeySignature", "seq", domain="x.seq >= 0"),
    _r("tKeySignature", "at_tick", domain="x.at_tick >= 0"),
    _r("tKeySignature", "key", domain="x.key <> ''"),
    _r("tEvent", "track",
       domain="EXISTS (SELECT 1 FROM tTrack t WHERE t.ID = x.track)"),
    _r("tEvent", "seq", domain="x.seq >= 0"),
    _r("tEvent", "at_tick", domain="x.at_tick >= 0"),
    _r("tEvent", "kind", domain="x.kind <> ''"),
    _r("tEvent", "channel", licence="1 = 1", domain="x.channel BETWEEN 0 AND 15"),
    _r("tEvent", "num", licence="1 = 1"),
    _r("tEvent", "num2", licence="1 = 1"),
    _r("tEvent", "text", licence="1 = 1"),
)


def check_fields(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    found = list(_check_coverage(conn))
    for rule in RULES:
        found += _check_rule(conn, rule=rule)
    licensed = sum(1 for r in RULES if r.licence is not NEVER)
    stubs = int(conn.execute(
        "SELECT COUNT(*) FROM tWork WHERE title = ''").fetchone()[0])
    return found, [f"field rules: {len(RULES)} columns declared, "
                   f"{len(RULES) - licensed} must never be NULL, "
                   f"{licensed} NULL-licensed",
                   f"untitled catalogue stubs (legal, S10.2): {stubs}"]


def _check_coverage(conn: sqlite3.Connection) -> list[Violation]:
    """The declared column set must BE the schema's -- no additions, no removals."""
    live: set[tuple[str, str]] = {
        (str(t[0]), str(c[1]))
        for t in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        for c in conn.execute(f"PRAGMA table_info({t[0]})").fetchall()}
    declared = {(r.table, r.column) for r in RULES}
    found = [Violation(invariant=11, subject=f"{t}.{c}", message=(
        "exists in the schema but has no field rule -- every column must declare "
        "when it may be NULL and what values it admits, or 'every field is checked' "
        "is false the moment a column is added"))
        for t, c in sorted(live - declared)]
    found += [Violation(invariant=11, subject=f"{t}.{c}", message=(
        "has a field rule but no longer exists in the schema -- the rule table has "
        "drifted from the DDL"))
        for t, c in sorted(declared - live)]
    return found


def _check_rule(conn: sqlite3.Connection, *, rule: FieldRule) -> list[Violation]:
    found: list[Violation] = []
    subject = f"{rule.table}.{rule.column}"
    quoted = f'x."{rule.column}"'
    if rule.licence is NEVER:
        bad = _count(conn, rule.table, f"{quoted} IS NULL")
        if bad:
            found.append(Violation(invariant=11, subject=subject, message=(
                f"is NULL on {bad} row(s) but is declared NEVER-NULL: a finished "
                f"corpus fills it, so a NULL here is an unwritten value, not an "
                f"absent fact")))
    else:
        bad = _count(conn, rule.table, f"{quoted} IS NULL AND NOT ({rule.licence})")
        if bad:
            found.append(Violation(invariant=11, subject=subject, message=(
                f"is NULL on {bad} row(s) that its licence does not cover -- a NULL "
                f"must be an absent FACT with a stated reason, never a gap")))
    if rule.domain is not None:
        bad = _count(conn, rule.table,
                     f"{quoted} IS NOT NULL AND NOT ({rule.domain})")
        if bad:
            found.append(Violation(invariant=11, subject=subject, message=(
                f"holds {bad} value(s) outside its declared domain: {rule.domain}")))
    return found


def _count(conn: sqlite3.Connection, table: str, predicate: str) -> int:
    return int(conn.execute(
        f"SELECT COUNT(*) FROM {table} x WHERE {predicate}").fetchone()[0])
