"""Falsifiable tests for the subject->spun-cell adapter (cell_from_subject_pair).

The adapter reduces a generated subject's KOPFMOTIV to the GestureCell the spun_gesture
renderer eats: intervals = consecutive diffs of subject_pitch_levels[:kopfmotiv_end]
(NOT subject_degrees, which octave-wraps), durations = subject_durations[:kopfmotiv_end].
Each check ships a fixture a naive or mis-built adapter would get wrong.
"""
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_pair, a_zones
from figuration.melody_core.head_from_subject import (
    cell_from_subject_pair,
    kopfmotiv_seats,
    spin_model_from_subject_pair,
)

_Q: Fraction = Fraction(1, 4)


def check_cell_is_the_kopfmotiv_pitch_level_diffs():
    """The cell's intervals are the consecutive diffs of the kopfmotiv's pitch levels,
    its durations the kopfmotiv's durations (len == intervals + 1). Falsifiable: a whole
    -subject reduction, or one off-by-one on the zone boundary, gives a different shape."""
    pair = a_pair(
        subject_degrees=[1, 3, 2, 5],
        subject_pitch_levels=[0, 2, 1, 4],
        subject_durations=[_Q, _Q, _Q, _Q],
        zones=a_zones(kopfmotiv_end=3),
    )
    cell = cell_from_subject_pair(pair)
    assert cell.intervals == (2, -1), cell.intervals          # diffs of [0, 2, 1]
    assert cell.durations == (_Q, _Q, _Q), cell.durations     # first 3 durations
    assert len(cell.durations) == len(cell.intervals) + 1


def check_reads_pitch_levels_not_degrees():
    """Across the octave the DEGREE wraps (7 -> 1 looks like a sixth DOWN) while the pitch
    level rises a single step. The adapter must read pitch_levels, so a rising step-across
    -the-octave kopfmotiv yields (+1), never the degree-diff (-6). Falsifiable: a degree
    -based adapter returns (-6)."""
    pair = a_pair(
        subject_degrees=[7, 1],           # degree wraps across the octave
        subject_pitch_levels=[0, 1],      # but the line rises one diatonic step
        subject_durations=[_Q, _Q],
        zones=a_zones(kopfmotiv_end=2),
    )
    cell = cell_from_subject_pair(pair)
    assert cell.intervals == (1,), cell.intervals


def check_rejects_single_note_kopfmotiv():
    """A one-note kopfmotiv carries no interval -- no spinnable shape. Rejected at source.
    Falsifiable: proves the >= 2 guard bites."""
    pair = a_pair(zones=a_zones(kopfmotiv_end=1))
    with pytest.raises(AssertionError, match="at least 2"):
        cell_from_subject_pair(pair)


def check_rejects_kopfmotiv_wider_than_reach_budget():
    """A kopfmotiv whose diatonic reach exceeds the spun-seat budget (5) would overflow the
    compass and make the seat throw with no fallback -- so it is rejected HERE with a
    fix-naming message. Falsifiable: proves the reach cap bites (span of 6)."""
    pair = a_pair(
        subject_degrees=[1, 1],
        subject_pitch_levels=[0, 6],      # a diatonic seventh -- reach 6 > 5
        subject_durations=[_Q, _Q],
        zones=a_zones(kopfmotiv_end=2),
    )
    with pytest.raises(AssertionError, match="reach"):
        cell_from_subject_pair(pair)


def check_kopfmotiv_seats_accepts_in_budget_rejects_over_reach():
    """kopfmotiv_seats is the NON-throwing seatability pre-check the fortspinnung draw uses
    (#0164): True at the budget boundary (reach 5, a diatonic sixth), False one step wider
    (reach 6, a seventh) -- the exact pair cell_from_subject_pair throws on. Falsifiable: a
    check that ignored reach, or was off-by-one on the cap, would seat the reach-6 pair."""
    at_budget = a_pair(
        subject_pitch_levels=[0, 5],      # reach 5 == the cap
        subject_durations=[_Q, _Q], zones=a_zones(kopfmotiv_end=2),
    )
    over_reach = a_pair(
        subject_pitch_levels=[0, 6],      # reach 6 > cap -- the pair cell_from_subject_pair rejects
        subject_durations=[_Q, _Q], zones=a_zones(kopfmotiv_end=2),
    )
    assert kopfmotiv_seats(pair=at_budget) is True
    assert kopfmotiv_seats(pair=over_reach) is False


def check_rejects_arrays_shorter_than_kopfmotiv():
    """A pair whose parallel arrays do not cover its declared kopfmotiv_end is malformed;
    rejected rather than silently truncating the cell. Falsifiable: proves the length guard
    bites (4-note arrays, kopfmotiv_end 6)."""
    pair = a_pair(
        subject_degrees=[1, 2, 3, 1],
        subject_pitch_levels=[0, 1, 2, 0],
        subject_durations=[_Q, _Q, _Q, _Q],
        zones=a_zones(kopfmotiv_end=6, fortspinnung_end=6, kadenz_end=6),
    )
    with pytest.raises(AssertionError, match="too short"):
        cell_from_subject_pair(pair)


def check_default_pair_yields_a_valid_spinnable_cell():
    """The default fixture pair reduces to a real, rhythm-coupled cell the renderer can spin
    (non-empty intervals, durations == intervals + 1, reach in budget). Falsifiable: an
    adapter that dropped the last duration or emitted empty intervals fails the invariant."""
    cell = cell_from_subject_pair(a_pair())
    assert cell.intervals, cell.intervals
    assert len(cell.durations) == len(cell.intervals) + 1, (cell.intervals, cell.durations)


