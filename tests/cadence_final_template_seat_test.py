"""The template final's joint octave certificate uses the sounded suspension."""
from dataclasses import replace

import pytest

from cadence.cadence_renderer import render_cadence
from checker.piece_checker_proximity import check_masked_resolutions as masked_resolutions
from common.constants import CADENCE_SLOT_FINAL
from common.domain import CadenceSpec, Note
from planner.cadence_final_template_seat import seat_final_template
from tests.formal_planner_fixtures import TEMPLATES, make_scoring

_METRE = (4, 4)


def _spec() -> CadenceSpec:
    return CadenceSpec(bar=2, bars=2, cadence_type="PAC", local_key="Dm", suspension="7-6",
                       octaves={0: [4, 3, 4], 1: [3, 3, 3]}, template="final_neighbour", slot=CADENCE_SLOT_FINAL)


def _render(spec: CadenceSpec) -> dict[int, list[Note]]:
    notes = render_cadence(spec=spec, metre=_METRE, templates_path=TEMPLATES)
    return {voice: [n for n in notes if n.voice == voice] for voice in spec.octaves}


def check_the_stamped_close_moves_the_soprano_and_keeps_the_grounded_bass() -> None:
    spec = _spec()
    assert masked_resolutions(_render(spec))
    seated = seat_final_template(spec=spec, metre=_METRE, templates_path=TEMPLATES, scoring=make_scoring())
    assert seated.octaves == {0: [5, 4, 5], 1: spec.octaves[1]}
    assert not masked_resolutions(_render(seated))
    assert seat_final_template(spec=seated, metre=_METRE, templates_path=TEMPLATES, scoring=make_scoring()) is seated


def check_a_close_with_no_clean_seat_reports_its_masked_resolution() -> None:
    scoring = make_scoring()
    upper, bass = scoring.assignments.values()
    narrow = replace(scoring, assignments={
        0: replace(upper, sounding_low=60, sounding_high=64),
        1: replace(bass, sounding_low=50, sounding_high=57),
    })
    with pytest.raises(AssertionError, match=r"final cadence 'final_neighbour' in Dm at bar 2: no clean octave seating"):
        seat_final_template(spec=_spec(), metre=_METRE, templates_path=TEMPLATES, scoring=narrow)
