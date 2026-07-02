"""Generate per-piece .note (+ .mid) samples from the corpus, grouped by composer.

For every piece: the first N notes written as a .note CSV, preceded by ## comment
lines carrying the metadata read from vPiece (notes, polyphony, inferpitch,
infermode, timenum, timeden, tempo, numinstruments, instruments), and the
matching .mid rendered by tools.note_to_midi. Output layout:

    <samples>/<composer>/<pieceID>_<name>.note
    <samples>/<composer>/<pieceID>_<name>.mid

Reading a .note is cheap and reliable (unlike a MIDI), so the first N notes are
enough to analyse a piece's opening (default 128, matching build_baroque's
extract depth). Run ensure_vpiece first so every DB has vPiece.

    PYTHONPATH=. python tools/build_samples.py [--corpus DIR] [--samples DIR]
                       [--limit 128] [composer ...]
"""
import argparse
import logging
import os
import re
import sqlite3
from pathlib import Path

from tools.note_to_midi import convert_note_to_midi

logger = logging.getLogger("build_samples")

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "corpus"))
_SAMPLES = os.path.normpath(os.path.join(_HERE, "..", "..", "samples"))
_COMPOSERS = ("bach", "telemann", "handel", "scarlatti", "vivaldi")
_LIMIT = 128
_PITCHES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
# vPiece columns emitted as ## header lines, in the order the operator asked for.
_META_FIELDS = ("Notes", "Polyphony", "InferPitch", "InferMode",
                "TimeNum", "TimeDen", "Tempo", "Tracks", "NumInstruments", "Instruments")
_HEADER = "offset,midi,duration,track,length,bar,beat,pitch,lyric"


def _pitch_name(midi: int) -> str:
    return f"{_PITCHES[midi % 12]}{midi // 12 - 1}"


def _safe_stem(piece_id: int, source_file: str) -> str:
    stem = Path(source_file.replace("\\", "/")).stem
    slug = re.sub(r"[^A-Za-z0-9]+", "_", stem).strip("_")[:60]
    return f"{piece_id}_{slug}" if slug else str(piece_id)


def _header_lines(row: sqlite3.Row) -> list[str]:
    lines = [f"## sourceFile {row['sourceFile']}"]
    lines.extend(f"## {field.lower()} {row[field]}" for field in _META_FIELDS)
    return lines


def _data_lines(notes: list) -> list[str]:
    return [
        f"{offset:g},{midi},{duration:g},{track},,{bar},{beat:g},{_pitch_name(midi)},"
        for offset, duration, track, bar, beat, midi in notes
    ]


def _load_meta(conn: sqlite3.Connection) -> dict:
    conn.row_factory = sqlite3.Row
    cols = "ID, sourceFile, " + ", ".join(_META_FIELDS)
    return {row["ID"]: row for row in conn.execute(f"SELECT {cols} FROM vPiece")}


def _load_openings(conn: sqlite3.Connection, limit: int) -> dict:
    sql = f"""
        SELECT piece, Offset, Duration, track, bar, beat, midiNote FROM (
            SELECT t.piece AS piece, n.Offset, n.Duration, n.track, n.bar, n.beat,
                   n.midiNote, ROW_NUMBER() OVER (
                       PARTITION BY t.piece ORDER BY n.rawOffset, -n.midiNote, n.rawDuration
                   ) AS rn
            FROM tNote n JOIN tTrack t ON n.track = t.ID
        ) WHERE rn <= {limit} ORDER BY piece, rn
    """
    openings: dict = {}
    for piece, offset, duration, track, bar, beat, midi in conn.execute(sql):
        openings.setdefault(piece, []).append((offset, duration, track, bar, beat, midi))
    return openings


def build_composer(corpus_dir: str, samples_dir: str, composer: str, limit: int) -> int:
    """Write every piece's .note + .mid for one composer; return the piece count."""
    db_path = os.path.join(corpus_dir, f"{composer}.db")
    assert os.path.exists(db_path), f"corpus db not found: {db_path}"
    out_dir = os.path.join(samples_dir, composer)
    os.makedirs(out_dir, exist_ok=True)  # overwrite in place (filenames are piece-stable)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    meta = _load_meta(conn)
    openings = _load_openings(conn, limit)
    conn.close()
    pieces = 0
    for piece_id, notes in openings.items():
        row = meta.get(piece_id)
        assert row is not None, f"piece {piece_id} has notes but no vPiece row"
        note_path = Path(out_dir) / f"{_safe_stem(piece_id, row['sourceFile'])}.note"
        text = "\n".join(_header_lines(row) + [_HEADER] + _data_lines(notes)) + "\n"
        note_path.write_text(text, encoding="utf-8")
        convert_note_to_midi(note_path)
        os.replace(note_path.with_suffix(".midi"), note_path.with_suffix(".mid"))
        pieces += 1
    logger.info("%s: %d pieces -> %s", composer, pieces, out_dir)
    return pieces


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Generate per-piece .note+.mid samples by composer.")
    parser.add_argument("--corpus", default=_CORPUS, help="corpus dir (default: gestures/corpus)")
    parser.add_argument("--samples", default=_SAMPLES, help="output dir (default: repo-root/samples)")
    parser.add_argument("--limit", type=int, default=_LIMIT, help="notes per piece (default: 128)")
    parser.add_argument("composers", nargs="*", default=list(_COMPOSERS),
                        help=f"composers (default: {', '.join(_COMPOSERS)})")
    args = parser.parse_args()
    composers = args.composers or list(_COMPOSERS)
    total = sum(build_composer(args.corpus, args.samples, c, args.limit) for c in composers)
    logger.info("done: %d pieces across %d composer(s)", total, len(composers))


if __name__ == "__main__":
    main()