# --- spin_model_from_subject_pair (the WHEEL's fort-zone spin model, design 4.1) ---


def check_spin_model_is_the_joining_interval_plus_fort_zone():
    """The spin model reads pitch_levels[kopfmotiv_end-1 : fortspinnung_end]: the joining
    interval OUT of the head plus the whole fort zone, so the first wheel note threads out
    of the head. Falsifiable: a model starting at kopfmotiv_end (no joining interval), or
    reading the kadenz, gives a different shape."""
    pair = a_pair(
        subject_pitch_levels=[0, 2, 1, 3, 2, 0],
        subject_durations=[_Q] * 6,
        zones=a_zones(kopfmotiv_end=2, fortspinnung_end=5, kadenz_end=6),
    )
    model = spin_model_from_subject_pair(pair)
    # levels[1:5] = [2, 1, 3, 2] -> diffs (-1, +2, -1); first diff is the joining interval
    # (levels[2]-levels[1] = the head->fort seam).
    assert model.intervals == (-1, 2, -1), model.intervals
    assert model.durations == (_Q, _Q, _Q, _Q), model.durations
    assert len(model.durations) == len(model.intervals) + 1


def check_spin_model_length_varies_with_the_subject():
    """The model's length tracks the fort zone -- longer than a bare 2-3-note kopfmotiv
    cell, so the wheel is not a near-fixed tiny incipit. Falsifiable: a fixed-length
    reduction gives the same length for a longer zone."""
    short = spin_model_from_subject_pair(a_pair(
        subject_pitch_levels=[0, 1, 2, 0],
        subject_durations=[_Q] * 4,
        zones=a_zones(kopfmotiv_end=2, fortspinnung_end=4, kadenz_end=4),
    ))
    long = spin_model_from_subject_pair(a_pair(
        subject_pitch_levels=[0, 1, 2, 1, 3, 2, 4, 3],
        subject_durations=[_Q] * 8,
        zones=a_zones(kopfmotiv_end=2, fortspinnung_end=8, kadenz_end=8),
    ))
    assert len(long.intervals) > len(short.intervals), (
        len(short.intervals), len(long.intervals))


def check_degenerate_fort_zone_concatenates_km_and_fort():
    """A 1-note fort zone (fortspinnung_end - kopfmotiv_end == 1) falls back to KM+fort
    (from pitch level 0) rather than crashing the seed -- still subject material, still
    deterministic. Falsifiable: proves the degenerate path yields the km+fort concatenation,
    not an empty/one-note model or a throw."""
    pair = a_pair(
        subject_pitch_levels=[0, 1, 3, 2],
        subject_durations=[_Q] * 4,
        zones=a_zones(kopfmotiv_end=2, fortspinnung_end=3, kadenz_end=4),
    )
    model = spin_model_from_subject_pair(pair)
    # degenerate -> lo=0, levels[0:3] = [0, 1, 3] -> diffs (1, 2)
    assert model.intervals == (1, 2), model.intervals
    assert len(model.durations) == 3, model.durations


def check_zero_note_fort_zone_still_concatenates():
    """A 0-note fort zone (fortspinnung_end == kopfmotiv_end) also concatenates KM+fort.
    Falsifiable: an empty slice would yield no interval and throw the last-resort guard."""
    model = spin_model_from_subject_pair(a_pair(
        subject_pitch_levels=[0, 2, 3, 1],
        subject_durations=[_Q] * 4,
        zones=a_zones(kopfmotiv_end=3, fortspinnung_end=3, kadenz_end=4),
    ))
    assert model.intervals == (2, 1), model.intervals   # levels[0:3] diffs


def check_rejects_over_reach_fort_zone():
    """A fort zone whose contour reach exceeds the sanity budget (12, ~two octaves) is a
    corrupt pitch-level array, rejected at source with a fix-naming message. (The spun_thread
    renderer is compass-safe for any in-budget reach via the ladder clamp, so the cap is a
    defensive sanity bound, wider than the spun_gesture kopfmotiv cap.) Falsifiable: proves
    the sanity cap bites (a two-octave-plus span, reach 15)."""
    pair = a_pair(
        subject_pitch_levels=[0, 0, 15, 0],
        subject_durations=[_Q] * 4,
        zones=a_zones(kopfmotiv_end=2, fortspinnung_end=4, kadenz_end=4),
    )
    with pytest.raises(AssertionError, match="sanity budget"):
        spin_model_from_subject_pair(pair)


def check_rejects_fort_zone_too_short_for_any_interval():
    """fortspinnung_end < 2 leaves no km+fort interval; rejected, not silently empty.
    Falsifiable: proves the >= 2 guard bites."""
    pair = a_pair(
        subject_pitch_levels=[0, 1],
        subject_durations=[_Q, _Q],
        zones=a_zones(kopfmotiv_end=1, fortspinnung_end=1, kadenz_end=2),
    )
    with pytest.raises(AssertionError, match="at least 2 notes"):
        spin_model_from_subject_pair(pair)


def check_rejects_arrays_shorter_than_fort_zone():
    """A pair whose arrays do not cover its declared fortspinnung_end is malformed;
    rejected rather than silently truncating. Falsifiable: 4-note arrays, fortspinnung_end 6."""
    pair = a_pair(
        subject_pitch_levels=[0, 1, 2, 0],
        subject_durations=[_Q, _Q, _Q, _Q],
        zones=a_zones(kopfmotiv_end=2, fortspinnung_end=6, kadenz_end=6),
    )
    with pytest.raises(AssertionError, match="too short"):
        spin_model_from_subject_pair(pair)
