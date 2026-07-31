"""Invariant 13 -- DECORATION COHERENCE: the Tier-1 layer agrees with the notes beneath it.

Decoration (phase 8) writes nine tables that no invariant looked at. Certify is the build's
mandatory final gate, so until this existed the gate green-lit 2.1M rows it had never read:
a re-keying bug, a half-run pass or a withheld layer served as a value would all have
certified GREEN. Invariant 11 declares each column's domain; this invariant checks the
things a column cannot state about itself -- that the row is anchored to a live note, that
the pass covered everything, that a withholding is uniform, and that the flag agrees with
the data it was derived from.

The layer is SEPARATELY INVOCABLE by design, so three states are distinguished and only
one of them is legal-and-silent:

  * ABSENT (no decoration table) -- reported, not failed. A canonical DB before phase 8 is
    a real state, and `build_canonical.cmd` is fail-fast, so the chain cannot reach certify
    with the pass skipped.
  * PARTIAL (some tables) -- a violation. Half a layer reads downstream as "this movement
    has none of those" rather than "the pass did not finish".
  * PRESENT -- every check below runs.

`mel_doubt` is RECOUNTED here rather than merely range-checked. The whole doubt-forcing
architecture (the strict view, `decorate_read`'s missing default) rests on that one flag
being right, and a domain check on a boolean proves nothing (E007). The recount recomputes
it from the GIVEN rows -- onset order and `durationDoubt` -- and compares. A gate that reads a
stored verdict back to itself is not a gate.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import Violation
from corpus.tools.canonical.decorate_key import parse_key
from corpus.tools.canonical.decorate_schema import DECO_TABLES, present_tables

INVARIANT = 13

# Every movement MUST appear in these: it has notes, so it has a sonority, a stream, a
# duration and a metric row. The rest are legitimately empty for some movements -- a
# monophonic movement has no stream PAIR to measure, and a stream of under four notes
# fills no figure window -- so their absence is a fact, not a gap.
_PER_MOVEMENT: tuple[str, ...] = ("tNoteDeco", "tSlice", "tStreamSpan", "tMovementMetric",
                                  "tDurHist")
_SPARSE: tuple[str, ...] = ("tVertical", "tMotion", "tFigureShape", "tSequenceCand")
# Classifying every table is the falsifiability guard: a table added to the layer without
# being declared here would otherwise escape the coverage check silently. Asserted at
# import so the roster cannot drift, and mirrored by a test over DECO_TABLES.
assert set(_PER_MOVEMENT) | set(_SPARSE) == set(DECO_TABLES), (
    f"the decoration coverage roster has drifted from the schema: "
    f"{sorted(set(DECO_TABLES) ^ (set(_PER_MOVEMENT) | set(_SPARSE)))} is classified in "
    f"one place and not the other. Every decoration table must be declared either "
    f"per-movement (must cover every movement) or sparse (may be empty for some).")

DECORATE_PASS = "decorate"
# Every decoration table names the movement it describes and the pass that made it.
_REQUIRED_COLUMNS: tuple[str, ...] = ("movement", "derivation")

# The sounding notes of every preferred movement -- the population decoration must cover
# exactly. Junk notes are excluded (they should not sound, so there is nothing to decorate).
# The membership test is the foreign key `tNote.actuator -> tActuator.movement` (E3), not
# the half-open tick window every consumer used to reimplement; `preferred` replaces
# `tEncoding.is_canonical` (E14). Written as a JOIN CHAIN rather than a correlated
# subquery: every step rides an index (iNote_actuator, iActuator_movement, then primary
# keys), whereas the same predicate as NOT EXISTS over a derived table re-materialises 3M
# rows.
_SOUNDING_JOIN = """
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    JOIN tMovement m ON m.ID = a.movement
    LEFT JOIN tNoteJunk j ON j.note = n.ID
