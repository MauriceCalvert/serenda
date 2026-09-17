# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Freeze a voice to a committed line's realised pitches (design S8, the layered cs2; the complex solve).

The library carries S and CS1 as `degrees + pitch_levels + alteration` -- a contour, not a seated line. To
solve a countersubject against them (nvoice_cs2_source.md sec 3.1) they are PINNED, not re-solved: their
attack pattern (law_rhythm), and cell by cell their diatonic `pos` and realised `midi`. The stored alteration
IS the slot's warrant (the line was realised through the same spelling table), so every frozen (pos, midi) is
in the cell's table in any octave by construction.

The OCTAVE is the only register decision, and the solve domain is register-neutral
(counterpoint.solve_register, counterpoint_solver_legal_set.md sec 20), so only the voices' ORDER decides it,
BEFORE the grid is built (the solve then gives each voice only the range its seat needs):

 * the top line is the transposition anchor: seated at its highest whole-octave placement inside the shared
   domain (`seat_top`), which leaves the domain below it for the lines it sits over;
 * a frozen line under it takes its highest placement that never sounds above the line over it, cell by cell
   (`seat_under`) -- the order the library pair was certified in.

Before sec 20 each line was centred on its own harpsichord hand, and the triple's S and CS1 shared the right
hand's centre: CS1 sounded above S on 59% of the 1-bar frame's 16ths, and CS2 was solved under that crossing.
"""

from dataclasses import dataclass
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


@dataclass(frozen=True)
class Seat:
    """A frozen line seated: per note its absolute diatonic position and realised MIDI, and per grid cell the
    MIDI sounding (the line fills the frame, so every cell sounds one of its notes)."""

    positions: tuple[int, ...]
    midis: tuple[int, ...]
    cell_midis: tuple[int, ...]

    @property
    def compass(self) -> tuple[int, int]:
        return min(self.midis), max(self.midis)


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


def _cells(durations: list[Fraction], unit: Fraction) -> list[int]:
    """Each note's length in grid cells, refused off the grid."""
    out: list[int] = []
    for dur in durations:
        cells: Fraction = dur / unit
        assert cells.denominator == 1 and cells > 0, f"frozen duration {dur} is off the {unit} grid"
        out.append(int(cells))
    return out


def _seat(*, positions: list[int], midis: list[int], lengths: list[int], octave: int) -> Seat:
    seated: list[int] = [m + _OCTAVE * octave for m in midis]
    return Seat(positions=tuple(p + _DIATONIC_OCTAVE * octave for p in positions), midis=tuple(seated),
                cell_midis=tuple(m for m, n in zip(seated, lengths) for _ in range(n)))


def seat_top(
    *, degrees: list[int], durations: list[Fraction], pitch_levels: list[int], alteration: list[int] | None,
    key: str, domain: tuple[int, int], unit: Fraction,
) -> Seat:
    """The top line at its highest whole-octave placement inside *domain*."""
    positions, midis = _octave_zero(degrees=degrees, pitch_levels=pitch_levels, alteration=alteration, key=key)
    fits: list[int] = placements(midis=midis, lo=domain[0], hi=domain[1])
    assert fits, (
        f"a line spanning MIDI {max(midis) - min(midis)} semitones fits the domain {domain} at no whole-octave "
        f"placement; the register-neutral domain (counterpoint.solve_register) is too narrow for it")
    return _seat(positions=positions, midis=midis, lengths=_cells(durations, unit), octave=fits[-1])


def seat_under(
    *, degrees: list[int], durations: list[Fraction], pitch_levels: list[int], alteration: list[int] | None,
    key: str, domain: tuple[int, int], unit: Fraction, above: Seat,
) -> Seat:
    """A frozen line at its highest whole-octave placement inside *domain* that never sounds above *above* in any
    cell, or a refusal naming the order it cannot keep."""
    positions, midis = _octave_zero(degrees=degrees, pitch_levels=pitch_levels, alteration=alteration, key=key)
    lengths: list[int] = _cells(durations, unit)
    assert sum(lengths) == len(above.cell_midis), (
        f"a frozen line of {sum(lengths)} cells cannot sit under one of {len(above.cell_midis)}: both fill the frame")
    uncrossed: list[Seat] = [
        seat for seat in (_seat(positions=positions, midis=midis, lengths=lengths, octave=k)
                          for k in placements(midis=midis, lo=domain[0], hi=domain[1]))
        if all(low <= high for low, high in zip(seat.cell_midis, above.cell_midis))]
    assert uncrossed, (
        f"the frozen line cannot sit under the line above it at any whole-octave placement inside {domain}; the "
        f"pair was certified uncrossed, so the domain (counterpoint.solve_register) is too narrow for it")
    return uncrossed[-1]


def add_frozen_voice(gm: GridModel, v: int, *, durations: list[Fraction], seat: Seat) -> None:
    """Pin voice *v* to a seated committed line: its attack pattern, then its `pos`/`midi` at each attack cell
    (sustains carry from _bind_spelling). The line fills the frame exactly -- the same budget-exact contract as
    law_rhythm's draw."""
    lo, hi = gm.frame.voice_ranges[v]
    assert lo <= min(seat.midis) and max(seat.midis) <= hi, (
        f"voice {v}'s seat {seat.compass} lies outside its range [{lo}, {hi}]")
    add_attack_pattern(gm=gm, v=v, durations=durations)
    m: cp_model.CpModel = gm.model
    cell: int = 0
    for pos, midi, length in zip(seat.positions, seat.midis, _cells(durations, gm.geom.unit)):
        m.add(gm.pos[v][cell] == pos)
        m.add(gm.midi[v][cell] == midi)
        cell += length
