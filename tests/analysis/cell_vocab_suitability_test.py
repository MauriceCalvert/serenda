"""Falsifiable checks for the prelude-figure suitability selection
(`analysis.device.extract_cell_vocab.is_prelude_suitable` + its two measures).

Suitability is a SELECTION over mined cells: a prelude figure RUNS (dense, short-valued) and
PERVADES its source. Three floors -- density, short-note fraction, coverage -- each with a fixture
it MUST reject, plus the regression guard that every one of the four exemplar cells the floors were
grounded on (BWV 846/847/850/872) is admitted. If a floor stops rejecting its fixture, or a change
drops a known-good cell, a check here fails.
"""
from fractions import Fraction

from analysis.device.extract_cell_vocab import MinedCell
from analysis.device.prelude_suitability import (
    cell_density,
    cell_longest_note_fraction,
    cell_short_fraction,
    is_prelude_suitable,
)


def _cell(intervals, durations, coverage, *, metre="4/4") -> MinedCell:
    """A MinedCell carrying only what suitability reads (intervals/durations/metre/coverage); the
    provenance fields are filler. `durations` are strings parsed to Fraction, one per note."""
    durs = tuple(Fraction(d) for d in durations)
    assert len(durs) == len(intervals) + 1, "one duration per note (len intervals + 1)"
    return MinedCell(
        catalog_number="test", ordinal=1, title="t", mode="major", metre=metre,
        intervals=tuple(intervals), durations=durs, bars=8, coverage=coverage,
        anchor_degrees={})


# The four exemplars the floors were measured on -- their real intervals/durations/coverage.
_EXEMPLARS = {
    "846": _cell([2, 3, -5, 2, 3], ["1/16"] * 5 + ["3/16"], 0.914),
    "847": _cell([-3, -1, 1, -2, 2, -1, 1], ["1/16"] * 8, 0.487),
    "850": _cell([-2, 1, 1, -5, 2, -1, -1, 1, 2, 1, 1, -6, 6, -1, -1], ["1/16"] * 16, 0.229),
    "872": _cell([-1, 1, -2, 3, -1, 1, -3],
                 ["1/16", "1/16", "1/16", "5/16", "1/16", "1/16", "1/16", "5/16"], 0.529),
}


def check_all_four_exemplars_are_suitable():
    """Regression guard: the selection must keep every cell the current pool already relies on."""
    for name, cell in _EXEMPLARS.items():
        assert is_prelude_suitable(cell), f"exemplar BWV {name} was wrongly rejected"


def check_density_measure():
    """notes-per-bar is metre-normalised: 850 (16 x 1/16, full bar) is 16; 846 (6 notes, half bar)
    is 12; 872 (8 notes, full bar) is exactly the floor at 8."""
    assert cell_density(_EXEMPLARS["850"]) == 8.0 * 2      # 16 notes/bar
    assert cell_density(_EXEMPLARS["846"]) == 12.0
    assert cell_density(_EXEMPLARS["872"]) == 8.0


def check_short_fraction_measure():
    assert cell_short_fraction(_EXEMPLARS["847"]) == 1.0   # all sixteenths
    assert cell_short_fraction(_EXEMPLARS["872"]) == 0.75  # six of eight


def check_slow_cell_is_rejected():
    """Below the density floor: four quarter-notes fill a 4/4 bar -> 4 notes/bar. A chorale's held
    cell tiles, but does not RUN, so it is not a prelude figure."""
    slow = _cell([2, -1, 2], ["1/4", "1/4", "1/4", "1/4"], 0.90)
    assert cell_density(slow) == 4.0
    assert not is_prelude_suitable(slow)


def check_dense_but_long_valued_cell_is_rejected():
    """Meets the density floor (8 notes/bar) but every note is an eighth -> short-fraction 0.0. A
    running-eighths figure is not the sixteenth-note perpetual motion a prelude wants."""
    eighths = _cell([1] * 7, ["1/8"] * 8, 0.90)
    assert cell_density(eighths) == 8.0
    assert cell_short_fraction(eighths) == 0.0
    assert not is_prelude_suitable(eighths)


def check_opening_gesture_is_rejected():
    """A dense running figure that pervades only 6% of its source (a toccata flourish, BWV 565-like)
    clears the 8-bar count but is not the movement's identity -- below the coverage floor."""
    flourish = _cell([-2, 1, 1, -5, 2, -1, -1, 1, 2, 1, 1, -6, 6, -1, -1], ["1/16"] * 16, 0.06)
    assert cell_density(flourish) == 16.0
    assert not is_prelude_suitable(flourish)


def check_held_note_cell_is_rejected():
    """A note lasting half the bar or more is a pause, not a run -- reject even when the rest of the
    figure is dense sixteenths (a chorale/adagio melisma, BWV 362-like). Isolates the held-note
    floor: this fixture clears density, short-fraction and coverage, and fails only on the held note."""
    held = _cell([-1, 3, -1, 1, 1, -1, -1, -1], ["1/16"] * 8 + ["1/2"], 0.30)
    assert cell_density(held) >= 8.0 and cell_short_fraction(held) >= 0.6
    assert cell_longest_note_fraction(held) == Fraction(1, 2)
    assert not is_prelude_suitable(held)


def check_exemplar_long_note_survives_the_held_rule():
    """872's longest note (5/16) is under half a 4/4 bar, so the ear-approved figure is kept."""
    assert cell_longest_note_fraction(_EXEMPLARS["872"]) == Fraction(5, 16)
    assert is_prelude_suitable(_EXEMPLARS["872"])


def check_coverage_floor_is_inclusive():
    """Exactly at the 0.15 coverage floor is admitted (>=), one hair below is not."""
    at = _cell([-1, 1, -1, -1, 1, -1, 1], ["1/16"] * 8, 0.15)
    below = _cell([-1, 1, -1, -1, 1, -1, 1], ["1/16"] * 8, 0.14)
    assert is_prelude_suitable(at)
    assert not is_prelude_suitable(below)
