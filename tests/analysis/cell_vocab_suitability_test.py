"""Falsifiable checks for the prelude-figure suitability selection
(`analysis.device.prelude_suitability.is_prelude_suitable` + its two measures).

Suitability is a light, CURRENCY-AGNOSTIC selection over mined cells: a prelude figure PERVADES its
source (coverage) and does not STALL on one held note, at any governing currency (finding 0330,
operator ruling 2026-08-25). Two floors each carry a fixture they MUST reject; the density floor is a
junk-fragment guard with its own reject fixture; and the key REGRESSION-REVERSAL guard is that a real
8th-governed figure (which the old exemplar-tuned floors wrongly rejected) is now admitted, alongside
the four perpetual-16th exemplars.
"""
from fractions import Fraction

from analysis.device.extract_cell_vocab import MinedCell
from analysis.device.prelude_suitability import (
    cell_density,
    cell_longest_note_fraction,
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


# The four perpetual-16th exemplars: still admitted (a regression guard the new floors keep).
_EXEMPLARS = {
    "846": _cell([2, 3, -5, 2, 3], ["1/16"] * 5 + ["3/16"], 0.914),
    "847": _cell([-3, -1, 1, -2, 2, -1, 1], ["1/16"] * 8, 0.487),
    "850": _cell([-2, 1, 1, -5, 2, -1, -1, 1, 2, 1, 1, -6, 6, -1, -1], ["1/16"] * 16, 0.229),
    "872": _cell([-1, 1, -2, 3, -1, 1, -3],
                 ["1/16", "1/16", "1/16", "5/16", "1/16", "1/16", "1/16", "5/16"], 0.529),
}


def check_all_four_exemplars_are_suitable():
    """Regression guard: the selection must keep every 16th cell the pool already relies on."""
    for name, cell in _EXEMPLARS.items():
        assert is_prelude_suitable(cell), f"exemplar BWV {name} was wrongly rejected"


def check_real_eighth_figure_is_admitted():
    """The reversal finding 0330 demands: a real 8th-governed prelude figure -- six eighth-notes over
    a 3/4 bar (BWV 875/930-like), governing currency an eighth, short_fraction 0 -- IS a prelude
    figure and must now be admitted. The old `short_fraction >= 0.6` floor rejected exactly this."""
    eighths = _cell([2, -1, 2, -1, 2], ["1/8"] * 6, 0.30, metre="3/4")
    assert cell_density(eighths) == 6.0
    assert is_prelude_suitable(eighths)


def check_held_note_eighth_figure_survives():
    """BWV 999, the C-minor Little Prelude: its cell holds a note ~2/3 of the bar (0.67). The old
    held-note floor (1/2) rejected it; the corpus-grounded floor (3/4) keeps it."""
    little = _cell([2, 2, -4], ["1/8", "1/8", "1/8", "1/2"], 0.90, metre="3/4")
    assert cell_longest_note_fraction(little) == Fraction(2, 3)
    assert is_prelude_suitable(little)


def check_density_measure():
    """notes-per-bar is metre-normalised: 850 (16 x 1/16, full bar) is 16; 846 (6 notes, half bar)
    is 12; 872 (8 notes, full bar) is 8."""
    assert cell_density(_EXEMPLARS["850"]) == 8.0 * 2      # 16 notes/bar
    assert cell_density(_EXEMPLARS["846"]) == 12.0
    assert cell_density(_EXEMPLARS["872"]) == 8.0


def check_two_note_fragment_is_rejected():
    """Below the density floor: two half-notes fill a 4/4 bar -> 2 notes/bar. A degenerate fragment,
    not a running figure -- the junk-fragment guard rejects it."""
    fragment = _cell([2], ["1/2", "1/2"], 0.90)
    assert cell_density(fragment) == 2.0
    assert not is_prelude_suitable(fragment)


def check_slow_quarter_figure_is_admitted():
    """Currency-agnostic: four quarter-notes over a 4/4 bar -> 4 notes/bar, above the density floor.
    A quarter-governed prelude figure is real (7 of 46 in the corpus); the DRAW, not this filter,
    decides which currency a piece uses, so the pool must carry it."""
    quarters = _cell([2, -1, 2], ["1/4", "1/4", "1/4", "1/4"], 0.90)
    assert cell_density(quarters) == 4.0
    assert is_prelude_suitable(quarters)


def check_opening_gesture_is_rejected():
    """A dense running figure that pervades only 6% of its source (a toccata flourish, BWV 565-like)
    clears the 8-bar mine count but is not the movement's identity -- below the coverage floor."""
    flourish = _cell([-2, 1, 1, -5, 2, -1, -1, 1, 2, 1, 1, -6, 6, -1, -1], ["1/16"] * 16, 0.06)
    assert cell_density(flourish) == 16.0
    assert not is_prelude_suitable(flourish)


def check_stalled_cell_is_rejected():
    """A note lasting 3/4 of the bar or more is a stall, not a run -- reject even when the rest is
    dense (a chorale/adagio melisma). Isolates the held-note floor: this fixture clears density and
    coverage and fails only on the held note."""
    stalled = _cell([-1, 3, -1], ["1/16"] * 3 + ["3/4"], 0.30)
    assert cell_density(stalled) >= 3.0
    assert cell_longest_note_fraction(stalled) == Fraction(3, 4)
    assert not is_prelude_suitable(stalled)


def check_sub_sixteenth_cell_is_rejected():
    """Off the 1/16 compose grid: a figure whose finest note is a 1/32 has no engraveable place, so it
    is refused here rather than clamped downstream (operator ruling 2026-08-25). Clears density,
    coverage and the held-note rule; fails only the grid floor."""
    demis = _cell([1, -1, 1, -1, 1, -1, 1], ["1/32"] * 8, 0.90)
    assert cell_density(demis) >= 3.0
    assert not is_prelude_suitable(demis)


def check_coverage_floor_is_inclusive():
    """Exactly at the 0.15 coverage floor is admitted (>=), one hair below is not."""
    at = _cell([-1, 1, -1, -1, 1, -1, 1], ["1/16"] * 8, 0.15)
    below = _cell([-1, 1, -1, -1, 1, -1, 1], ["1/16"] * 8, 0.14)
    assert is_prelude_suitable(at)
    assert not is_prelude_suitable(below)
