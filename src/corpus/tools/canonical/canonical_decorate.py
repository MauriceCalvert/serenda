"""Decoration pass: the deterministic Tier-1 layer over the canonical notes.

A canonical-corpus PHASE (operator ruling 2026-07-30, "extend the canonical pipeline"),
which is why it lives here and not under `analysis/` -- A009 allows `analysis -> corpus`
but never the reverse, so a pipeline phase cannot import the harness.

Idempotent and SEPARATELY INVOCABLE: `decorate_all` rebuilds the decoration tables and
repopulates them from an existing corpus, so a decoration change costs one pass and not a
re-import of 1,884 sources. It reads `tNote` and never writes it.

Deterministic, so re-running at the same version reproduces the rows (the `tDerivation`
row is reused). That is Tier 1's contract; Tier 2's calibrated layer is the one whose
labels may move between runs (E008).

    python tools/corpus/canonical_decorate_cli.py --db corpus/canonical.db \\
        --ran-at 2026-07-30T12:00:00

(`python -m corpus.tools.canonical.canonical_decorate` runs nothing: this module has no entry
point since A010 moved it to tools/.)
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.decorate_figures import figure_shapes, sequence_candidates
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_line import decorate_line
from corpus.tools.canonical.decorate_metrics import dur_histogram, movement_metric
from corpus.tools.canonical.decorate_rows import load_movement_notes, movement_metre
from corpus.tools.canonical.decorate_schema import rebuild
from corpus.tools.canonical.decorate_slices import slices
from corpus.tools.canonical.decorate_spans import stream_spans
from corpus.tools.canonical.decorate_verticals import motion, verticals

logger = logging.getLogger("canonical_decorate")

DECORATE_PASS = "decorate"
# 2.0.0 -- the stream re-key. Every table's `stream TEXT` ('<track>:<channel>') became
# `actuator INTEGER REFERENCES tActuator(ID)`, because the pair is elided at load and dropped
# (E5/E6) and there is no label left to spell. MAJOR, not minor: a DB decorated at 1.x carries
# columns that no longer exist by name, so a reader does not get stale values, it gets no column.
# 1.1.0 -- the read surface gained `duration_doubt` and moved `offset` onto `rawOffset`, the axis
# the pass actually measures on (decorate_schema). The stored ROWS were unchanged, so that bump
# was not about their values: it was that a DB decorated at 1.0.0 carried views that no longer
# answered the questions `decorate_read` asks, and the version is what makes that a REPORTED
# staleness rather than a "no such column" surprise at the first read.
DECORATE_VERSION = "2.1.0"   # 2.1: home key is the movement's own catalogue key (dcml_programme.md S2)


def decorate_all(conn: sqlite3.Connection, *, ran_at: str) -> int:
    """Rebuild and repopulate every decoration table; returns the derivation id."""
    derivation = mint_derivation(conn, pass_name=DECORATE_PASS,
                                 version=DECORATE_VERSION, ran_at=ran_at)
    rebuild(conn)
    movements = [int(m) for (m,) in conn.execute("SELECT ID FROM vMovement ORDER BY ID")]
    assert movements, (
        "no canonical movements to decorate. vMovement is empty, so this DB has not "
        "completed the selection phase -- decorating it would report success over nothing.")
    no_metre = 0
    for movement in movements:
        no_metre += int(not _decorate_movement(conn, movement, derivation))
    conn.commit()
    logger.info("decorate: %d movements; %d carried no usable metre (metric layer withheld)",
                len(movements), no_metre)
    return derivation


def _decorate_movement(conn: sqlite3.Connection, movement: int, derivation: int) -> bool:
    """Decorate one movement. Returns whether its metre was usable."""
    notes = load_movement_notes(conn, movement)
    metre = movement_metre(conn, movement)
    home = home_key(conn, movement)
    sl = slices(notes)
    conn.executemany(
        "INSERT INTO tNoteDeco (note_id, movement, actuator, mel_interval, leap_or_step, "
        "contour, mel_doubt, beat_strength, on_beat, degree, inflection, pitch_class, "
        "derivation) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(d.note_id, movement, d.actuator, d.mel_interval, d.leap_or_step, d.contour,
          d.mel_doubt, d.beat_strength, d.on_beat, d.degree, d.inflection,
          d.pitch_class, derivation)
         for d in decorate_line(notes, home, metre)])
    conn.executemany(
        "INSERT INTO tSlice (movement, offset, pitchset, bass_pc, n_sounding, derivation) "
        "VALUES (?,?,?,?,?,?)",
        [(movement, s.offset, s.pitchset, s.bass_pc, s.n_sounding, derivation) for s in sl])
    conn.executemany(
        "INSERT INTO tVertical (movement, offset, actuator_hi, actuator_lo, semitones, "
        "interval_class, consonance, derivation) VALUES (?,?,?,?,?,?,?,?)",
        [(movement, v.offset, v.actuator_hi, v.actuator_lo, v.semitones, v.interval_class,
          v.consonance, derivation) for v in verticals(notes)])
    conn.executemany(
        "INSERT INTO tMotion (movement, offset, actuator_a, actuator_b, motion, "
        "into_perfect, derivation) VALUES (?,?,?,?,?,?,?)",
        [(movement, m.offset, m.actuator_a, m.actuator_b, m.motion, m.into_perfect,
          derivation) for m in motion(notes)])
    conn.executemany(
        "INSERT INTO tStreamSpan (movement, actuator, ambitus_lo, ambitus_hi, "
        "tessitura_lo, tessitura_hi, register, derivation) VALUES (?,?,?,?,?,?,?,?)",
        [(movement, s.actuator, s.ambitus_lo, s.ambitus_hi, s.tessitura_lo,
          s.tessitura_hi, s.register, derivation) for s in stream_spans(notes)])
    _write_figures(conn, movement, notes, derivation)
    metric = movement_metric(notes, len(sl))
    conn.execute(
        "INSERT INTO tMovementMetric (movement, n_notes, span_bars, note_density, "
        "harmonic_density, derivation) VALUES (?,?,?,?,?,?)",
        (movement, metric.n_notes, metric.span_bars, metric.note_density,
         metric.harmonic_density, derivation))
    conn.executemany(
        "INSERT INTO tDurHist (movement, actuator, dur, count, derivation) "
        "VALUES (?,?,?,?,?)",
        [(movement, a, d, c, derivation) for a, d, c in dur_histogram(notes)])
    return metre.usable


def _write_figures(conn: sqlite3.Connection, movement: int, notes: list,
                   derivation: int) -> None:
    conn.executemany(
        "INSERT INTO tFigureShape (movement, actuator, off_lo, off_hi, shape, derivation) "
        "VALUES (?,?,?,?,?,?)",
        [(movement, f.actuator, f.off_lo, f.off_hi, f.shape, derivation)
         for f in figure_shapes(notes)])
    conn.executemany(
        "INSERT INTO tSequenceCand (movement, actuator, off_lo, off_hi, transposition, "
        "period, derivation) VALUES (?,?,?,?,?,?,?)",
        [(movement, s.actuator, s.off_lo, s.off_hi, s.transposition, s.period, derivation)
         for s in sequence_candidates(notes)])
