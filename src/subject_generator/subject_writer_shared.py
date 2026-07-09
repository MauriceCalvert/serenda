"""Shared constants and low-level voice helpers for the subject-writer family.

Split out of subject_writer.py under M008 (module-size law): the demo writers
(events, midi, yaml, stats, cli) all draw on the same tick/velocity/octave
constants and on the two primitive helpers (_to_ticks, _add_voice). Keeping them
in one sibling avoids duplicating a constant across the split modules (M008
forbids a duplicated constant). The public names are re-exported from the
subject_writer facade so external call sites resolve unchanged.
"""
import logging
from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT
from common.note_event import NoteEvent as _Event, midi_name as _midi_name
from theory.harmony import degrees_to_midi_with_octave

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TICKS_PER_QUARTER: int = 480
TICKS_PER_WHOLE: int = 4 * TICKS_PER_QUARTER   # 1920

GAP_BARS: int = 1

# The mechanical base velocity per voice (the humanisation anchor). Set in the
# mid-range so the dynamics shaping can open BOTH ways -- quiet notes draw truly
# soft and accents ring out (a high anchor pins the soft end up). Lead loudest.
# subject/soprano, CS1/bass, CS2/inner, inner-fill. The 4th (voice 3) is the
# fortspinnung's second Vordersatz fill voice (2.5-voice ruling 2026-07-08) -- an
# inner harmony note, so it sits at the soft inner level like voice 2.
VOICE_VELOCITIES: tuple[int, ...] = (68, 58, 50, 50)
CS1_OCTAVE_OFFSET: int = -1    # relative to subject opening octave
CS2_OCTAVE_OFFSET: int = -2    # relative to subject opening octave


FRAGMENT_SHIFTS: tuple[int, ...] = (0, -2, -4)   # diatonic step shifts; simulates episode sequence

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"
OUTPUT_DIR:  Path = _ROOT / "output" / "subjects"


# ---------------------------------------------------------------------------
# Pitch helpers  (alphabetical)
# ---------------------------------------------------------------------------

def _to_ticks(frac: Fraction) -> int:
    """Whole-note Fraction to integer MIDI ticks."""
    return int(frac * TICKS_PER_WHOLE)

# ---------------------------------------------------------------------------
# Section builder  (alphabetical)
# ---------------------------------------------------------------------------

def _add_voice(
    events:         list[_Event],
    degrees:        list[int],
    durations:      list[Fraction],
    pitch_levels:   list[int],
    home_key:       str,
    opening_degree: int,
    opening_octave: int,
    start:          Fraction,
    channel:        int,
    velocity:       int,
) -> Fraction:
    """Append note events for one voice; return onset of first bar after last note."""
    assert len(degrees) == len(durations), "degrees/durations length mismatch"
    pitches: list[int] = degrees_to_midi_with_octave(
        degrees=degrees,
        pitch_levels=pitch_levels,
        home_key=home_key,
        opening_degree=opening_degree,
        opening_octave=opening_octave,
    )
    pos: Fraction = start
    for pitch, dur in zip(pitches, durations):
        events.append(_Event(onset=pos, duration=dur, pitch=pitch, channel=channel, velocity=velocity))
        pos += dur
    return pos