"""
_SOUNDING_WHERE = "WHERE m.preferred = 1 AND j.note IS NULL"
_SOUNDING_STREAMS = ("SELECT DISTINCT a.movement, n.actuator "
                     + _SOUNDING_JOIN + _SOUNDING_WHERE)


def check_decoration(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    """Invariant 13 over whatever decoration layer this DB carries."""
    present = present_tables(conn)
    if not present:
        return [], ["decoration layer: ABSENT -- phase 8 has not run over this DB, so "
                    "nothing of Tier 1 is stored and invariant 13 checked nothing"]
    missing = sorted(set(DECO_TABLES) - present)
    if missing:
        return [Violation(invariant=INVARIANT, subject="decoration layer", message=(
            f"is PARTIAL: {len(present)} of {len(DECO_TABLES)} tables exist, missing "
            f"{missing}. Half a layer reads downstream as an absence of facts rather "
            f"than an unfinished pass -- re-run canonical_decorate over this DB"))], [
            f"decoration layer: PARTIAL, {sorted(present)} present"]
    found = _check_key_columns(conn)
    found += _check_note_anchoring(conn)
    found += _check_movement_coverage(conn)
    found += _check_stream_roster(conn)
    found += _check_metric_withholding(conn)
    found += _check_degree_withholding(conn)
    found += _check_melodic_fields(conn)
    found += _check_derivation(conn)
    return found, _reports(conn)


def _check_key_columns(conn: sqlite3.Connection) -> list[Violation]:
    """Every decoration table names its movement and its pass."""
    found = []
    for table in DECO_TABLES:
        columns = {str(row[1]) for row in conn.execute(f"PRAGMA table_info({table})")}
        absent = [c for c in _REQUIRED_COLUMNS if c not in columns]
        if absent:
            found.append(Violation(invariant=INVARIANT, subject=table, message=(
                f"has no {absent} column(s). A decoration row that cannot name its "
                f"movement is unaddressable, and one that cannot name its pass is a "
                f"judgement with no provenance (spec principle 3)")))
    return found


def _check_note_anchoring(conn: sqlite3.Connection) -> list[Violation]:
    """Every decorated note is a live, sounding note, and names the actuator and movement
    the corpus gives it.

    ONE CLAUSE RETIRED, and it is worth saying which. "This note is not in the movement the
    decoration claims" used to be the failure that mattered -- a stale note_id still
    RESOLVED after a re-cut, it merely pointed into another window. Under E3 a note reaches
    its movement by the single foreign key `tNote.actuator -> tActuator.movement`, so the
    question is unaskable and checking it would read as coverage of nothing.

    What replaces it is NOT the same check renamed. `tNoteDeco` carries `movement` as a
    deliberate denormalisation (decorate_schema), so a decoration row has two paths to a
    movement -- its own column and its actuator's. That second path is exactly what the
    entity model exists to remove, so where it survives for the index it is GATED here
    rather than trusted."""
    checks = (
        ("decorates {n} JUNK note(s) -- a note marked as one that should not sound has no "
         "melodic or metric fact to state",
         "SELECT COUNT(*) FROM tNoteDeco d JOIN tNoteJunk j ON j.note = d.note_id"),
        ("names an actuator on {n} row(s) that is not the note's own -- the read unit is "
         "GIVEN, so a disagreement means the re-keying is wrong and every per-line fact "
         "above it is measured on the wrong line",
         "SELECT COUNT(*) FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id "
         "WHERE d.actuator <> n.actuator"),
        ("states a movement on {n} row(s) that is not its actuator's -- `movement` is a "
         "denormalisation kept for the per-movement index, so the two paths to a movement "
         "must agree or the layer can be read two ways",
         "SELECT COUNT(*) FROM tNoteDeco d JOIN tActuator a ON a.ID = d.actuator "
         "WHERE d.movement <> a.movement"),
    )
    return [Violation(invariant=INVARIANT, subject="tNoteDeco",
                      message=message.format(n=count))
            for message, sql in checks if (count := _scalar(conn, sql))]


def _check_movement_coverage(conn: sqlite3.Connection) -> list[Violation]:
    """The pass covered every canonical movement and every sounding note, and invented
    nothing: no decoration row names a movement that has no canonical encoding."""
    movements = {int(m) for (m,) in conn.execute("SELECT ID FROM vMovement")}
    found: list[Violation] = []
    for table in DECO_TABLES:
        used = {int(m) for (m,) in conn.execute(f"SELECT DISTINCT movement FROM {table}")}
        stray = sorted(used - movements)
        if stray:
            found.append(Violation(invariant=INVARIANT, subject=table, message=(
                f"has rows for {len(stray)} movement(s) with no canonical encoding "
                f"(first: {stray[0]}) -- decoration describes the canonical reading, so "
                f"there is nothing beneath these rows to describe")))
        if table not in _PER_MOVEMENT:
            continue
        gaps = sorted(movements - used)
        if gaps:
            found.append(Violation(invariant=INVARIANT, subject=table, message=(
                f"is empty for {len(gaps)} of {len(movements)} canonical movement(s) "
                f"(first: {gaps[0]}). Every movement has notes, so it has this fact; an "
                f"empty table reads as 'none' rather than 'not decorated'")))
    undecorated = _scalar(conn, "SELECT COUNT(*) " + _SOUNDING_JOIN
                          + "LEFT JOIN tNoteDeco d ON d.note_id = n.ID "
                          + _SOUNDING_WHERE + " AND d.note_id IS NULL")
    if undecorated:
        found.append(Violation(invariant=INVARIANT, subject="tNoteDeco", message=(
            f"leaves {undecorated} sounding note(s) of a canonical encoding undecorated. "
            f"A partial pass is indistinguishable downstream from a corpus whose notes "
            f"carry no melodic facts")))
    return found


def _check_stream_roster(conn: sqlite3.Connection) -> list[Violation]:
    """The per-stream tables describe exactly the streams that sound.

    Checked against the NOTES rather than against `tNoteDeco`, so a re-keying bug cannot
    agree with itself: two derived rosters match whenever both are wrong the same way. The
    roster is a few thousand pairs, so it is read once and compared as a set -- one scan of
    the notes for both tables and both directions."""
    sounding = {(int(m), int(s)) for m, s in conn.execute(_SOUNDING_STREAMS)}
    found = []
    for table in ("tStreamSpan", "tDurHist"):
        stored = {(int(m), int(s)) for m, s in conn.execute(
            f"SELECT DISTINCT movement, actuator FROM {table}")}
        gaps, strays = sorted(sounding - stored), sorted(stored - sounding)
        if gaps:
            found.append(Violation(invariant=INVARIANT, subject=table, message=(
                f"has no row for {len(gaps)} sounding (movement, stream) pair(s) (first: "
                f"{gaps[0]}) -- a stream that sounds has an ambitus and a note-value "
                f"distribution")))
        if strays:
            found.append(Violation(invariant=INVARIANT, subject=table, message=(
                f"has {len(strays)} row(s) for a (movement, stream) pair that does not "
                f"sound (first: {strays[0]}) -- the stream label was invented, not read")))
    return found


def _check_metric_withholding(conn: sqlite3.Connection) -> list[Violation]:
    """The metric layer is withheld EXACTLY where the corpus refused a metre.

    `beat` is NULL for all of a source's notes when its metre map is unusable (phase 4), and
    the decorator withholds `beat_strength`/`on_beat` from precisely those notes. Serving a
    weight for a note whose bar position the corpus declines to state would be an invented
    metre -- the S0 sin this corpus exists to retire -- and withholding one where the beat
    IS known silently drops a Tier-1 fact."""
    checks = (
        ("holds {n} row(s) where beat_strength and the note's own beat disagree about "
         "being known: the weight is withheld exactly when the corpus refused the metre, "
         "so one present without the other is either an invented metre or a lost fact",
         "SELECT COUNT(*) FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id "
         "WHERE (n.beat IS NULL) <> (d.beat_strength IS NULL)"),
        ("holds {n} row(s) where on_beat and beat_strength disagree about being known -- "
         "they are one withheld layer and go together",
         "SELECT COUNT(*) FROM tNoteDeco "
         "WHERE (on_beat IS NULL) <> (beat_strength IS NULL)"),
    )
    found = [Violation(invariant=INVARIANT, subject="tNoteDeco",
                       message=message.format(n=count))
             for message, sql in checks if (count := _scalar(conn, sql))]
    mixed = _scalar(conn, (
        "SELECT COUNT(*) FROM (SELECT movement FROM tNoteDeco GROUP BY movement "
        "HAVING COUNT(beat_strength) NOT IN (0, COUNT(*)))"))
    if mixed:
        found.append(Violation(invariant=INVARIANT, subject="tNoteDeco", message=(
            f"metric-decorates {mixed} movement(s) only in part. A metre is refused for a "
            f"whole source, so the layer is present for all of a movement's notes or none "
            f"of them -- a mixture means the withholding rule was applied per note")))
    span = _scalar(conn, (
        "SELECT COUNT(*) FROM tMovementMetric m WHERE (m.span_bars IS NULL) <> NOT EXISTS "
        "(SELECT 1 FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id "
        "WHERE d.movement = m.movement AND n.bar IS NOT NULL)"))
    if span:
        found.append(Violation(invariant=INVARIANT, subject="tMovementMetric", message=(
            f"holds {span} row(s) whose span_bars disagrees with whether its movement has "
            f"any barred note -- span_bars is withheld when the metre is refused, never "
            f"guessed from a note count")))
    return found


def _check_degree_withholding(conn: sqlite3.Connection) -> list[Violation]:
    """The degree layer is withheld EXACTLY where the catalogue states no clean key.

    The reason is read back through the pass's own predicate (`parse_key` over
    `tWork.work_key`): what is being verified is not the parse but that the withholding
    honoured it. A guessed tonic mislabels every degree in the movement, and a degree layer
    silently present on a keyless work is exactly what that looks like."""
    keyed = {int(m): parse_key(k) is not None for m, k in conn.execute(
        "SELECT m.ID, w.work_key FROM vMovement m JOIN tWork w ON w.ID = m.work")}
    found: list[Violation] = []
    for movement, notes, degrees, inflections in conn.execute(
            "SELECT movement, COUNT(*), COUNT(degree), COUNT(inflection) "
            "FROM tNoteDeco GROUP BY movement ORDER BY movement"):
        expected = int(notes) if keyed.get(int(movement)) else 0
        if int(degrees) != expected:
            found.append(Violation(invariant=INVARIANT, subject=f"movement {movement}",
                                   message=(
                f"carries {degrees} of {notes} degrees but its catalogue key admits "
                f"{expected}: the degree layer is stated for a movement whose work names "
                f"one clean major/minor key and withheld for every other, never partly")))
        if int(inflections) != int(degrees):
            found.append(Violation(invariant=INVARIANT, subject=f"movement {movement}",
                                   message=(
                f"carries {degrees} degrees but {inflections} inflections -- a degree and "
                f"its chromatic inflection are one fact and are withheld together")))
    return found


# `mel_interval` is the interval to the next note IN THE STREAM, so it is absent exactly on
# a stream's last note; `mel_doubt` marks a successor that is not a melodic one -- a chord
# partner (same onset, so the interval is harmonic) or an overrun gate (durationDoubt = 1,
# so the two sound together). Both are recomputed here from the given onset order.
# rk/n_at rank a note within its onset group, so `rk < n_at` IS "the next note in this
# stream shares my onset", tie-proof; srk/s_at do the same within the whole stream.
_MELODIC = """
    WITH s AS (
        SELECT d.mel_doubt AS md, d.mel_interval AS mi, d.leap_or_step AS ls,
               d.contour AS ct, n.durationDoubt AS dd,
               ROW_NUMBER() OVER (PARTITION BY d.movement, d.actuator, n.rawOffset
                                  ORDER BY n.midiNote) AS rk,
               COUNT(*)     OVER (PARTITION BY d.movement, d.actuator, n.rawOffset) AS n_at,
               ROW_NUMBER() OVER (PARTITION BY d.movement, d.actuator
                                  ORDER BY n.rawOffset, n.midiNote) AS srk,
               COUNT(*)     OVER (PARTITION BY d.movement, d.actuator) AS s_at
        FROM tNoteDeco d JOIN tNote n ON n.ID = d.note_id)
    SELECT COUNT(*) FILTER (WHERE md <> (CASE WHEN srk = s_at THEN 0
                                             WHEN dd = 1 OR rk < n_at THEN 1 ELSE 0 END)),
           COUNT(*) FILTER (WHERE (mi IS NULL) <> (srk = s_at)),
           COUNT(*) FILTER (WHERE (mi IS NULL) <> (ls IS NULL)
                               OR (mi IS NULL) <> (ct IS NULL))
    FROM s
