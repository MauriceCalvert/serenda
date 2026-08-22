"""T3: one non-chord-tone ROLE per decorated note (`tNoteRole`).

Replaces the retired `nct_build.py`. Judges each note against the chord span it sits in, using
the Tier-1 melodic intervals for approach/departure, the Tier-1 metric weight for the strong-beat
tests, `tVertical` for real sounding dissonance (suspensions the melodic proxy cannot see), and
the T1 key areas for the local-key degree.

THE MELODIC DOUBT IS BRANCHED ON, NOT IGNORED. A doubtful `mel_interval` is not a melodic
approach or departure at all -- the "next note" is a chord partner or an overlapped second line --
so it is passed to the classifier as None rather than as a number. That matters here more than
anywhere in Tier 2: `nct.classify` reads approach and departure to decide passing vs neighbour vs
appoggiatura, and R015 flags a dissonance LEAPT to or from. Feeding it a harmonic interval as a
melodic one manufactures leaps that were never in the line, and every one of them would have been
reported as a counterpoint fault in real Bach -- the #0215 mistake, one tier up.

Withheld upstream, withheld here: a movement with no `tHarmony` (no key area, because no bar) gets
no roles. There is nothing to judge a note against.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import (interpret_nct, interpret_nct_context,
                                    interpret_nct_suspension, interpret_read)
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.decorate_rows import movement_metre
from corpus.tools.canonical.interpret_chords import chord_pcs

logger = logging.getLogger("interpret_roles")

ROLE_METHOD = "harmony+deco"
_INSERT = ("INSERT INTO tNoteRole (note_id, movement, role, confidence, flagged, local_key, "
           "local_degree, local_inflection, method, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)")
# The suspension pass needs a bar length to ask "does this bass tone sound a whole bar?". It comes
# from the movement's own metre map -- the SAME authority that assigned bar/beat (A007) -- and a
# movement whose metre was refused never reaches here: _bar_length asserts that invariant rather
# than falling back to a default bar (L021, fallback is a sin).


def build_roles(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tNoteRole`; returns {'movements','notes','flagged','suspensions','no_harmony'}."""
    report = {"movements": 0, "notes": 0, "flagged": 0, "suspensions": 0, "no_harmony": 0}
    for ref in interpret_read.movements(conn):
        spans = _spans(conn, ref.movement)
        if not spans[0]:
            report["no_harmony"] += 1
            continue
        written, flagged, suspended = _roles_for(conn, ref.movement, spans, run_date)
        report["movements"] += int(written > 0)
        report["notes"] += written
        report["flagged"] += flagged
        report["suspensions"] += suspended
    conn.commit()
    logger.info("T3 roles: %s", report)
    return report


def _roles_for(conn: sqlite3.Connection, movement: int, spans: tuple,
               run_date: str) -> tuple[int, int, int]:
    rows = interpret_read.notes(conn, movement)
    onsets, ends, pcs = spans
    chord_tone = _chord_map(rows, onsets, ends, pcs)
    bass = interpret_read.lowest_stream(rows)
    pedal = interpret_nct_context.pedal_map(rows, bass, _bar_length(conn, movement))
    areas = _areas(conn, movement)
    local = {n.note_id: interpret_nct_context.local_degree(n.bar, areas, n.midi) for n in rows}
    suspended = interpret_nct_suspension.suspensions(
        rows, _verticals(conn, movement), {n.note_id: _departure(n) for n in rows})
    written = [_row(movement, n, prev, nxt, chord_tone, pedal, suspended, local, run_date)
               for stream in interpret_read.by_stream(rows).values()
               for prev, n, nxt in _neighbours(stream)]
    conn.executemany(_INSERT, written)
    return len(written), sum(r[4] for r in written), len(suspended)


def _row(movement: int, n: DecoNote, prev: DecoNote | None, nxt: DecoNote | None,
         chord_tone: dict, pedal: dict, suspended: set[int], local: dict,
         run_date: str) -> tuple:
    role, flagged = _decide(n, prev, nxt, chord_tone, pedal, suspended)
    key, degree, inflection = local[n.note_id]
    return (n.note_id, movement, role.role, role.confidence, int(flagged), key, degree,
            inflection, ROLE_METHOD, run_date)


