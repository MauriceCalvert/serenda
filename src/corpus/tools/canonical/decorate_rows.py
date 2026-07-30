"""The decoration read edge: canonical notes as the pure decorators' input datum.

Replaces the retired `analysis/decoration/rows.py`, which read `bach_clean.db` and keyed
on `tNote.voice`. Both are gone: the corpus is `canonical.db` and the voice surface was
excised 2026-07-29 (spec S4a). **The read unit is the `(track, channel)` STREAM**, which
is GIVEN rather than inferred. Every decorator that grouped by voice groups by stream
instead -- the old code used the voice only as an opaque label (lowest-mean-pitch picks
the bass, pitch comparison picks the upper of a pair), so the substitution is faithful.

WHY THE PAIR, and not either half (operator 2026-07-30): DAWs write type 0 and type 1
files differently. A type-0 file is ONE track with the parts separated by channel; a
type-1 file separates them by track and may leave every part on one channel. Neither
component survives both conventions, and the corpus holds both -- measured 2026-07-30:
all 41 format-0 movements are single-TRACK (keying on track alone fuses each to one line),
while 37 format-1 movements are single-CHANNEL (keying on channel alone fuses those). The
pair is the only key that reads both correctly.

Selection is a different question and uses the CHANNEL count alone: `tracks` is kept for
posterity and is never a selection key, and nothing above 4 actuators is composed from.
That does not reach this module -- everything is decorated.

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

from corpus.tools.canonical.canonical_quantise import source_metre
from corpus.tools.canonical.quantise_rebar import MetreMap

# Notes of one movement's canonical encoding, junk excluded, in the GIVEN onset order.
# `-midiNote` mirrors the reader's stable within-onset ordering (corpus_reader).
_NOTE_SQL = """
    SELECT n.ID, t.ID, n.channel, n.midiNote, n.rawOffset, n.Duration,
           n.bar, n.beat, n.durationDoubt
    FROM tEncoding e
    JOIN tTrack t ON t.source = e.source
    JOIN tNote  n ON n.track = t.ID
                 AND n.onset_tick >= e.tick_lo AND n.onset_tick < e.tick_hi
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE e.movement = :movement AND e.is_canonical = 1 AND j.note IS NULL
    ORDER BY n.onset_tick, -n.midiNote, n.release_tick
"""


@dataclass(frozen=True)
class DecoRow:
    """One pristine note. `stream` is the given read unit, NOT a voice: there is no
    voice surface, and a stream may carry more than one line at once -- which is what
    `duration_doubt` and `melodic_doubt` exist to say out loud."""
    note_id:        int
    stream:         str          # '<track>:<channel>'
    midi:           int
    offset:         float        # whole notes
    duration:       float        # whole notes, IOI-derived
    bar:            int | None   # NULL where the source's metre is unusable (4.95% of
    beat:           float | None #   notes, 24 movements) -- a refusal, not a gap to fill
    duration_doubt: int          # 1 = the real gate overran the next onset in this stream


def load_movement_notes(conn: sqlite3.Connection, movement: int) -> list[DecoRow]:
    """All sounding notes of a movement's canonical encoding, in onset order."""
    rows = [DecoRow(note_id=int(nid), stream=f"{track}:{chan}", midi=int(midi),
                    offset=float(off), duration=float(dur),
                    bar=None if bar is None else int(bar),
                    beat=None if beat is None else float(beat),
                    duration_doubt=int(doubt))
            for nid, track, chan, midi, off, dur, bar, beat, doubt
            in conn.execute(_NOTE_SQL, {"movement": movement})]
    assert rows, (
        f"movement {movement}: no sounding notes. Either the id is not a movement, its "
        f"encoding is not marked is_canonical = 1, or every note carries a tNoteJunk row."
    )
    return rows


def movement_metre(conn: sqlite3.Connection, movement: int) -> MetreMap:
    """The metre map of the movement's canonical encoding, via the SAME reader the
    quantise pass used to assign `tNote.bar`/`beat` -- decoration must not walk the time
    signatures itself, or the two answers drift (A007). An unusable map is returned as
    such (`.usable` false, `.reason` set); the caller withholds metric decoration rather
    than inventing a metre, which is the S0 sin this corpus exists to retire."""
    row = conn.execute(
        "SELECT s.ID, s.ppq FROM tEncoding e JOIN tSource s ON s.ID = e.source "
        "WHERE e.movement = :movement AND e.is_canonical = 1",
        {"movement": movement}).fetchone()
    assert row is not None, (
        f"movement {movement}: no canonical encoding, so no metre. Check "
        f"`SELECT * FROM tEncoding WHERE movement = {movement}`.")
    return source_metre(conn, source_id=int(row[0]), ppq=int(row[1]))


def by_stream(rows: list[DecoRow]) -> dict[str, list[DecoRow]]:
    """Notes grouped by stream, each list in (offset, midi) order.

    The onset order the SQL returns is an IDENTITY order, not a positional one (#0193):
    anything that indexes a neighbour must re-sort first, which is what this does once so
    that each decorator does not have to remember to.
    """
    grouped: dict[str, list[DecoRow]] = {}
    for row in rows:
        grouped.setdefault(row.stream, []).append(row)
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