"""


def _check_melodic_fields(conn: sqlite3.Connection) -> list[Violation]:
    """`mel_doubt` recounted from the onset order, and the melodic fields withheld exactly
    at line ends."""
    doubt, absent, together = conn.execute(_MELODIC).fetchone()
    messages = (
        (doubt, "stores mel_doubt on {n} row(s) that disagrees with the notes it was "
                "derived from. The flag IS the doubt-forcing architecture -- the strict "
                "view and decorate_read's missing default both branch on it -- so a wrong "
                "one serves a harmonic or overlapped interval as a plain melodic step"),
        (absent, "withholds mel_interval on {n} row(s) that is not its stream's last note, "
                 "or states one on a note that is. The interval is to the next note in the "
                 "stream, so its absence means exactly 'there is no next note'"),
        (together, "splits the three melodic fields on {n} row(s): mel_interval, "
                   "leap_or_step and contour are one derivation of one interval and are "
                   "present or absent together"),
    )
    return [Violation(invariant=INVARIANT, subject="tNoteDeco",
                      message=message.format(n=int(count)))
            for count, message in messages if count]


def _check_derivation(conn: sqlite3.Connection) -> list[Violation]:
    """One decoration run stamps the whole layer.

    `rebuild` drops and repopulates every table under a single freshly minted derivation, so
    two ids in the layer cannot come from a completed run -- they mean rows survived from an
    earlier one, and a survivor is a fact derived under a pass version that no longer
    describes the code that reads it."""
    stamps = _stamps(conn)
    if not stamps:
        return []
    if len(stamps) > 1:
        return [Violation(invariant=INVARIANT, subject="decoration layer", message=(
            f"carries {len(stamps)} derivation stamps {sorted(stamps)}, not one. The pass "
            f"rebuilds the whole layer under a single stamp, so a second id means rows "
            f"survived an earlier run and no longer describe the same derivation"))]
    stamp = stamps.pop()
    row = conn.execute("SELECT pass, version, ran_at FROM tDerivation WHERE ID = ?",
                       (stamp,)).fetchone()
    if row is None or str(row[0]) != DECORATE_PASS:
        named = "no tDerivation row" if row is None else f"pass {row[0]!r}"
        return [Violation(invariant=INVARIANT, subject="decoration layer", message=(
            f"is stamped by {named}, not {DECORATE_PASS!r}. The stamp names the pass that "
            f"made the judgement; another pass's stamp means these rows have no recorded "
            f"provenance"))]
    return []


def _stamps(conn: sqlite3.Connection) -> set[int]:
    return {int(d) for table in DECO_TABLES
            for (d,) in conn.execute(f"SELECT DISTINCT derivation FROM {table}")}


def _reports(conn: sqlite3.Connection) -> list[str]:
    """The legal states of a present layer, made visible (S11 gates the report too)."""
    stamps = _stamps(conn)
    stamp = conn.execute(
        "SELECT pass, version, ran_at FROM tDerivation WHERE ID = ?",
        (min(stamps),)).fetchone() if stamps else None
    counts = ", ".join(f"{t}={_scalar(conn, f'SELECT COUNT(*) FROM {t}')}"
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


def _scalar(conn: sqlite3.Connection, sql: str) -> int:
    return int(conn.execute(sql).fetchone()[0])
