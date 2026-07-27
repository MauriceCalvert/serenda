"""Tier-1 decorator driver (spec S3): rebuild the parallel schema, then populate every
layer for every piece in ``bach_clean.db``. Deterministic + re-runnable; ``tNote`` is
never mutated. Run from the repo root against the main-checkout corpus:

    PYTHONPATH=<worktree> python -m analysis.decoration.decorate \
        --db gestures/corpus/bach_clean.db
"""
from __future__ import annotations

import argparse
import sqlite3

from analysis.decoration import (
    figures, line, metrics, motion, schema, slices, spans, verticals)
from analysis.decoration.music import name_to_pc
from analysis.decoration.rows import NoteRow, load_piece_notes, piece_ids


def decorate(db_path: str) -> dict[str, int]:
    """Decorate the whole clean DB; return row-count report."""
    conn = sqlite3.connect(db_path, timeout=60)
    conn.execute("PRAGMA foreign_keys = ON")
    schema.rebuild(conn)
    tally: dict[str, int] = {k: 0 for k in
                             ("slices", "verticals", "motion", "notes", "spans", "figures", "seqs")}
    for pid in piece_ids(conn):
        notes = load_piece_notes(conn, pid)
        if notes:
            _decorate_piece(conn, pid, notes, tally)
    conn.commit()
    conn.close()
    return tally


def _decorate_piece(conn: sqlite3.Connection, pid: int, notes: list[NoteRow],
                    tally: dict[str, int]) -> None:
    tonic_pc, mode, segments = _piece_meta(conn, pid)
    sl = slices.slices(notes)
    conn.executemany("INSERT INTO tSlice (piece, offset, pitchset, bass_pc, n_sounding) "
                     "VALUES (?,?,?,?,?)",
                     [(pid, s.offset, s.pitchset, s.bass_pc, s.n_sounding) for s in sl])
    vt = verticals.verticals(notes)
    conn.executemany("INSERT INTO tVertical (piece, offset, voice_hi, voice_lo, semitones, "
                     "interval_class, consonance) VALUES (?,?,?,?,?,?,?)",
                     [(pid, v.offset, v.voice_hi, v.voice_lo, v.semitones, v.interval_class,
                       v.consonance) for v in vt])
    mo = motion.motion(notes)
    conn.executemany("INSERT INTO tMotion (piece, offset, voice_pair, motion, into_perfect, "
                     "parallel_perfect, hidden) VALUES (?,?,?,?,?,?,?)",
                     [(pid, m.offset, m.voice_pair, m.motion, m.into_perfect,
                       m.parallel_perfect, m.hidden) for m in mo])
    conn.executemany("INSERT INTO tNoteDeco (note_id, piece, voice, mel_interval, leap_or_step, "
                     "contour, beat_strength, on_beat, degree, inflection, pitch_class) "
                     "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     [(d.note_id, pid, d.voice, d.mel_interval, d.leap_or_step, d.contour,
                       d.beat_strength, d.on_beat, d.degree, d.inflection, d.pitch_class)
                      for d in line.decorate_line(notes, tonic_pc, mode, segments)])
    vs = spans.voice_spans(notes)
    conn.executemany("INSERT INTO tVoiceSpan (piece, voice, ambitus_lo, ambitus_hi, "
                     "tessitura_lo, tessitura_hi, register) VALUES (?,?,?,?,?,?,?)",
                     [(pid, s.voice, s.ambitus_lo, s.ambitus_hi, s.tessitura_lo,
                       s.tessitura_hi, s.register) for s in vs])
    pm = metrics.piece_metric(notes, len(sl))
    conn.execute("INSERT INTO tPieceMetric (piece, n_notes, span_bars, note_density, "
                 "harmonic_density) VALUES (?,?,?,?,?)",
                 (pid, pm.n_notes, pm.span_bars, pm.note_density, pm.harmonic_density))
    conn.executemany("INSERT INTO tDurHist (piece, voice, dur, count) VALUES (?,?,?,?)",
                     [(pid, v, d, c) for v, d, c in metrics.dur_histogram(notes)])
    fs = figures.figure_shapes(notes)
    conn.executemany("INSERT INTO tFigureShape (piece, voice, off_lo, off_hi, shape) "
                     "VALUES (?,?,?,?,?)",
                     [(pid, f.voice, f.off_lo, f.off_hi, f.shape) for f in fs])
    sq = figures.sequence_candidates(notes)
    conn.executemany("INSERT INTO tSequenceCand (piece, voice, off_lo, off_hi, transposition, "
                     "period) VALUES (?,?,?,?,?,?)",
                     [(pid, s.voice, s.off_lo, s.off_hi, s.transposition, s.period) for s in sq])
    for k, v in (("slices", len(sl)), ("verticals", len(vt)), ("motion", len(mo)),
                 ("notes", len(notes)), ("spans", len(vs)), ("figures", len(fs)),
                 ("seqs", len(sq))):
        tally[k] += v


def _piece_meta(conn: sqlite3.Connection, pid: int) -> tuple[int, str, list]:
    meta = dict(conn.execute("SELECT type, value FROM tMeta WHERE piece = ? AND "
                             "type IN ('keypitch','keymode')", (pid,)).fetchall())
    segments = [(float(o), int(n), int(d)) for o, n, d in conn.execute(
        "SELECT onset, numerator, denominator FROM tTimeSignature WHERE piece = ? "
        "ORDER BY onset", (pid,))]
    if not segments:
        segments = [(0.0, 4, 4)]
    keypitch = str(meta.get("keypitch", "C"))
    tonic = name_to_pc(keypitch) if keypitch in _KNOWN else 0
    mode = str(meta.get("keymode", "major"))
    mode = mode if mode in ("major", "minor") else "major"
    return tonic, mode, segments


_KNOWN = frozenset({"C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#",
                    "Ab", "A", "A#", "Bb", "B"})


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-1 deterministic decoration of bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    args = ap.parse_args()
    tally = decorate(args.db)
    import sys
    sys.stdout.write(f"decorated: {tally}\n")


if __name__ == "__main__":
    main()
