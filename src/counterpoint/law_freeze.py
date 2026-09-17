# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Freeze a voice to a committed line's realised pitches (design S8, the layered cs2; the complex solve).

The library carries S and CS1 as `degrees + pitch_levels + alteration` -- a contour, not a seated line. To
solve a countersubject against them (nvoice_cs2_source.md sec 3.1) they are PINNED, not re-solved: their
attack pattern (law_rhythm), and cell by cell their diatonic `pos` and realised `midi` up to a whole
octave. The stored alteration IS the slot's warrant (the line was realised through the same spelling
table), so every frozen (pos, midi) is in the cell's table in any octave by construction.

The OCTAVE is the only register decision, and the solve domain is register-neutral
(counterpoint.solve_register, counterpoint_solver_legal_set.md sec 20), so only the voices' ORDER decides it:

 * voice 0, the top line, is the transposition anchor: seated at its highest whole-octave placement inside
   the domain, which leaves the whole domain below it for the lines it sits over;
 * a frozen voice below it (the triple's CS1) takes its octave as a MODEL decision, among the placements
   inside the domain that never cross the frozen voice above -- the order the library pair was certified
   in -- so the countersubject solved against the two chooses the pair's spacing with it.

Before sec 20 each line was centred on its own harpsichord hand, and the triple's S and CS1 shared the right
hand's centre: CS1 sounded above S on 59% of the 1-bar frame's 16ths, and CS2 was solved under that crossing.
"""

from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.counterpoint_spelling import MIDI_HI, MIDI_LO, natural_midi, tonic_and_mode
from counterpoint.law_rhythm import add_attack_pattern
from counterpoint.model_grid import GridModel

_OCTAVE: int = 12
_DIATONIC_OCTAVE: int = 7
# Whole-octave shifts from octave 0 worth searching: the MIDI compass holds fewer than eleven octaves, and an
# octave-0 line sits within an octave of MIDI 12, so no seat lies outside these.
_OCTAVE_SHIFTS: range = range(-11, 12)


def _octave_zero(
    *, degrees: list[int], pitch_levels: list[int], alteration: list[int] | None, key: str,
) -> tuple[list[int], list[int]]:
    """The line's (diatonic position, realised MIDI) per note with its first note in the scan's octave 0
    (position degree - 1): the explicit octave every placement below is a whole number of octaves from."""
    tonic_pc, mode = tonic_and_mode(key)
    alt: list[int] = list(alteration) if alteration is not None else [0] * len(degrees)
    positions: list[int] = [(degrees[0] - 1) + (pl - pitch_levels[0]) for pl in pitch_levels]
    midis: list[int] = [natural_midi(pos=p, tonic_pc=tonic_pc, mode=mode) + a for p, a in zip(positions, alt)]
    return positions, midis


def placements(*, midis: list[int], lo: int, hi: int) -> list[int]:
    """Every whole-octave shift k (from octave 0) that seats a line of *midis* inside [lo, hi], ascending. The
    candidates are searched and kept, never measured off a pitch gap (L025)."""
    assert MIDI_LO <= lo <= hi <= MIDI_HI, f"[{lo}, {hi}] is not a MIDI compass"
    return [k for k in _OCTAVE_SHIFTS if lo <= min(midis) + _OCTAVE * k and max(midis) + _OCTAVE * k <= hi]


def _onset_cells(gm: GridModel, durations: list[Fraction]) -> list[int]:
    unit: Fraction = gm.geom.unit
    cells: list[int] = []
    at: Fraction = Fraction(0)
    for dur in durations:
        cell: Fraction = at / unit
        assert cell.denominator == 1, f"frozen onset {at} is off the {unit} grid"
        cells.append(int(cell))
        at += dur
    return cells


def add_frozen_voice(
    gm: GridModel, v: int, *, degrees: list[int], durations: list[Fraction],
    pitch_levels: list[int], alteration: list[int] | None,
) -> None:
    """Pin voice *v* to a committed line: its attack pattern, then its `pos`/`midi` at each attack cell
    (sustains carry from _bind_spelling), seated as the module docstring rules. The line fills the frame
    exactly -- the same budget-exact contract as law_rhythm's draw. A frozen voice below the top is ordered
    against the voice above it, which is frozen first."""
    lo, hi = gm.frame.voice_ranges[v]
    positions, midis = _octave_zero(degrees=degrees, pitch_levels=pitch_levels, alteration=alteration,
                                    key=gm.frame.key)
    fits: list[int] = placements(midis=midis, lo=lo, hi=hi)
    assert fits, (
        f"a line spanning MIDI {max(midis) - min(midis)} semitones fits the voice domain [{lo}, {hi}] at no "
        f"whole-octave placement; the register-neutral domain (counterpoint.solve_register) is too narrow for it")
    add_attack_pattern(gm=gm, v=v, durations=durations)
    cells: list[int] = _onset_cells(gm, durations)
    m: cp_model.CpModel = gm.model
    if v == 0:
        top: int = fits[-1]
        for cell, pos, midi in zip(cells, positions, midis):
            m.add(gm.pos[v][cell] == pos + _DIATONIC_OCTAVE * top)
            m.add(gm.midi[v][cell] == midi + _OCTAVE * top)
        return
    octave: cp_model.IntVar = m.new_int_var(fits[0], fits[-1], f"frozen_octave_{v}")
    for cell, pos, midi in zip(cells, positions, midis):
        m.add(gm.pos[v][cell] == pos + _DIATONIC_OCTAVE * octave)
        m.add(gm.midi[v][cell] == midi + _OCTAVE * octave)
    # The order the pair was certified in: never above the line over it, in any cell (sustains included).
    for c in range(gm.n_cells):
        m.add(gm.midi[v][c] <= gm.midi[v - 1][c])
