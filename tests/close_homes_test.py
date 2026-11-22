"""A retrieved final's per-line close reads the parts' DRAWN homes (O.1c).

Falsifiers: the organ trio's drawn homes come back per part; REJECT the empty default on a formation that draws homes
(an omission at a call site), and accept it on one that draws none.
"""
import pytest

from cadence.close_homes import close_home_centres
from common.domain_part_homes import NO_HOMES
from driver_scoring import scoring_from_formation
from mix.consort import load_consort_binding
from planner.part_home_draw import draw_part_homes


def check_the_organ_trio_closes_on_its_drawn_homes() -> None:
    scoring = scoring_from_formation(load_consort_binding("organ", voice_count=3, layout="trio"))
    homes = draw_part_homes(scoring=scoring, seed=2)
    assert close_home_centres(scoring=scoring, homes=homes) == {h.part: h.centre for h in homes.homes}
    assert set(close_home_centres(scoring=scoring, homes=homes)) == {0, 1, 2}


def check_the_empty_default_is_refused_where_homes_are_drawn() -> None:
    with pytest.raises(AssertionError, match="draws homes for parts"):
        close_home_centres(scoring=scoring_from_formation(load_consort_binding("organ", voice_count=3, layout="trio")), homes=NO_HOMES)


def check_the_empty_default_stands_where_no_home_is_drawn() -> None:
    assert close_home_centres(scoring=scoring_from_formation(load_consort_binding("wind_trio", voice_count=3)), homes=NO_HOMES) == {}
