"""`panel_layout.classifiable` (design_fortspinnung.md S8.9): a movement whose opening home area holds a NON-transition run
can be classed only with exact entries and a subject length -- the panel-layout mine MUST REFUSE it without them (and
record it, as the entry-spacing mine does); a transition, or a movement with both, is admitted.
"""
from fractions import Fraction

from analysis.form.entry_population import Entry
from analysis.form.journey_stations import Area
from analysis.form.panel_layout import classifiable

# Home C major for bars 1-6, then a held arrival in G at bar 7 (MODULATE_MIN_BARS or more bars).
_AREAS: tuple[Area, ...] = (Area(bar_lo=1, bar_hi=6, pc=0, mode="major", distance=0),
                            Area(bar_lo=7, bar_hi=12, pc=7, mode="major", distance=1))
_ENTRY: Entry = Entry(off_lo=Fraction(0), actuator=1, role="S", exact=True, in_sequence=False)


def check_a_non_transition_opening_run_without_a_subject_is_refused() -> None:
    run = ((2, 3, -1),)   # bars 2-4, ending before the bar-7 arrival: not a transition
    assert not classifiable(areas=_AREAS, runs=run, exact=(), subject=None)
    assert not classifiable(areas=_AREAS, runs=run, exact=(_ENTRY,), subject=None)
    assert not classifiable(areas=_AREAS, runs=run, exact=(), subject=Fraction(1))


def check_a_transition_or_a_measured_subject_is_classified() -> None:
    transition = ((4, 3, -1),)   # bars 4-6 reach the bar before the arrival
    assert classifiable(areas=_AREAS, runs=transition, exact=(), subject=None)
    assert classifiable(areas=_AREAS, runs=((2, 3, -1),), exact=(_ENTRY,), subject=Fraction(1))
    assert classifiable(areas=_AREAS, runs=((9, 3, -1),), exact=(), subject=None), "no run in the opening area"
