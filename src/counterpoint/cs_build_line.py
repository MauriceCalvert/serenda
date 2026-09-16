# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; positions are ABSOLUTE diatonic, time in 16th CELLS.

"""The statement gate's SEAT for the constructed line countersubject (sg_engaging_subjects_solution.md 4.7): the
subject realised from octave 5 and the countersubject from octave 4, exactly as
`subject_dcp_statement_gate.realise_statement_notes` seats a pair (base = anchor * 7 + first degree - 1, then the
line's own contour), so every vertical the construction judges is the vertical the gate will judge. A
countersubject's first note therefore lies in octave 4 (`CS_SEAT`).

The countersubject's minor spelling is the melodic leading-tone rule the subject composer uses
(`theory.leading_tone`), applied to the whole line; a last note whose successor is not yet placed reads as raised.
"""
from fractions import Fraction

from common.domain import Subject
from counterpoint.cs_build_envelope import Tone
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key
from theory.leading_tone import leading_tone_alterations

CELL: Fraction = Fraction(1, 16)
_SUBJECT_ANCHOR_OCT: int = 5
_CS_ANCHOR_OCT: int = 4
CS_SEAT: range = range(_CS_ANCHOR_OCT * 7, (_CS_ANCHOR_OCT + 1) * 7)


def degree_of(pos: int) -> int:
    return pos % 7 + 1  # lawcheck: L028 diatonic-degree wrap (an identity, not a clock)


def _midi(pos: int, key: str, alteration: int) -> int:
    root_pc, mode = parse_key(key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale) + alteration


def cells_of(durations: tuple[Fraction, ...] | list[Fraction]) -> list[int]:
    """Durations as 16th cells, refused off the grid."""
    out: list[int] = []
    for duration in durations:
        cells: Fraction = Fraction(duration) / CELL
        assert cells.denominator == 1 and cells > 0, (
            f"duration {duration} is off the 16th grid the line countersubject is constructed on")
        out.append(int(cells))
    return out


def subject_tones(subject: Subject) -> list[Tone]:
    """The frozen subject seated as the gate seats it, with its own composed spelling."""
    base: int = _SUBJECT_ANCHOR_OCT * 7 + subject.degrees[0] - 1
    alteration: tuple[int, ...] = subject.alteration or (0,) * len(subject.degrees)
    tones: list[Tone] = []
    onset: int = 0
    for pitch_level, cells, alt in zip(subject.pitch_levels, cells_of(subject.durations), alteration):
        pos: int = base + pitch_level - subject.pitch_levels[0]
        tones.append(Tone(onset=onset, cells=cells, pos=pos, midi=_midi(pos, subject.home_key, alt)))
        onset += cells
    return tones


def spelled(positions: list[int], key: str) -> list[int]:
    """The per-note alteration of a countersubject line (all zero in major)."""
    return leading_tone_alterations([degree_of(p) for p in positions], [p - positions[0] for p in positions], key)


def line_tones(positions: list[int], cells: list[int], key: str) -> list[Tone]:
    """A countersubject line seated and spelled; *cells* are its notes' lengths from the downbeat on."""
    alterations: list[int] = spelled(positions, key)
    tones: list[Tone] = []
    onset: int = 0
    for pos, length, alt in zip(positions, cells, alterations):
        tones.append(Tone(onset=onset, cells=length, pos=pos, midi=_midi(pos, key, alt)))
        onset += length
    return tones
