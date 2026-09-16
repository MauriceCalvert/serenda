# Degree convention: 1-based (tonic=1, leading tone=7)
# Positions are ABSOLUTE diatonic (octave * 7 + degree - 1) in the statement gate's seat; time is in 16th CELLS.

"""The NOTE of the constructed line countersubject and its subject, and the melodic facts every envelope rule reads
(sg_engaging_subjects_solution.md 4.7): what sounds when, what a step is, and how a note is approached and left.
Split from cs_build_envelope so its clash rules (cs_build_clash) and its melodic rules read one definition (M008)."""
from dataclasses import dataclass

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_STEP_MAX_SEMITONES

_CONSONANT_STEPS: frozenset[int] = frozenset({0, 2, 5})
# A consonance that survives the octave inversion: the fifth is left out, it inverts to a fourth.
_INVERTIBLE_CONSONANT_SEMITONES: frozenset[int] = PIECE_CONSONANT_SEMITONE_CLASSES - {7}
_STEP_SEMITONES: range = range(1, PIECE_STEP_MAX_SEMITONES + 1)


@dataclass(frozen=True)
class Tone:
    """One note of either line: onset and length in 16th cells, diatonic position, spelled MIDI."""

    onset: int
    cells: int
    pos: int
    midi: int

    @property
    def end(self) -> int:
        return self.onset + self.cells


def consonant(upper: Tone, lower: Tone) -> bool:
    """A diatonic third, sixth or octave that also sounds as one: consonant in both orientations."""
    steps: int = (upper.pos - lower.pos) % 7  # lawcheck: L028 diatonic interval class (an identity, not a clock)
    semitones: int = (upper.midi - lower.midi) % 12  # lawcheck: L028 pitch interval class (an identity)
    return steps in _CONSONANT_STEPS and semitones in _INVERTIBLE_CONSONANT_SEMITONES


def sounding(line: list[Tone], cell: int) -> int:
    """The index of the note of *line* sounding at *cell*; the line must cover it."""
    hits: list[int] = [i for i, tone in enumerate(line) if tone.onset <= cell < tone.end]
    assert hits, f"no note sounds at cell {cell}: the subject line must cover the frame the countersubject fills"
    return hits[0]


def is_step(a: Tone, b: Tone) -> bool:
    return abs(b.pos - a.pos) == 1 and abs(b.midi - a.midi) in _STEP_SEMITONES


def successor(line: list[Tone], i: int) -> Tone | None:
    """The note contiguous after note *i*, or None (the line ends, or a rest follows)."""
    return line[i + 1] if i + 1 < len(line) and line[i].end == line[i + 1].onset else None


def leaves_by_step(line: list[Tone], i: int) -> bool:
    nxt: Tone | None = successor(line, i)
    return nxt is not None and is_step(line[i], nxt)


def passing(line: list[Tone], i: int) -> bool:
    """Note *i* is approached and left by step from contiguous neighbours."""
    return i > 0 and successor(line, i - 1) is not None and is_step(line[i - 1], line[i]) and leaves_by_step(line, i)
