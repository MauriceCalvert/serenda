"""Falsifiable tests for the canon's cells, spans and register band (finding #0136).

Three claims the canon rests on, each with the fixture that falsifies it:
  * the subject is re-barred so NO note straddles a barline (R016);
  * the body is whole ground cycles and NO cadence stamp (which would be music
    neither voice derived);
  * feasibility is octave-invariant, which is what lets the subject draw settle it
    on a notional band before the scoring is known (canon_band.notional_band).
"""

from fractions import Fraction

import pytest

from canon.canon_band import notional_band
from canon.canon_cells import bar_cells, cell_for_bar
from canon.canon_line import build_canon
from canon.canon_seat import band_ladder, slot_pc
from canon.canon_spans import canon_cycles, canon_grid, validate_canon_invariants
from common.domain import CadenceSpec
from common.domain_canon import CanonLock
from theory.grid_harmony import natural_scale_pcs, slot_at

_LOCK: CanonLock = CanonLock(distance_bars=4, interval_semitones=-12)
_GROUND: tuple[int, ...] = (1, 4, 5, 1)
_BAR: Fraction = Fraction(1)


def check_bar_cells_split_at_the_barline() -> None:
    """A note crossing a barline becomes two, so nothing straddles a span edge."""
    cells = bar_cells(degrees=[1, 2], durations=[Fraction(3, 4), Fraction(3, 4)],
                      bar_length=_BAR)
    assert cells == (((Fraction(3, 4), 1), (Fraction(1, 4), 2)),)


def check_cells_rotate_one_place_per_cycle() -> None:
    """The rotation is what makes the comes interleave with its model."""
    cells = bar_cells(degrees=[1, 2], durations=[Fraction(1), Fraction(1)],
                      bar_length=_BAR)
    got = [cell_for_bar(cells=cells, bar=b, distance_bars=4) for b in (1, 2, 5, 6)]
    assert got[0] != got[1] and got[0] == got[3] and got[1] == got[2]


def check_subject_shorter_than_a_bar_is_refused() -> None:
    """REJECT: no complete bar means no cell to spin."""
    with pytest.raises(AssertionError, match="shorter than one"):
        bar_cells(degrees=[1], durations=[Fraction(1, 2)], bar_length=_BAR)


def check_cycles_tile_the_body() -> None:
    """The body tiles in whole cycles; the coda is the final span (bars 21-22)."""
    cycles = canon_cycles(home_key="C", total_bars=22, ground=_GROUND)
    validate_canon_invariants(cycles=cycles, cadences=[], total_bars=22, ground_len=4)
    assert [c.start_bar for c in cycles] == [1, 5, 9, 13, 17, 21]


def check_a_cadence_stamp_is_refused() -> None:
    """REJECT: a stamped cadence is music neither voice derived (the coda is added
    notes, not a stamp)."""
    cycles = canon_cycles(home_key="C", total_bars=10, ground=_GROUND)
    stamp = CadenceSpec(bar=8, bars=2, local_key="C", cadence_type="PAC",
                        suspension=None, octaves={}, template="cadenza_finale")
    with pytest.raises(AssertionError, match="no cadence stamp"):
        validate_canon_invariants(cycles=cycles, cadences=[stamp], total_bars=10,
                                  ground_len=4)


def check_part_cycle_length_is_refused() -> None:
    """REJECT: a body that is not a whole number of cycles breaks the periodicity
    the comes depends on."""
    cycles = canon_cycles(home_key="C", total_bars=10, ground=_GROUND)
    with pytest.raises(AssertionError, match="whole number of ground cycles"):
        validate_canon_invariants(cycles=cycles, cadences=[], total_bars=12,
                                  ground_len=4)


def check_minor_dominant_raises_the_leading_tone_and_withdraws_its_natural() -> None:
    """A minor V offers the LEADING TONE and never its natural form beside it, so the
    canon has a real dominant and a cross-relation (the raised degree against its
    natural inside one slot) is impossible -- the comes inherits these exact classes."""
    cycles = canon_cycles(home_key="Am", total_bars=10, ground=_GROUND)
    grid = canon_grid(key_journey=[(1, "Am")], cycles=cycles, total_bars=10,
                      metre=(4, 4))
    dominant = slot_at(grid=grid, onset=Fraction(2))          # bar 3 = the ground's V
    natural_seventh: int = natural_scale_pcs(key="Am")[6]
    assert slot_pc(degree=7, slot=dominant) == (natural_seventh + 1) % 12
    ladder = band_ladder(band=(69, 81), slot=dominant)
    assert natural_seventh not in {p % 12 for p in ladder}


def check_major_slots_leave_every_degree_natural() -> None:
    """The raise is a MINOR-mode fact: a major ground raises nothing, so major canons
    are untouched by it."""
    cycles = canon_cycles(home_key="C", total_bars=10, ground=_GROUND)
    grid = canon_grid(key_journey=[(1, "C")], cycles=cycles, total_bars=10,
                      metre=(4, 4))
    dominant = slot_at(grid=grid, onset=Fraction(2))
    assert {slot_pc(degree=d, slot=dominant) for d in range(1, 8)} == set(
        natural_scale_pcs(key="C"))


def check_band_octave_shift() -> None:
    """Feasibility is octave-invariant: the same subject over a band an octave up
    yields the same line an octave up, note for note. canon_band.notional_band
    rests on this, so it is proved here rather than argued."""
    cycles = canon_cycles(home_key="C", total_bars=22, ground=_GROUND)
    grid = canon_grid(key_journey=[(1, "C")], cycles=cycles, total_bars=22,
                      metre=(4, 4))
    cells = bar_cells(degrees=[1, 5, 3, 2], durations=[Fraction(1, 4)] * 4,
                      bar_length=_BAR)
    low, high = notional_band(lock=_LOCK, home_key="C")
    kwargs = dict(cells=cells, grid=grid, lock=_LOCK, metre=(4, 4),
                  bar_length=_BAR, total_bars=22)
    here = build_canon(band=(low, high), **kwargs)
    up = build_canon(band=(low + 12, high + 12), **kwargs)
    assert here is not None and up is not None
    assert [n.pitch + 12 for n in here] == [n.pitch for n in up]
    assert [n.onset for n in here] == [n.onset for n in up]
