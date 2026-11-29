# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The mido edge for an IMPORTED subject: one `.mid` file -> one monophonic line (A008 shell).

The operator writes a subject in his own notation program and hands the `.mid` to
tools/dcp/dcp_subject_import.py; this module is the only place that reads it. It returns the RAW
line in whole-note units -- pitches, onsets, releases and the file's own metre -- and refuses
anything that is not a single unaccompanied melody, naming the fix. Nothing is repaired: a
chord, a second channel, a zero-length note or a missing metre is an operator error, not a
shape to guess at.

RELEASES are returned but are NOT durations: a MIDI release is a gate time, never notation
(CLAUDE.md, Musical Analysis), so the grid stage derives each duration as the inter-onset
interval and uses the release only to tell a short gate from a real REST.
"""
from dataclasses import dataclass
from fractions import Fraction

import mido

# A whole note is four quarter notes: the dimensionless factor that turns mido's
# quarter-note-relative ticks into whole-note units.
_QUARTERS_PER_WHOLE: int = 4


@dataclass(frozen=True)
class ImportedLine:
    """One monophonic line as read: parallel pitch/onset/release tuples in whole-note units
    from the file's start, plus the metre its time signature declared (None if it declared
    none -- the caller then requires an explicit metre)."""
    pitches:  tuple[int, ...]
    onsets:   tuple[Fraction, ...]
    releases: tuple[Fraction, ...]
    metre:    tuple[int, int] | None


def _events(mid: mido.MidiFile) -> tuple[list[tuple[int, int, int, int]], tuple[int, int] | None]:
    """Absolute-tick (tick, channel, note, velocity) note events across every track, plus the
    first time signature. A note_on of velocity 0 is the customary note_off and is normalised.
    At one tick every RELEASE sorts before every attack, so a legato line -- note B attacking on
    the tick note A releases -- is not misread as an overlap."""
    notes: list[tuple[int, int, int, int]] = []
    metre: tuple[int, int] | None = None
    for track in mid.tracks:
        tick: int = 0
        for msg in track:
            tick += msg.time
            if msg.type == "time_signature" and metre is None:
                metre = (msg.numerator, msg.denominator)
            if msg.type in ("note_on", "note_off"):
                velocity: int = msg.velocity if msg.type == "note_on" else 0
                notes.append((tick, msg.channel, msg.note, velocity))
    return sorted(notes, key=lambda e: (e[0], e[3] > 0)), metre


def declared_key(path) -> str | None:
    """The key *path*'s first key signature declares, in mido's spelling ('C', 'Am', 'F#', 'Bbm'), or None if it
    declares none. A TUNE names its key this way (subject_import_tune); the fugal import takes `--key` instead."""
    return next((msg.key for track in mido.MidiFile(str(path)).tracks for msg in track
                 if msg.type == "key_signature"), None)


def read_line(path) -> ImportedLine:
    """The monophonic line *path* holds. Refuses a file with no notes, with notes on more than
    one channel, with any overlap (a chord or a held tie under the next note), or with a note
    that never releases -- each with the fix named, never repaired."""
    mid = mido.MidiFile(str(path))
    events, metre = _events(mid)
    assert events, f"{path}: no note events -- an imported subject is one monophonic melody"
    channels: set[int] = {ch for _t, ch, _n, _v in events}
    assert len(channels) == 1, (
        f"{path}: notes on channels {sorted(channels)} -- an imported subject is ONE "
        f"unaccompanied line; export the subject alone, on a single channel")
    scale: Fraction = Fraction(1, mid.ticks_per_beat * _QUARTERS_PER_WHOLE)
    pitches: list[int] = []
    onsets:  list[Fraction] = []
    releases: list[Fraction] = []
    for tick, _ch, note, velocity in events:
        when: Fraction = tick * scale
        if velocity > 0:
            assert len(pitches) == len(releases), (
                f"{path}: note {note} attacks at {when} while note {pitches[-1]} (from "
                f"{onsets[-1]}) still sounds -- an imported subject is MONOPHONIC; remove the "
                f"overlap, or shorten the held note so it releases first")
            pitches.append(note); onsets.append(when); continue
        assert pitches and len(releases) == len(pitches) - 1 and pitches[-1] == note, (
            f"{path}: note-off for {note} at {when} matches no sounding note")
        assert when > onsets[-1], f"{path}: note {note} at {onsets[-1]} has zero length"
        releases.append(when)
    assert len(releases) == len(pitches), (
        f"{path}: note {pitches[-1]} at {onsets[-1]} never releases")
    return ImportedLine(pitches=tuple(pitches), onsets=tuple(onsets),
                        releases=tuple(releases), metre=metre)
