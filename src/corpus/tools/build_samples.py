"""Generate per-piece .note (+ .mid) samples from the corpus, grouped by composer.

For every piece: a .note CSV of the notes, preceded by ## comment lines carrying
the metadata (notes, polyphony, inferpitch, infermode, timenum, timeden, tempo,
numinstruments, instruments), and the matching .mid rendered by tools.note_to_midi.
The metadata + notes are read from the LEGACY composer schema (vPiece / tTrack) or,
for a canonical corpus (bach's canonical.db), from vMovement / vNoteStrict via
`sample_read_canonical` -- `build_composer` dispatches on which the DB carries (#0248).
Output layout:

    <samples>/<composer>/<pieceID>_<name>.note
    <samples>/<composer>/<pieceID>_<name>.mid

Two depths, one format:
  * Openings (default): the first --limit notes/piece (128, matching build_baroque's
    extract depth) -> corpus/samples/. Cheap, reliable, enough for opening/gesture grammar.
  * Full pieces (--full, or --limit 0): every note/piece -> samples_full/. For
    on-demand whole-piece analysis (form, development), which openings truncate.
    Pair with --piece <id> to extract ONE piece lazily rather than the whole lot.

Reading a .note is cheap and reliable (unlike a MIDI). For a LEGACY composer DB run
ensure_vpiece first so it has vPiece; a canonical corpus already exposes vMovement.

    PYTHONPATH=. python tools/build_samples.py [--corpus DIR] [--samples DIR] [--db NAME]
                       [--limit 128 | --full] [--piece ID] [composer ...]

    # one piece at full depth, on demand:
    PYTHONPATH=. python tools/build_samples.py --full --piece 5 telemann

BACH IS FROZEN (canonical_corpus_spec.md section 12): bach.db is retired read-only and the
corpus/samples/bach .note files must never be regenerated from it -- this tool refuses the
retired DB. Bach sampling resumes against canonical.db via --db once that corpus lands
(--db overrides the <composer>.db filename while the composer still names the output
subdir; requires exactly one composer, since one DB cannot be several composers'
sources).
"""
import logging
import os
import sqlite3
from pathlib import Path

from corpus.tools import sample_read_canonical
from corpus.tools.note_format import HEADER, META_FIELDS, data_lines, header_lines, safe_stem
from corpus.tools.note_to_midi import convert_note_to_midi

logger = logging.getLogger("build_samples")

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "corpus"))
_SAMPLES = os.path.join(_CORPUS, "samples")             # per-piece openings live under corpus/
_SAMPLES_FULL = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "samples_full"))
_COMPOSERS = ("bach", "telemann", "handel", "scarlatti", "vivaldi")
_LIMIT = 128


def _load_meta(conn: sqlite3.Connection) -> dict:
    conn.row_factory = sqlite3.Row
    cols = "ID, sourceFile, " + ", ".join(META_FIELDS)
    return {row["ID"]: row for row in conn.execute(f"SELECT {cols} FROM vPiece")}


def _load_notes(conn: sqlite3.Connection, limit: int | None, piece_id: int | None) -> dict:
    """Notes per piece as (offset, duration, track, bar, beat, midi), ordered within
    each piece by (rawOffset, -midiNote, rawDuration). limit None = every note (full
    piece); piece_id None = every piece. Named params so nothing is interpolated."""
    where_piece = "WHERE t.piece = :piece" if piece_id is not None else ""
    cap = "" if limit is None else "WHERE rn <= :limit"
    sql = f"""
        SELECT piece, Offset, Duration, track, bar, beat, midiNote FROM (
            SELECT t.piece AS piece, n.Offset, n.Duration, n.track, n.bar, n.beat,
                   n.midiNote, ROW_NUMBER() OVER (
                       PARTITION BY t.piece ORDER BY n.rawOffset, -n.midiNote, n.rawDuration
                   ) AS rn
            FROM tNote n JOIN tTrack t ON n.track = t.ID
            {where_piece}
        ) {cap} ORDER BY piece, rn
    """
    params = {k: v for k, v in (("piece", piece_id), ("limit", limit)) if v is not None}
    notes: dict = {}
    for piece, offset, duration, track, bar, beat, midi in conn.execute(sql, params):
        notes.setdefault(piece, []).append((offset, duration, track, bar, beat, midi))
    return notes


def build_composer(corpus_dir: str, samples_dir: str, composer: str,
                   limit: int | None, piece_id: int | None = None,
                   db: str | None = None) -> int:
    """Write .note + .mid for one composer; return the piece count. limit None =
    full pieces (every note); piece_id set = just that one piece; db overrides the
    `<composer>.db` filename (the composer still names the output subdir)."""
    db_path = os.path.join(corpus_dir, db or f"{composer}.db")
    assert os.path.basename(db_path).lower() != "bach.db", (
        "bach.db is retired read-only provenance and the samples/bach .note files are "
        "FROZEN (canonical_corpus_spec.md section 12) -- never regenerate them from the "
        "retired DB. Bach sampling resumes against canonical.db (--db) once it lands."
    )
    assert os.path.exists(db_path), f"corpus db not found: {db_path}"
    out_dir = os.path.join(samples_dir, composer)
    os.makedirs(out_dir, exist_ok=True)  # overwrite in place (filenames are piece-stable)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    if sample_read_canonical.is_canonical(conn):        # bach now reads canonical.db (#0248)
        meta = sample_read_canonical.load_meta(conn)
        notes_by_piece = sample_read_canonical.load_notes(conn, limit, piece_id)
    else:
        meta = _load_meta(conn)
        notes_by_piece = _load_notes(conn, limit, piece_id)
    conn.close()
    if piece_id is not None:
        assert piece_id in meta, \
            f"--piece {piece_id}: no such piece in {os.path.basename(db_path)} " \
            f"(valid ids 1..{max(meta) if meta else 0})"
        assert piece_id in notes_by_piece, \
            f"--piece {piece_id} ({composer}) has a vPiece row but no notes to sample"
    pieces = 0
    for pid, notes in notes_by_piece.items():
        row = meta.get(pid)
        assert row is not None, f"piece {pid} has notes but no vPiece row"
        note_path = Path(out_dir) / f"{safe_stem(pid, row['sourceFile'])}.note"
        text = "\n".join(header_lines(row) + [HEADER] + data_lines(notes)) + "\n"
        note_path.write_text(text, encoding="utf-8")
        convert_note_to_midi(note_path)
        os.replace(note_path.with_suffix(".midi"), note_path.with_suffix(".mid"))
        pieces += 1
    logger.info("%s: %d piece(s) -> %s", composer, pieces, out_dir)
    return pieces
