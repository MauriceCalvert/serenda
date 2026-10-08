"""Tier 2 TRANSCRIBED, where a movement's source is an expert-annotated score (dcml_programme.md S2).

Operator ruling R1 (2026-10-08) prefers a DCML score over every performance of the same movement,
and the score carries what Tier 2 otherwise infers: the local key, the chord, the cadence -- labelled
by hand under a published standard and reviewed. Where those labels exist (`tScoreChord`, `tScoreMark`, given
facts of the file, `score_annotation_load`) the interpret pass transcribes them instead of inferring,
with `method = 'dcml'` and confidence 1: they are an authority, not a guess. Nowhere else does
anything change. D021 holds: nothing is learned from them; they are read where they stand.

Three transcriptions, each to the same rows the inference writes so every reader is unchanged:

  * KEY AREAS: a run of labels in one local key is one area, from the bar of its first label; the
    first area starts at bar 1 and the last runs to the movement's last bar.
  * HARMONY: each chord label holds until the next chord label (a bare phrase mark does not end
    it), consecutive identical chords merged; DCML's types map onto the corpus vocabulary, the
    three only an expert names (`minmaj7`, `augmaj7`, `italian6`) included (R4).
  * CADENCES: each cadence label, at its own onset; DCML's DC is `deceptive`, PC `plagal`, EC the
    new `evaded`; the last is the movement's final cadence.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from fractions import Fraction

from corpus.tools.canonical import interpret_read
from corpus.tools.canonical.decorate_rows import movement_metre
from corpus.tools.canonical.interpret_chords import function, inversion
from corpus.tools.canonical.interpret_keyarea import KeyArea
from corpus.tools.canonical.interpret_keyprofiles import key_name
from corpus.tools.canonical.quantise_grid import whole_notes
from corpus.tools.canonical.quantise_rebar import MetreMap, bar_and_beat

METHOD = "dcml"
CONFIDENCE = 1.0
_END_GRID = 5760              # whole-note denominator a float note end is snapped back onto
_QUALITY = {"M": "major", "m": "minor", "o": "diminished", "+": "augmented", "Mm7": "dom7",
            "mm7": "minor7", "MM7": "major7", "%7": "halfdim7", "o7": "dim7",
            "mM7": "minmaj7", "+M7": "augmaj7", "It": "italian6"}
_CADENCE = {"PAC": "PAC", "IAC": "IAC", "HC": "HC", "DC": "deceptive", "EC": "evaded", "PC": "plagal"}
# The chords, and the cadence marks (which may stand on a label of their own), in label order.
_LABELS_SQL = """
    SELECT at_tick, seq, key_pc, key_minor, root_pc, bass_pc, chord_type, cadence, origin_tick, ppq
    FROM (SELECT c.at_tick, c.seq, c.key_pc, c.key_minor, c.root_pc, c.bass_pc, c.chord_type,
                 NULL AS cadence, c.movement FROM tScoreChord c
          UNION ALL
          SELECT k.at_tick, k.seq, k.key_pc, k.key_minor, NULL, NULL, NULL, k.value, k.movement
          FROM tScoreMark k WHERE k.kind = 'cadence') l
    JOIN tMovement m ON m.ID = l.movement JOIN tFile f ON f.ID = m.file
    WHERE l.movement = ? ORDER BY at_tick, seq, cadence IS NOT NULL"""


@dataclass(frozen=True)
class Label:
    offset: Fraction            # whole notes from the movement's notated origin, as tNote.Offset
    bar: int
    key: tuple[int, bool]       # (tonic pc, is_minor)
    root_pc: int | None
    bass_pc: int | None
    quality: str | None
    cadence: str | None


def labelled_movements(conn: sqlite3.Connection) -> frozenset[int]:
    return frozenset(int(r[0]) for r in conn.execute("SELECT DISTINCT movement FROM tScoreChord"))


def labels(conn: sqlite3.Connection, movement: int) -> list[Label]:
    metre = movement_metre(conn, movement)
    assert metre.usable, (
        f"movement {movement} carries expert labels but no usable metre ({metre.reason}); a DCML "
        f"source states its metre in every measure, so the transcription to MIDI is broken")
    return [_label(row, metre) for row in conn.execute(_LABELS_SQL, (movement,))]


def key_areas(rows: list[Label], *, last_bar: int) -> list[KeyArea]:
    starts: list[tuple[int, tuple[int, bool]]] = []
    for row in rows:
        if starts and starts[-1][1] == row.key:
            continue
        if starts and starts[-1][0] == row.bar:     # two keys begin in one bar: the later wins it
            starts.pop()
            if starts and starts[-1][1] == row.key:  # ... and may just continue the area before
                continue
        starts.append((max(row.bar, 1) if starts else 1, row.key))
    ends = [lo - 1 for lo, _k in starts[1:]] + [last_bar]
    return [KeyArea(bar_lo=lo, bar_hi=hi, key=key_name(pc, _mode(minor)), mode=_mode(minor),
                    confidence=CONFIDENCE, method=METHOD)
            for (lo, (pc, minor)), hi in zip(starts, ends) if hi >= lo]


def harmony_rows(rows: list[Label], *, end: Fraction) -> list[tuple]:
    """(onset, span, local_key, root_pc, quality, inversion, bass_pc, function) per chord span."""
    chords = [r for r in rows if r.root_pc is not None]
    merged = [r for i, r in enumerate(chords) if i == 0 or _chord(r) != _chord(chords[i - 1])]
    ends = [r.offset for r in merged[1:]] + [end]
    out = []
    for row, stop in zip(merged, ends):
        tonic, minor = row.key
        out.append((float(row.offset), float(stop - row.offset), key_name(tonic, _mode(minor)),
                    row.root_pc, row.quality, inversion(row.root_pc, row.bass_pc), row.bass_pc,
                    function(row.root_pc, row.quality, tonic, _mode(minor))))
    return [o for o in out if o[1] > 0]


def harmony_inserts(conn: sqlite3.Connection, movement: int, run_date: str) -> list[tuple]:
    """Whole `tHarmony` rows for one movement: the last chord holds to the end of its last
    sounding note, read through Tier 2's own note reader."""
    notes = interpret_read.notes(conn, movement)
    end = max(Fraction(n.offset + n.duration).limit_denominator(_END_GRID) for n in notes)
    return [(movement, *row, METHOD, CONFIDENCE, run_date)
            for row in harmony_rows(labels(conn, movement), end=end)]


