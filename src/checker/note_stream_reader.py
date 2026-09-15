"""Read a .note file into per-voice event rows (canon metrics; once the retired plagiarism gate's input).

Two line-compatible .note dialects exist and one parser serves both (verified
2026-07-09 against real files):

- samples / samples_full (src/corpus/tools/build_samples.py): '## key value'
  header lines, then CSV offset,midi,duration,track,length,bar,beat,pitch,lyric
- engine output (src/exordium/exordium_buildmid.py _write_note, and
  src/midi/subject_writer_midi.py write_note for subject files):
  no '##' header, CSV offset,midi,duration,track,bar,beat,pitch

Shared columns used here: offset, midi, duration, track, bar. Offsets and
durations are decimal strings in whole notes; Fraction(text) parses them
exactly as written -- never floats.

Bar policy: when the header declares a metre (timenum/timeden), bars are
derived from offsets via the house convention int(offset / bar_length) + 1
(driver.py, checker/repetition.py) because the corpus DB bar column is
per-track unreliable (e.g. 1697 track 6606 counts one bar per event). A
headerless engine .note carries no metre, and its bar column is computed by
the writer with exactly that formula, so it is trusted as written.
"""

from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

from common.note_parse import parse_note


class NoteRow(NamedTuple):
    """One note event: onset/duration in whole notes, 1-based bar."""
    onset:    Fraction
    midi:     int
    duration: Fraction
    bar:      int


VoiceRows = dict[int, tuple[NoteRow, ...]]

# vPiece emits the literal string 'missing' where the source had no metre.
_METRE_ABSENT: tuple[str | None, ...] = (None, "", "missing")
_REQUIRED_COLUMNS: frozenset[str] = frozenset(
    ("offset", "midi", "duration", "track", "bar"))


def _bar_length(header: dict[str, str]) -> Fraction | None:
    """Bar length in whole notes from the header metre, None when absent."""
    num: str | None = header.get("timenum")
    den: str | None = header.get("timeden")
    if num in _METRE_ABSENT or den in _METRE_ABSENT:
        return None
    return Fraction(int(num), int(den))


def _note_row(row: dict[str, str], bar_length: Fraction | None, path: Path) -> NoteRow:
    """One CSV row as a NoteRow; bars derived from the metre when known."""
    onset: Fraction = Fraction(row["offset"])
    duration: Fraction = Fraction(row["duration"])
    assert duration > 0, (
        f"{path}: non-positive duration {row['duration']!r} at offset "
        f"{row['offset']} -- the .note file is corrupt, regenerate it")
    bar: int = int(row["bar"]) if bar_length is None else int(onset / bar_length) + 1
    return NoteRow(onset=onset, midi=int(row["midi"]), duration=duration, bar=bar)


def read_voices(path: Path) -> VoiceRows:
    """Per-voice (track column) events, each voice ordered by (onset, -midi).

    Serves both .note dialects; see the module docstring for the bar policy.
    """
    assert path.is_file(), f"read_voices: {path} is not a file -- pass a .note path"
    header, rows = parse_note(path=path)
    assert rows, f"read_voices: {path} contains no note rows -- regenerate it"
    missing: frozenset[str] = _REQUIRED_COLUMNS - frozenset(rows[0])
    assert not missing, (
        f"read_voices: {path} lacks columns {sorted(missing)} -- expected a "
        f".note CSV per corpus/samples/README.md")
    bar_length: Fraction | None = _bar_length(header=header)
    by_voice: dict[int, list[NoteRow]] = {}
    for row in rows:
        by_voice.setdefault(int(row["track"]), []).append(
            _note_row(row=row, bar_length=bar_length, path=path))
    return {voice: tuple(sorted(events, key=lambda e: (e.onset, -e.midi)))
            for voice, events in sorted(by_voice.items())}
