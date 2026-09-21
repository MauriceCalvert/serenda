"""Where an entry's LINE may sit: the root octaves at which it sounds inside its voice's compass.

The register DP places a span by choosing a seat and claiming a window around it. A FIGURATION
span gets both from the figure-cell budget (`register.seat_window.fig_seat_window`), which
reserves ``2 * (down_reach + cushion)`` semitones above the instrument floor for a snap that may
round a note up to the next triad member. An imitative line has no snap and no cushion: its
pitches are the pair's own, exact, so its window is simply WHERE THOSE PITCHES SIT.

Handing the figure budget a melodic line is not merely imprecise, it is infeasible: a subject
descending eight diatonic steps asks it for twenty semitones of floor reserve where the line
spans thirteen, and on the harpsichord's right hand no root octave survives (measured, invention
Am/1001 -- `voice_candidates` threw naming the empty seat set).

The SEAT stays the chord root, exactly as every other span states it. One seat space is what
makes a seam comparable: the ledger's reach rows measure |exit target - entry target| across a
span boundary, so an entry stated as its first NOTE and an episode stated as its ROOT would
differ by the line's own offset and read as a register move nobody made (measured: invention
C/1000 refused at rungs 1-4 with four `reach ... 12 > 10 (sequence_walk)` rows, every one of them
that artefact). Only the WINDOW is the line's.
"""
from common.domain import Scoring
from planner.entry_planner_octaves import (MIDI_OCTAVE_MAX, MIDI_OCTAVE_MIN, _degree_octave_midi,
                                           line_pitches)

_TONIC_DEGREE: int = 1


def line_seats(
    *, degrees: list[int], pitch_levels: list[int], key: str, compass: tuple[int, int],
) -> tuple[tuple[int, int, int], ...]:
    """Every ``(root MIDI, lo, hi)`` whose octave sounds the whole line inside *compass*.

    Ascending by octave. Empty when no octave holds it -- a line wider than the instrument,
    which is the caller's to refuse by name (L030), never to paper over."""
    low, high = compass
    out: list[tuple[int, int, int]] = []
    for octave in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        pitches: list[int] = line_pitches(
            first_degree=degrees[0], pitch_levels=pitch_levels, key=key, first_octave=octave,
        )
        if low <= min(pitches) and max(pitches) <= high:
            root: int = _degree_octave_midi(degree=_TONIC_DEGREE, octave=octave, key=key)
            out.append((root, min(pitches), max(pitches)))
    return tuple(out)


def line_home_seat(*, seats: tuple[tuple[int, int, int], ...], home_centre: float) -> int:
    """The frame's home in SEAT space: the root anchor that would put the line's CENTRE on it.

    The home is a sounding centre (the mined 54.0/71.5 space) and a seat is a chord root, so
    the two meet only once the line's own offset from its root is taken out -- the same
    conversion `voice_candidates` makes for a figure, done from the line instead of from a
    reach. The offset is the line's shape, the same at every octave up to the scale's own
    irregularity, so the lowest seat states it for all."""
    assert seats, "line_home_seat: no seat to state the line's centre offset from"
    root, low, high = seats[0]
    centre_offset: int = (low + high) // 2 - root
    return round(home_centre) - centre_offset


def voice_compass(*, scoring: Scoring, voice: int) -> tuple[int, int]:
    """The hard playability range of the instrument actually scored to *voice* (#0079/A006) --
    the bound a line must be BORN inside (L003), not the piece-wide union."""
    inst = scoring.assignments[voice]
    return inst.sounding_low, inst.sounding_high
