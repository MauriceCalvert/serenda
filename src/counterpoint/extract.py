# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Read a solved grid back into realised two-voice material (design S5).

Each maximal run of cells sharing an attack-start is one note: its onset is the attack
cell, its duration the cells until the next attack, its pitch the sounding midi. Degrees
and pitch-levels are recovered from the diatonic position; the alteration is the gap
between the realised (warranted) midi and the natural degree, so a raised leading tone
carries +1 into GeneratedSubjectPair.*_alteration.
"""

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note
from counterpoint.model_grid import GridModel
from counterpoint.counterpoint_spelling import natural_midi, tonic_and_mode


@dataclass(frozen=True)
class VoiceLine:
    onsets: list[Fraction]
    durations: list[Fraction]
    midis: list[int]
    degrees: list[int]         # 1-based diatonic
    pitch_levels: list[int]    # cumulative diatonic offset, pl[0] = 0
    alterations: list[int]     # realised - natural, in semitones (+1 = raised leading tone)


@dataclass(frozen=True)
class SolvedPair:
    frame: object              # SolveFrame; kept opaque to avoid an import cycle
    voices: list[VoiceLine]    # 0 = subject (upper), 1 = countersubject (lower)

    def to_notes(self) -> list[Note]:
        """The pair as checker Notes -- the exact input check_piece consumes, so a
        solution can be round-tripped through the real detectors (design S6)."""
        notes: list[Note] = []
        for v, line in enumerate(self.voices):
            for i in range(len(line.onsets)):
                notes.append(Note(
                    pitch=line.midis[i], onset=line.onsets[i],
                    duration=line.durations[i], voice=v, degree=line.degrees[i],
                ))
        return notes


def extract_pair(gm: GridModel, value: Callable[[object], int]) -> SolvedPair:
    """Build a SolvedPair from a solved model, reading each variable via *value*
    (solver.value, or the callback's self.value during enumeration)."""
    lines: list[VoiceLine] = [_extract_voice(gm=gm, value=value, v=v)
                              for v in range(gm.n_voices)]
    return SolvedPair(frame=gm.frame, voices=lines)


def _extract_voice(gm: GridModel, value: Callable[[object], int], v: int) -> VoiceLine:
    unit: Fraction = gm.geom.unit
    starts: list[int] = [c for c in range(gm.n_cells) if value(gm.attack[v][c]) == 1]
    bounds: list[int] = starts + [gm.n_cells]
    onsets: list[Fraction] = []
    durations: list[Fraction] = []
    midis: list[int] = []
    degrees: list[int] = []
    positions: list[int] = []
    alterations: list[int] = []
    for k, s in enumerate(starts):
        e: int = bounds[k + 1]
        pos: int = value(gm.pos[v][s])
        midi: int = value(gm.midi[v][s])
        slot = gm.frame.slots[gm.geom.slot_ix[s]]
        tonic_pc, mode = tonic_and_mode(slot.local_key)
        onsets.append(unit * s)
        durations.append(unit * (e - s))
        midis.append(midi)
        degrees.append(pos % 7 + 1)
        positions.append(pos)
        alterations.append(midi - natural_midi(pos=pos, tonic_pc=tonic_pc, mode=mode))
    pl0: int = positions[0] if positions else 0
    pitch_levels: list[int] = [p - pl0 for p in positions]
    return VoiceLine(
        onsets=onsets, durations=durations, midis=midis, degrees=degrees,
        pitch_levels=pitch_levels, alterations=alterations,
    )
