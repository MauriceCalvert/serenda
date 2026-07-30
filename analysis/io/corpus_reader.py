"""The one analysis-grade corpus reader (analysis_harness.md move A).

Reads a piece's header + note stream from a composer DB the way the committed
`.note` serialisation is built: notes from `tNote` joined through `tTrack`, emitting
the QUANTISED `Offset`/`Duration` values, ordered by the `(rawOffset, -midiNote,
rawDuration)` tuple; header from the `vPiece` view, keyed by the lowercase `.note`
convention. This mirrors `gestures/tools/build_samples.py:_load_notes/_load_meta`
(the source-of-truth convention); the SQL is duplicated deliberately -- converging
`build_samples` onto this reader is DRY debt tracked in workflow/todo.md. Do NOT let
the ORDER BY diverge, or reader output stops matching the `.note`.
"""
from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass

_PITCHES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
# vPiece header columns -> lowercase .note keys (build_samples._META_FIELDS).
_META_FIELDS = ("Notes", "Polyphony", "InferPitch", "InferMode", "TimeNum",
                "TimeDen", "Tempo", "Tracks", "NumInstruments", "Instruments")
_DUR_NAMES = {1.0: "whole", 0.5: "half", 0.25: "quarter", 0.125: "8th",
              0.0625: "16th", 0.03125: "32nd", 0.375: "d-quarter",
              0.1875: "d-8th", 0.75: "d-half", 0.09375: "dd-8th"}
# Notes ordered by (rawOffset, -midiNote, rawDuration); VALUES are quantised Offset/
# Duration. Mirrors build_samples._load_notes -- see module docstring.
_NOTE_SQL = """
    SELECT Offset, Duration, track, bar, beat, midiNote FROM (
        SELECT n.Offset, n.Duration, n.track, n.bar, n.beat, n.midiNote,
               ROW_NUMBER() OVER (PARTITION BY t.piece
                   ORDER BY n.rawOffset, -n.midiNote, n.rawDuration) AS rn
        FROM tNote n JOIN tTrack t ON n.track = t.ID
        WHERE t.piece = :piece
    ) {cap} ORDER BY rn
"""


def pitch_name(midi: int) -> str:
    """Scientific pitch spelling, sharp-default (CLAUDE.md "Musical notation": the
    INTERNAL default is sharp; enharmonic respelling is an engraving decision). Public
    because every digest that prints a pitch needs it -- duplicating the table would
    be the A007 violation."""
    return f"{_PITCHES[midi % 12]}{midi // 12 - 1}"


@dataclass(frozen=True)  # L022-exempt: analysis row, built once, never field-mutated
class Row:
    offset: float    # quantised Offset (whole notes) -- the value the .note stores
    midi: int
    duration: float  # quantised Duration (whole notes)
    track: str
    bar: int
    beat: float
    pitch: str


@dataclass(frozen=True)
class Piece:
    piece_id: int
    header: dict[str, str]   # lowercase .note keys: sourcefile, notes, inferpitch, ...
    rows: list[Row]


def open_ro(db_path: str) -> sqlite3.Connection:
    """Open a corpus DB read-only; fail loudly if absent."""
    assert os.path.isfile(db_path), (
        f"corpus DB not found: {db_path!r}. The DBs are gitignored (main-checkout "
        f"only); from a worktree point at the main checkout's gestures/corpus."
    )
    return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)


