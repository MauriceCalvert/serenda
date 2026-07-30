"""Generate per-piece .note (+ .mid) samples from the corpus, grouped by composer.

For every piece: a .note CSV of the notes, preceded by ## comment lines carrying
the metadata read from vPiece (notes, polyphony, inferpitch, infermode, timenum,
timeden, tempo, numinstruments, instruments), and the matching .mid rendered by
tools.note_to_midi. Output layout:

    <samples>/<composer>/<pieceID>_<name>.note
    <samples>/<composer>/<pieceID>_<name>.mid

Two depths, one format:
  * Openings (default): the first --limit notes/piece (128, matching build_baroque's
    extract depth) -> samples/. Cheap, reliable, enough for opening/gesture grammar.
  * Full pieces (--full, or --limit 0): every note/piece -> samples_full/. For
    on-demand whole-piece analysis (form, development), which openings truncate.
    Pair with --piece <id> to extract ONE piece lazily rather than the whole lot.

Reading a .note is cheap and reliable (unlike a MIDI). Run ensure_vpiece first so
every DB has vPiece.

    PYTHONPATH=. python tools/build_samples.py [--corpus DIR] [--samples DIR] [--db NAME]
                       [--limit 128 | --full] [--piece ID] [composer ...]

    # one piece at full depth, on demand:
    PYTHONPATH=. python tools/build_samples.py --full --piece 5 telemann

BACH IS FROZEN (canonical_corpus_spec.md section 12): bach.db is retired read-only and the
samples/bach .note files must never be regenerated from it -- this tool refuses the
retired DB. Bach sampling resumes against canonical.db via --db once that corpus lands
(--db overrides the <composer>.db filename while the composer still names the output
subdir; requires exactly one composer, since one DB cannot be several composers'
sources).
"""
import argparse
import logging
import os
import sqlite3
from pathlib import Path

from corpus.tools.note_format import HEADER, META_FIELDS, data_lines, header_lines, safe_stem
from corpus.tools.note_to_midi import convert_note_to_midi

logger = logging.getLogger("build_samples")

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "corpus"))
_SAMPLES = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "samples"))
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


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Generate per-piece .note+.mid samples by composer.")
    parser.add_argument("--corpus", default=_CORPUS, help="corpus dir (default: <repo>/corpus)")
    parser.add_argument("--samples", default=None,
                        help="output dir (default: repo-root/samples, or samples_full with --full)")
    parser.add_argument("--limit", type=int, default=_LIMIT,
                        help="notes per piece (default: 128; 0 = unlimited, same as --full)")
    parser.add_argument("--full", action="store_true",
                        help="every note per piece (full pieces) -> samples_full/, for whole-piece analysis")
    parser.add_argument("--piece", type=int, default=None,
                        help="extract a single piece by its DB id (requires exactly one composer)")
    parser.add_argument("--db", default=None,
                        help="corpus DB filename, overriding <composer>.db (requires exactly one "
                             "composer). Use it to sample a corpus by its own NAME, e.g. "
                             "--db canonical.db bach once the canonical corpus lands; never "
                             "rename a DB to be found (#0200)")
    parser.add_argument("composers", nargs="*", default=list(_COMPOSERS),
                        help=f"composers (default: {', '.join(_COMPOSERS)})")
    args = parser.parse_args()
    composers = args.composers or list(_COMPOSERS)
    full = args.full or args.limit == 0
    assert full or args.limit > 0, f"--limit must be > 0, or 0/--full for unlimited; got {args.limit}"
    assert args.piece is None or len(composers) == 1, \
        f"--piece needs exactly one composer (piece ids are per-db); got {composers}"
    assert args.db is None or len(composers) == 1, \
        f"--db names ONE database, so it needs exactly one composer; got {composers}"
    limit = None if full else args.limit
    samples_dir = args.samples or (_SAMPLES_FULL if full else _SAMPLES)
    total = sum(build_composer(args.corpus, samples_dir, c, limit, args.piece, args.db)
                for c in composers)
    logger.info("done: %d piece(s) across %d composer(s) -> %s", total, len(composers), samples_dir)


if __name__ == "__main__":
    main()
