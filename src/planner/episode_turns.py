"""Optional turns on an already planned two-part episode, clear of the entry seams."""
from dataclasses import replace
from fractions import Fraction

from common.constants_cadence import ORNAMENT_TURN
from common.domain import HarmonicGrid, Note, Scoring
from output.ornament_realise import turn_attack_duration, turn_neighbours
from playability.ornament_timing import attack_spacing_allowed
from theory.grid_harmony import slot_at
from theory.metre import is_strong_beat_onset

_HOST = Fraction(1, 16)
_SEAM_MARGIN = Fraction(1, 8)


def _site(note: Note, *, notes: list[Note], onset: Fraction, end: Fraction, metre: tuple[int, int],
          grid: HarmonicGrid, compass: tuple[int, int], voice: int) -> bool:
    if (note.voice != voice or note.grip or note.ornament is not None or note.duration != _HOST
            or not onset + _SEAM_MARGIN <= note.onset < note.onset + note.duration <= end - _SEAM_MARGIN
            or is_strong_beat_onset(onset=note.onset, metre=metre)):
        return False
    slot = slot_at(grid=grid, onset=note.onset)
    neighbours = turn_neighbours(note, slot)
    if neighbours is None or note.onset + note.duration > slot.end:
        return False
    upper, lower = neighbours
    if not compass[0] <= lower < note.pitch < upper <= compass[1] or note.pitch % 12 not in slot.chord_pcs:  # lawcheck: L028 MIDI semitone pitch reduced to pitch class
        return False
    sounding = [other for other in notes if other.onset < note.onset + note.duration
                and note.onset < other.onset + other.duration and other is not note]
    return (len(sounding) == 1 and sounding[0].voice != voice
            and sounding[0].onset < note.onset
            and sounding[0].onset + sounding[0].duration >= note.onset + note.duration
            and sounding[0].pitch < lower)


def episode_turn(*, notes: list[Note], onset: Fraction, end: Fraction, metre: tuple[int, int],
                 grid: HarmonicGrid, scoring: Scoring, tempo_bpm: int) -> Note | None:
    """Select the first weak-beat chord tone over stable lower support."""
    compass = scoring.voice_compass()
    if scoring.formation is None or len(compass) != 2:
        return None
    top = scoring.formation.first_in_order()
    if not attack_spacing_allowed(duration=turn_attack_duration(_HOST), tempo_bpm=tempo_bpm,
                                  minimum_ms=scoring.voice_capability(top).turn_min_attack_ms):
        return None
    return next((note for note in sorted(notes, key=lambda n: n.onset)
                 if _site(note, notes=notes, onset=onset, end=end, metre=metre,
                          grid=grid, compass=compass[top], voice=top)), None)


def sign_turn(notes: list[Note], host: Note) -> list[Note]:
    return [replace(note, ornament=ORNAMENT_TURN) if note is host else note for note in notes]