def assert_pieces_present(conn: sqlite3.Connection, piece_ids: list[int],
                          *, db_label: str, source: str) -> None:
    """Every id must have a vPiece row in `conn`; name the absent ones if not.

    Guards the join between an id-carrying artefact (a discovery JSON, a work-set's
    explicit id list) and a corpus DB. Piece ids are PORTABLE between bach.db and
    bach_clean.db -- the clean build copies then deletes, so a survivor keeps its row
    id and the pieces it added take ids past the source's maximum (measured 2026-07-28:
    877 shared ids, 877 identical sourceFile, 0 mismatches). An id therefore either
    means the same piece or is ABSENT; it never silently means a different one.

    So the only cross-corpus failure left is absence, and this is where it must be
    caught. Without it `total_bars` reports the first missing piece as 'missing/bad
    metre', which is a lie -- the metre is fine, the piece is not in this corpus.
    """
    assert piece_ids, (
        f"{source}: no piece ids to look up in {db_label}. An empty join analyses "
        f"nothing while reporting success; check the artefact selected any pieces."
    )
    have = {int(r[0]) for r in conn.execute("SELECT ID FROM vPiece")}
    missing = sorted(set(piece_ids) - have)
    named = 12                      # enough to recognise the set, short enough to read
    shown = ", ".join(str(m) for m in missing[:named])
    more = "" if len(missing) <= named else f", ... and {len(missing) - named} more"
    assert not missing, (
        f"{source}: {len(missing)} of {len(set(piece_ids))} pieces are not in "
        f"{db_label}: {shown}{more}. These corpora differ in MEMBERSHIP, not in "
        f"numbering -- an id absent here was filtered out of this corpus, so the "
        f"artefact covers pieces it does not contain. Re-derive the artefact against "
        f"{db_label}, or drop the absent pieces deliberately. Do NOT rename a DB to "
        f"satisfy the lookup (#0200)."
    )


def load_piece(conn: sqlite3.Connection, piece_id: int,
               *, limit: int | None = None) -> Piece:
    """A piece's header (vPiece) + note rows (tNote/tTrack). `limit` caps to an
    opening window of that many notes, applied AFTER ordering; None = whole piece."""
    cap = "" if limit is None else "WHERE rn <= :limit"
    params: dict[str, int] = {"piece": piece_id}
    if limit is not None:
        params["limit"] = limit
    conn.row_factory = None
    rows = [Row(offset=o, midi=m, duration=d, track=str(tr), bar=b, beat=be,
                pitch=pitch_name(m))
            for o, d, tr, b, be, m in conn.execute(_NOTE_SQL.format(cap=cap), params)]
    assert rows, (f"piece {piece_id}: no notes (bad id, or a vPiece row whose "
                  f"tNote/tTrack rows are missing)")
    return Piece(piece_id=piece_id, header=_read_header(conn, piece_id), rows=rows)


def _read_header(conn: sqlite3.Connection, piece_id: int) -> dict[str, str]:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    cols = "sourceFile, " + ", ".join(_META_FIELDS)
    row = cur.execute(f"SELECT {cols} FROM vPiece WHERE ID = :p",
                      {"p": piece_id}).fetchone()
    assert row is not None, f"piece {piece_id}: no vPiece row"
    header = {"sourcefile": str(row["sourceFile"])}
    header.update({f.lower(): str(row[f]) for f in _META_FIELDS})
    return header


def voices(rows: list[Row]) -> dict[str, list[Row]]:
    """Group rows by track (= voice/hand); each voice sorted by (offset, -midi)."""
    out: dict[str, list[Row]] = {}
    for r in rows:
        out.setdefault(r.track, []).append(r)
    for v in out.values():
        v.sort(key=lambda r: (r.offset, -r.midi))
    return out


def dur_name(d: float) -> str:
    """Nearest note-value name for a whole-note duration, else the raw number."""
    best = min(_DUR_NAMES, key=lambda k: abs(k - d))
    return _DUR_NAMES[best] if abs(best - d) < 1e-4 else f"{d:.4f}"


def note_text(piece: Piece) -> str:
    """Serialise a Piece to the `.note` text format (header + CSV) -- the opening/gesture
    digest the analysis workflows read. Mirrors build_samples' serialisation (DRY debt,
    workflow/todo.md): a piece's opening dumped from the DB, never from samples/."""
    lines = [f"## sourceFile {piece.header.get('sourcefile', '')}"]
    lines += [f"## {f.lower()} {piece.header.get(f.lower(), '')}" for f in _META_FIELDS]
    lines.append("offset,midi,duration,track,length,bar,beat,pitch,lyric")
    lines += [f"{r.offset:g},{r.midi},{r.duration:g},{r.track},,{r.bar},{r.beat:g},{r.pitch},"
              for r in piece.rows]
    return "\n".join(lines) + "\n"
