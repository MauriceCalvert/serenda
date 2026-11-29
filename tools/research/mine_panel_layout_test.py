"""tools/research/mine_panel_layout and its core, analysis.form.panel_layout (fingerprints W1, the layout
settle, LS1 facts 1-3).

No corpus is read. Every movement below is AUTHORED to make one rule falsifiable -- a held
arrival, the opening home area's three classes, the interior counts, the spread -- never
extracted from Bach and never from composed output. The must-reject cases are the two the
build plan names: a one-bar area is not held, and a run ending two bars before the first
arrival is not a transition.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from analysis.form.entry_population import Entry
from analysis.form.journey_stations import Area, areas_from_rows
from analysis.form.panel_layout import (OPENING_CLASSES, WorkLayout, exposition_end,
                                        held_arrivals, layout_of, pooled)
from analysis.io.corpus_provenance import CorpusStamp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_panel_layout as mpl  # noqa: E402

_BAR: Fraction = Fraction(1)          # 4/4: one whole note per bar
TRANSITION, UNDER_EXPOSITION, HOME_ONLY = OPENING_CLASSES


def _areas(*rows: tuple[int, int, str]) -> tuple[Area, ...]:
    return areas_from_rows(rows=list(rows))


def _entry(off_lo: Fraction, actuator: int) -> Entry:
    return Entry(off_lo=off_lo, actuator=actuator, role="subject", exact=True, in_sequence=False)


# A 20-bar movement in C: home 1-9, a ONE-bar G at 10, D minor 11-12, a ONE-bar F at 13, D minor
# again 14-15 (the key already held: no new arrival) and the return in C at 16-20.
_JOURNEY: tuple[Area, ...] = _areas(
    (1, 9, "C major"), (10, 10, "G major"), (11, 12, "D minor"), (13, 13, "F major"),
    (14, 15, "D minor"), (16, 20, "C major"))
# The exposition: voice 1 at bar 1, voice 2 at bar 2 (offset 1), voice 1 again at bar 4 (its
# SECOND statement, which must not move the exposition's end). Subject one bar: the end is at 2.
_EXACT: tuple[Entry, ...] = (_entry(Fraction(0), 1), _entry(Fraction(1), 2), _entry(Fraction(3), 1))


# ---- held arrivals --------------------------------------------------------------------------

def check_a_one_bar_area_is_not_held() -> None:
    """MUST REJECT: the one-bar G at bar 10 and the one-bar F at 13 are the detector's
    resolution, not modulations; D minor at 14 is the key already held, not a new arrival."""
    assert held_arrivals(areas=_JOURNEY) == (11, 16)


def check_a_first_held_area_away_from_home_is_an_arrival() -> None:
    """A one-bar opening home followed by a held G: the G is the first arrival."""
    assert held_arrivals(areas=_areas((1, 1, "C major"), (2, 5, "G major"),
                                      (6, 9, "C major"))) == (2, 6)


# ---- the opening home area ------------------------------------------------------------------

def _opening(*runs: tuple[int, int, int], subject: "Fraction | None" = _BAR,
             exact: tuple[Entry, ...] = _EXACT) -> tuple[tuple[int, str], ...]:
    return layout_of(areas=_JOURNEY, runs=runs, exact=exact, subject=subject,
                     bar_length=_BAR).opening


def check_a_run_ending_two_bars_before_the_arrival_is_not_a_transition() -> None:
    """MUST REJECT: the first arrival is bar 11. A run over 7-9 ends two bars before it and
    starts after the exposition (bar 2), so it stayed home; one over 8-10 ends on the bar
    before the arrival and one over 9-11 crosses it -- both transitions."""
    assert _opening((7, 3, -1)) == ((7, HOME_ONLY),)
    assert _opening((8, 3, -1)) == ((8, TRANSITION),)
    assert _opening((9, 3, -1)) == ((9, TRANSITION),)


def check_under_the_exposition_is_the_last_voice_s_first_statement() -> None:
    """Voice 2's first statement starts at offset 1 and ends at 2 (bar 3's start): a run at
    bar 2 lies under it, one at bar 3 does not. Voice 1's second statement (offset 3) is not
    the exposition -- read as one, it would put a bar-3 run under the exposition."""
    assert exposition_end(exact=_EXACT, subject=_BAR) == 2
    assert _opening((2, 3, -1)) == ((2, UNDER_EXPOSITION),)
    assert _opening((3, 3, -1)) == ((3, HOME_ONLY),)


def check_a_transition_needs_no_subject_but_nothing_else_is_guessed() -> None:
    """A transition is read off the arrival alone; any other opening run without a subject
    length REFUSES rather than defaulting to a class."""
    assert _opening((8, 3, -1), subject=None) == ((8, TRANSITION),)
    with pytest.raises(AssertionError, match="no subject length or no exact entry"):
        _opening((3, 3, -1), subject=None)
    with pytest.raises(AssertionError, match="no subject length or no exact entry"):
        _opening((3, 3, -1), exact=())


# ---- interior areas and the spread ------------------------------------------------------------

def check_interior_areas_are_all_but_the_first_and_the_last() -> None:
    """Held areas 1-10, 11-15, 16-20: one interior area. Runs at 3 (opening), 11 and 13
    (interior) and 17 (the last area) count 2 there and nowhere else."""
    layout = layout_of(areas=_JOURNEY, runs=((3, 3, -1), (11, 3, 3), (13, 3, -1), (17, 3, -1)),
                       exact=_EXACT, subject=_BAR, bar_length=_BAR)
    assert layout.areas == ((1, 10), (11, 15), (16, 20))
    assert layout.interior_runs == (2,)


def check_the_thirds_span_the_middle_and_far_point_bars() -> None:
    """The development span is bars 10-15 (G, D minor, F, D minor: every departure before the
    return), six bars in thirds of two: starts at 11 and 13 fall in the 1st and 2nd thirds, the
    exposition's run at 3 and the return's at 17 in none."""
    layout = layout_of(areas=_JOURNEY, runs=((3, 3, -1), (11, 3, 3), (13, 3, -1), (17, 3, -1)),
                       exact=_EXACT, subject=_BAR, bar_length=_BAR)
    assert layout.thirds == (1, 1, 0)


def check_a_movement_that_never_departs_refuses() -> None:
    with pytest.raises(AssertionError, match="no development to lay out"):
        layout_of(areas=_areas((1, 8, "C major"), (9, 9, "G major"), (10, 12, "C major")),
                  runs=(), exact=_EXACT, subject=_BAR, bar_length=_BAR)


def check_the_pool_counts_areas_classes_and_the_first_area() -> None:
    a = WorkLayout(areas=((1, 4), (5, 8), (9, 10), (11, 12)), interior_runs=(2, 0),
                   opening=((3, TRANSITION),), thirds=(1, 1, 0))
    b = WorkLayout(areas=((1, 2), (3, 6), (7, 9)), interior_runs=(1,),
                   opening=((1, UNDER_EXPOSITION), (2, TRANSITION)), thirds=(0, 0, 1))
    facts = pooled([a, b])
    assert facts["interior"] == {"areas": 3, "sequences_per_area": {0: 1, 1: 1, 2: 1}}
    assert facts["opening_home"] == {TRANSITION: 2, UNDER_EXPOSITION: 1, HOME_ONLY: 0,
                                     "transitions_per_work_max": 1}
    assert facts["spread"] == {"run_starts_by_third": [1, 1, 1], "first_area_runs": 3,
                               "interior_runs": 3, "first_area_bar_share": Fraction(8, 10)}


# ---- the artefact -----------------------------------------------------------------------------

def check_the_artefact_states_every_key_the_layout_reads() -> None:
    """The rendered YAML parses, and carries the keys the development's loader reads:
    `span_runs`, `held_areas.interior.sequences_per_area` (area_max) and
    `held_areas.opening_home.{home_only, transitions_per_work_max}` (the home rule)."""
    layout = WorkLayout(areas=((1, 4), (5, 8), (9, 12)), interior_runs=(1,),
                        opening=((3, TRANSITION),), thirds=(1, 0, 0))
    result = {"stamp": CorpusStamp(schema="canonical", db_label="canonical.db",
                                   derivations=("load@2.0.0@2026-09-21T16:14:30",)),
              "slice_name": "testslice", "n_works": 1, "per_work": {"BWV 1": layout},
              "refused": [], "raw_areas": [4, 1, 3, 4], "subjects": 1,
              "span_runs": {"D.sequence.down": {3: 2, 4: 1}, "D.solo": {1: 1}}}
    doc = yaml.safe_load(mpl.render(result=result))
    assert doc["span_runs"] == {"D.sequence.down": {3: 2, 4: 1}, "D.solo": {1: 1}}
    assert doc["held_areas"]["interior"]["sequences_per_area"] == {1: 1}
    assert doc["held_areas"]["opening_home"]["home_only"] == 0
    assert doc["held_areas"]["opening_home"]["transitions_per_work_max"] == 1
    assert doc["population"]["raw_one_bar_areas"] == 1
    assert Fraction(doc["spread"]["first_area_bar_share"]) == 1
    assert doc["per_work"]["BWV 1"]["opening"] == [[3, TRANSITION]]