def _decide(n: DecoNote, prev: DecoNote | None, nxt: DecoNote | None, chord_tone: dict,
            pedal: dict, suspended: set[int]) -> tuple[interpret_nct.NoteRole, bool]:
    if n.note_id in suspended:
        return interpret_nct.NoteRole("suspension", 0.8), False   # sanctioned dissonance (R015)
    is_chord = chord_tone[n.note_id]
    if is_chord is None:
        return interpret_nct.NoteRole("chord", 0.0), False        # no harmony to judge against
    approach = _departure(prev) if prev is not None else None
    departure = _departure(n)
    # A note whose metre the corpus refused has no metric weight; the strong-beat clauses then
    # cannot fire, which is why 0.0 is passed rather than a guessed 0.5.
    strength = 0.0 if n.beat_strength is None else n.beat_strength
    role = interpret_nct.classify(is_chord, approach, departure, strength,
                                  bool(prev is not None and chord_tone.get(prev.note_id)),
                                  bool(nxt is not None and chord_tone.get(nxt.note_id)),
                                  pedal[n.note_id])
    return role, interpret_nct.r015_flagged(role.role, approach, departure)


def _departure(n: DecoNote | None) -> int | None:
    """The note's melodic departure interval, or None when there is no melodic one.

    `mel_doubt` is the branch: a doubtful interval is harmonic (a chord partner shares the onset)
    or spans an overlapped gate, so it is not a departure. Serving it as one is how a chord would
    read as a leap.
    """
    if n is None or n.mel_doubt == 1:
        return None
    return n.mel_interval


def _neighbours(stream: list[DecoNote]):
    for i, n in enumerate(stream):
        yield (stream[i - 1] if i else None, n,
               stream[i + 1] if i + 1 < len(stream) else None)


def _spans(conn: sqlite3.Connection, movement: int) -> tuple[list, list, list]:
    rows = conn.execute(
        "SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset",
        (movement,)).fetchall()
    return ([float(r[0]) for r in rows],
            [float(r[0]) + float(r[1]) for r in rows],
            [chord_pcs(int(r[2]), str(r[3])) for r in rows])


def _chord_map(rows: list[DecoNote], onsets: list, ends: list,
               pcs: list) -> dict[int, bool | None]:
    out: dict[int, bool | None] = {}
    for n in rows:
        covering = interpret_nct_context.chord_pcs_at(n.offset, onsets, ends, pcs)
        out[n.note_id] = None if covering is None else (n.midi % 12) in covering
    return out


def _areas(conn: sqlite3.Connection, movement: int) -> list[tuple[int, int, str, str]]:
    return [(int(lo), int(hi), str(key), str(mode)) for lo, hi, key, mode in conn.execute(
        "SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
        (movement,))]


def _verticals(conn: sqlite3.Connection, movement: int) -> list[tuple]:
    """(offset, actuator_hi, actuator_lo, consonance) for the suspension pass.

    The two actuator columns are INTEGERS and must stay so. They were `str()` here while the
    stream was a `'<track>:<channel>'` label; under the re-key `suspensions` indexes its
    streams by `DecoNote.actuator`, which is an int, so a string key silently matches nothing
    and the pass returns zero suspensions over the whole corpus without failing. Pinned by
    `check_verticals_carry_integer_actuators`."""
    return [(float(o), int(hi), int(lo), str(c)) for o, hi, lo, c in conn.execute(
        "SELECT offset, actuator_hi, actuator_lo, consonance FROM tVertical WHERE movement = ?",
        (movement,))]


def _bar_length(conn: sqlite3.Connection, movement: int) -> float:
    """The movement's bar length in whole notes, from its own metre map.

    Read through `movement_metre` -- the same reader phase 4 used -- rather than re-walking the
    time signatures, so the two cannot drift (A007). The COARSEST segment wins: a pedal must span
    a full bar, and a pickup movement lists its tiny anacrusis metre first.
    """
    metre = movement_metre(conn, movement)
    assert metre.usable, (
        f"movement {movement} reached _bar_length with an unusable metre; a movement whose "
        f"metre was refused must never reach the role pass (A007) -- fix the upstream refusal, "
        f"never fall back to a default bar length"
    )
    return max(seg.num / seg.den for seg in metre.segments)
