"""Pure extraction of an opening SUBJECT from a `.note` opening (no I/O).

Split from build_subjects (M008) at its natural seam: this half turns already-read `.note`
text into the subject note-list and touches no filesystem, so the extraction rules are
testable without any samples on disk.

The subject is the TOP LINE -- the highest note at each attack across the whole texture --
taken as a whole number of opening bars, at least the first bar and never more than
SUBJECT_MAX_NOTES notes (operator ruling 2026-08-18: a dense first bar IS the subject; a
subject never exceeds 16 notes). A double-speed encoding (median base pulse under 1/16) is
not refused but slowed by a power of 2 (`scale_factor`) back onto the subject's 1/16 lattice.
"""

from fractions import Fraction
from pathlib import Path

from common.constants import KEY_PC
from theory.sg_constants import (
    KM_MIN_NOTES,
    LONG_NOTE_MIN_DURATION,
    SLOTS_PER_WHOLE_NOTE,
    SUBJECT_LONG_NOTE_FRACTION_MAX,
)

# inferpitch/infermode -> the transposition target, as a pitch class (C=0).
TARGET_PC = {"major": 0, "minor": 9}  # C major, A minor
# pitch spelling -> pitch class, keyed UPPERCASE because `shift` upper-cases the header value
# before the lookup: common.constants.KEY_PC (L002) plus the three white-key enharmonics this
# reader also accepts. Measured 2026-09-15: no corpus/samples header carries any of the three.
_PC = {**{name.upper(): pc for name, pc in KEY_PC.items()}, "FB": 4, "E#": 5, "CB": 11}

# The subject grid's finest note (SLOTS_PER_WHOLE_NOTE = 16 -> a semiquaver). A base pulse
# finer than this is a double-speed encoding: normalised by scale_factor, not rejected.
_MIN_NOTE_DURATION = Fraction(1, SLOTS_PER_WHOLE_NOTE)
_MAX_SCALE = 8   # power-of-2 slow-down ceiling (guards a degenerate median)
# Operator ruling 2026-08-18: a subject is at most 16 notes; a first bar denser than that is
# still the subject, truncated to the cap.
SUBJECT_MAX_NOTES = 16

# A parsed note (carries its source track) and a voice-line note (track collapsed away).
ParsedNote = tuple[Fraction, int, Fraction, int, str]   # (offset, midi, duration, bar, track)
Note = tuple[Fraction, int, Fraction, int]              # (offset, midi, duration, bar)


def parse_note(path: Path) -> tuple[dict[str, str], list[ParsedNote]]:
    """Read a `.note` file into (header dict keyed by lowercased key, note rows).

    A note row is (offset, midi, duration, bar, track); offset/duration are exact Fractions.
    The track is kept so the bass line can be read off the lowest-register part
    (`bass_track`); the soprano `top_line` collapses it away.
    """
    header: dict[str, str] = {}
    notes: list[ParsedNote] = []
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    col: dict[str, int] = {}
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("##"):
            parts = stripped[2:].strip().split(" ", 1)
            header[parts[0].lower()] = parts[1] if len(parts) > 1 else ""
            continue
        if not col:
            col = {name.strip().lower(): i for i, name in enumerate(stripped.split(","))}
            continue
        cells = stripped.split(",")
        notes.append((Fraction(cells[col["offset"]]), int(cells[col["midi"]]),
                      Fraction(cells[col["duration"]]), int(cells[col["bar"]]),
                      cells[col["track"]].strip()))
    return header, notes


def top_line(notes: list[ParsedNote]) -> list[Note]:
    """The soprano: the HIGHEST note at each attack across the whole texture, ordered by
    onset. On any attack only the top note survives (operator ruling 2026-08-18) -- a chord
    or a polyphonic track collapses to its top voice."""
    by_onset: dict[Fraction, tuple[int, Fraction, int]] = {}
    for offset, midi, duration, bar, _track in notes:
        if offset not in by_onset or midi > by_onset[offset][0]:
            by_onset[offset] = (midi, duration, bar)
    return [(off, by_onset[off][0], by_onset[off][1], by_onset[off][2]) for off in sorted(by_onset)]


def subject(line: list[Note]) -> list[Note]:
    """The opening subject: whole opening bars of the top line, at least the first bar and at
    most SUBJECT_MAX_NOTES notes. Adds each next bar only while it fits under the cap; a first
    bar over the cap is truncated to it."""
    bars: dict[int, list[Note]] = {}
    order: list[int] = []
    for note in line:
        bar = note[3]
        if bar not in bars:
            bars[bar] = []
            order.append(bar)
        bars[bar].append(note)
    chosen: list[Note] = []
    for bar in order:
        if chosen and len(chosen) + len(bars[bar]) > SUBJECT_MAX_NOTES:
            break
        chosen.extend(bars[bar])
        if len(chosen) >= SUBJECT_MAX_NOTES:
            break
    return chosen[:SUBJECT_MAX_NOTES]


def scale_factor(durations: list[Fraction]) -> int:
    """Power-of-2 slow-down that lifts a double-speed base pulse onto the 1/16 lattice.

    The base pulse is the MEDIAN note (a stray short ornament does not move it). A piece whose
    median is 1/32 halves in speed (factor 2 -- durations and offsets double); 1/64 quarters
    (factor 4). A normal piece (median >= 1/16) is untouched (factor 1)."""
    median = sorted(durations)[len(durations) // 2]
    factor = 1
    while median * factor < _MIN_NOTE_DURATION and factor < _MAX_SCALE:
        factor *= 2
    return factor


def shift(header: dict[str, str]) -> int | None:
    """Semitone shift transposing the piece's inferred key to C major / A minor, chosen in
    (-6, 6] so the register barely moves. None if the key is not usable."""
    mode = header.get("infermode", "").strip().lower()
    pitch = header.get("inferpitch", "").strip().upper()
    if mode not in TARGET_PC or pitch not in _PC:
        return None
    raw = (TARGET_PC[mode] - _PC[pitch]) % 12
    return raw - 12 if raw > 6 else raw


def _long_note_fraction(durations: list[Fraction]) -> float:
    """Fraction of notes a quarter or longer -- the subject generator's plodding measure
    (kopfmotiv_evaluate._long_note_fraction)."""
    return sum(1 for d in durations if d >= LONG_NOTE_MIN_DURATION) / len(durations)


def reject(chosen: list[Note], factor: int) -> str | None:
    """Why the subject generator would refuse this subject, or None if it is usable. Judged on
    the double-speed-normalised rhythm (durations scaled by `factor`)."""
    if len(chosen) < KM_MIN_NOTES:
        return f"subject too short: {len(chosen)} notes"
    scaled = [dur * factor for _, _, dur, _ in chosen]
    if _long_note_fraction(scaled) > SUBJECT_LONG_NOTE_FRACTION_MAX:
        return "plodding: minim/quarter-dominated"
    return None
