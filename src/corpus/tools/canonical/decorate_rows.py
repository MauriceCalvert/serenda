"""The decoration read edge: canonical notes as the pure decorators' input datum.

Replaces the retired `analysis/decoration/rows.py`, which read the retired cleaning fork's
corpus and keyed on `tNote.voice`. Both are gone: the corpus is `canonical.db` and the
voice surface was
excised 2026-07-29 (SPEC section 4a). **The read unit is the ACTUATOR** -- one producer of
sound, a hand, a manual, a pedalboard, a player -- which is GIVEN rather than inferred.
Every decorator that grouped by voice groups by actuator instead: the old code used the
voice only as an opaque label (lowest-mean-pitch picks the bass, pitch comparison picks
the upper of a pair), so the substitution is faithful.

THE STREAM IS NOW A FOREIGN KEY, not a reassembled label. This module used to read
`(track, channel)` from two columns and format them into `'<track>:<channel>'`. That pair
determines actuator identity at load and is then DROPPED (E5/E6): transport coordinates
never enter the model, so there is no longer a label to rebuild -- `tNote.actuator` names
the stream directly. The partition is unchanged (the same notes fall in the same streams);
only where the identity lives has moved, and it moved into a place a foreign key can
constrain.

`tActuator.ordinal` is MIDI ORDER and is NOT register (E7): measured over 1202
multi-actuator movements, MIDI order runs top-line-first in 787 and bass-first in 9. No
decorator may read the ordinal as a register, which is why `decorate_spans` measures
register from the notes and `lowest_stream` compares mean pitch.

Lives under `corpus/tools/canonical/` and not under `analysis/`: decoration writes the
corpus, and A009 permits `analysis -> corpus` but never the reverse, so a pipeline phase
cannot import from the harness.

MELODIC DOUBT (operator ruling 2026-07-30, "decorate everything, flag the doubt, and
ensure later consumers actually make the decision"). The line decorator's `mel_interval`
means "semitones to the next note in this line". Over a polyphonic stream the next note
is often not a melodic successor at all, and there are exactly two ways that happens:

  * CHORD -- the next note in the stream shares this note's onset. It is a simultaneity
    partner, so the interval is harmonic, not melodic. 215,787 stream-onsets in the built
    corpus carry one (measured 2026-07-30).
  * OVERLAP -- `durationDoubt = 1`: this note's real gate runs past the next onset in its
    stream, so the two sound together and the "successor" is a second line. 27.16% of
    notes carry it.

`melodic_doubt` marks both. It is not a quality score and not a filter -- it is the flag
the strict view and the no-default reader policy (`decorate_read`) force a consumer to
act on, so that a doubtful interval can never be read as a plain melodic one by omission.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_quantise import movement_metre as _quantise_metre
from corpus.tools.canonical.quantise_rebar import MetreMap

# A movement's sounding notes, junk excluded, in the GIVEN onset order. The membership
# test is the foreign key `tNote.actuator -> tActuator.movement` (E3), not the half-open
# tick window every consumer used to reimplement.
#
# There is NO `preferred` predicate here, and that is deliberate rather than an omission:
# a caller takes the movement id from `vMovement`, which already filters `preferred = 1`
# (canonical_views). Repeating the filter on the note read would let a caller that passed
# a non-preferred id silently receive nothing instead of that movement's notes.
# `-midiNote` mirrors the reader's stable within-onset ordering (corpus_reader).
_NOTE_SQL = """
    SELECT n.ID, n.actuator, n.midiNote, n.rawOffset, n.Duration,
           n.bar, n.beat, n.durationDoubt
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :movement AND j.note IS NULL
    ORDER BY n.onset_tick, -n.midiNote, n.release_tick
"""


@dataclass(frozen=True)
class DecoRow:
    """One pristine note. `actuator` is the given read unit, NOT a voice: there is no
    voice surface, and one actuator may carry more than one line at once -- which is what
    `duration_doubt` and `melodic_doubt` exist to say out loud."""
    note_id:        int
    actuator:       int          # tActuator.ID -- the stream, as a key rather than a label
    midi:           int
    offset:         float        # whole notes, from the MOVEMENT's own start
    duration:       float        # whole notes, IOI-derived
    bar:            int | None   # NULL where the movement's metre is unusable -- a
    beat:           float | None #   refusal, not a gap to fill. Bar 1 is the movement's.
    duration_doubt: int          # 1 = the real gate overran the next onset in this stream


def load_movement_notes(conn: sqlite3.Connection, movement: int) -> list[DecoRow]:
    """All sounding notes of a movement, in onset order."""
    rows = [DecoRow(note_id=int(nid), actuator=int(actuator), midi=int(midi),
                    offset=float(off), duration=float(dur),
                    bar=None if bar is None else int(bar),
                    beat=None if beat is None else float(beat),
                    duration_doubt=int(doubt))
            for nid, actuator, midi, off, dur, bar, beat, doubt
            in conn.execute(_NOTE_SQL, {"movement": movement})]
    assert rows, (
        f"movement {movement}: no sounding notes. Either the id is not a movement, or "
        f"every note under its actuators carries a tNoteJunk row. Check "
        f"`SELECT * FROM tActuator WHERE movement = {movement}`."
    )
    return rows


def movement_metre(conn: sqlite3.Connection, movement: int) -> MetreMap:
    """The movement's metre map, via the SAME reader the quantise pass used to assign
    `tNote.bar`/`beat` -- decoration must not walk the metre itself, or the two answers
    drift (A007). An unusable map is returned as such (`.usable` false, `.reason` set);
    the caller withholds metric decoration rather than inventing a metre, which is the
    SPEC section 0 sin this corpus exists to retire.

    Metre is a MOVEMENT fact (E13) and `ppq` a file one, so the only lookup left here is
    the movement's file. The quantise reader takes both.
    """
    row = conn.execute(
        "SELECT f.ppq FROM tMovement m JOIN tFile f ON f.ID = m.file WHERE m.ID = ?",
        (movement,)).fetchone()
    assert row is not None, (
        f"movement {movement}: no tMovement row, so no metre and no file to take a ppq "
        f"from. Check `SELECT * FROM tMovement WHERE ID = {movement}`.")
    return _quantise_metre(conn, movement_id=movement, ppq=int(row[0]))


def by_stream(rows: list[DecoRow]) -> dict[int, list[DecoRow]]:
    """Notes grouped by actuator, each list in (offset, midi) order.

    The onset order the SQL returns is an IDENTITY order, not a positional one (#0193):
    anything that indexes a neighbour must re-sort first, which is what this does once so
    that each decorator does not have to remember to.
    """
    grouped: dict[int, list[DecoRow]] = {}
    for row in rows:
        grouped.setdefault(row.actuator, []).append(row)
    for notes in grouped.values():
        notes.sort(key=lambda n: (n.offset, n.midi))
    return grouped


def melodic_doubt(note: DecoRow, successor: DecoRow | None) -> int:
    """1 when `successor` is not a melodic successor of `note` -- see the module docstring.

    A note with no successor is the line's last and carries no doubt: there is no interval
    to be wrong about (the line decorator emits `mel_interval = None` there).
    """
    if successor is None:
        return 0
    chord = abs(successor.offset - note.offset) < 1e-9
    return int(chord or note.duration_doubt == 1)