def cadence_rows(rows: list[Label]) -> list[tuple]:
    """(bar, onset, type, key, is_final) per cadence label; the last is the final cadence."""
    found = [r for r in rows if r.cadence is not None]
    return [(r.bar, float(r.offset), _CADENCE[r.cadence], key_name(r.key[0], _mode(r.key[1])),
             int(i == len(found) - 1)) for i, r in enumerate(found)]


def _label(row: tuple, metre: MetreMap) -> Label:
    at_tick, _seq, key_pc, key_minor, root, bass, chord_type, cadence, origin, ppq = row
    offset = whole_notes(tick=int(at_tick) - int(origin), ppq=int(ppq))
    assert chord_type is None or chord_type in _QUALITY, (
        f"DCML chord type {chord_type!r} has no corpus quality; add it to _QUALITY (and to "
        f"theory.chord_spelling if no quality spells it)")
    assert cadence is None or cadence in _CADENCE, f"DCML cadence {cadence!r} has no corpus type"
    return Label(offset=offset, bar=bar_and_beat(offset=offset, metre=metre)[0],
                 key=(int(key_pc), bool(key_minor)), root_pc=root, bass_pc=bass,
                 quality=None if chord_type is None else _QUALITY[chord_type], cadence=cadence)


def _chord(row: Label) -> tuple:
    return row.key, row.root_pc, row.quality, row.bass_pc


def _mode(minor: bool) -> str:
    return "minor" if minor else "major"
