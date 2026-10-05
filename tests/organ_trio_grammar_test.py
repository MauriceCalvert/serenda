"""The organ trio's own development grammar (design_fortspinnung.md S8.8-S8.9, his rulings 2026-10-05).

- `brief_slice.journey_slice`: the key journey's slice is the genre's `journey_shape:`, else its `device_grammar:` --
  MUST REJECT a path for either, and must not let the device grammar override a named journey shape;
- `panel_layout.classifiable`: a movement whose opening home area holds a NON-transition run can be classed only with
  exact entries and a subject length -- MUST REJECT it without them; a transition, or a movement with both, is admitted;
- the organ trio genre names its slices and its length as ruled.
"""
from fractions import Fraction

import pytest
import yaml

from analysis.form.entry_population import Entry
from analysis.form.journey_stations import Area
from analysis.form.panel_layout import classifiable
from brief.brief_slice import journey_slice
from common.constants_root import _ROOT

# Home C major for bars 1-6, then a held arrival in G at bar 7 (MODULATE_MIN_BARS or more bars).
_AREAS: tuple[Area, ...] = (Area(bar_lo=1, bar_hi=6, pc=0, mode="major", distance=0),
                            Area(bar_lo=7, bar_hi=12, pc=7, mode="major", distance=1))
_ENTRY: Entry = Entry(off_lo=Fraction(0), actuator=1, role="S", exact=True, in_sequence=False)


def check_the_journey_slice_defaults_to_the_device_grammar() -> None:
    assert journey_slice(merged={"device_grammar": "inventions"}) == "inventions"
    assert journey_slice(merged={}) == ""


def check_a_named_journey_shape_wins_over_the_device_grammar() -> None:
    assert journey_slice(merged={"device_grammar": "organ_trios", "journey_shape": "inventions"}) == "inventions"


@pytest.mark.parametrize("bad", ["../inventions", "a/b", "a\\b", ".."])
def check_a_journey_shape_naming_a_path_is_refused(bad: str) -> None:
    with pytest.raises(AssertionError, match="journey_shape"):
        journey_slice(merged={"device_grammar": "inventions", "journey_shape": bad})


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


def check_the_organ_trio_names_its_slices_and_its_length_as_ruled() -> None:
    genre: dict = yaml.safe_load((_ROOT / "data" / "genres" / "organ_trio.yaml").read_text(encoding="utf-8"))
    assert (genre["device_grammar"], genre["journey_shape"], genre["body_bars_range"]) == (
        "organ_trios", "inventions", [40, 50])
    assert (_ROOT / "data" / "grammars" / "device_schedule" / "organ_trios.yaml").is_file()
