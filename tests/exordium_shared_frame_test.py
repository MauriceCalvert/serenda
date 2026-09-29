"""The exordium's shared-body frame (docs/Tier3_Design/nvoice_parts.md S10.6 item 120; the parts core's K10).

A voice that SHARES a body is seated in the planning band of the DEFAULT binding's first part
(`data/formations/_defaults.yaml`), read through the one Instrument builder the scoring uses -- never a literal
floor or an instrument file named in code (M011). A voice alone on its body keeps its own instrument's band.

Falsifiable: the organ consort's first part plans in a band of its own, so a per-part band (the rule item 120
refused: it moves every piece on the organ, piano and clavichord consorts) gives a different answer than the
frame on the organ.
"""
from __future__ import annotations

from common.domain import Scoring
from common.formation_binding import default_first_part
from common.testing.scoring_builders import a_consort_scoring, a_keyboard_scoring
from exordium.exordium_octave import shared_body_frame
from exordium.exordium_span_register import band, shares_body


def _first_part_band(scoring: Scoring) -> tuple[int, int]:
    assert scoring.formation is not None
    inst = scoring.assignments[scoring.formation.first_in_order()]
    return (inst.planning_low(), inst.planning_high())


def check_the_frame_is_the_default_bindings_first_part_band() -> None:
    """The frame is the planning band of the default binding's first part, as the scoring builds that part."""
    assert shared_body_frame() == _first_part_band(a_keyboard_scoring(voice_count=2))


def check_default_first_part_is_the_first_parts_row_and_body() -> None:
    """The reader returns the row that binds the formation's FIRST part, and the body that part rides."""
    row, body = default_first_part()
    scoring: Scoring = a_keyboard_scoring(voice_count=2)
    assert scoring.formation is not None
    first = scoring.formation.parts[scoring.formation.first_in_order()]
    assert (row.part, body) == (first.name, first.body)
    assert scoring.assignments[scoring.formation.first_in_order()].stem == row.instrument


def check_a_shared_body_voice_takes_the_frame_on_any_keyboard() -> None:
    """On the organ the two hands share one body, so both are seated in the frame, not in the organ's own band."""
    organ: Scoring = a_consort_scoring(consort="organ")
    assert _first_part_band(organ) != shared_body_frame(), "precondition: the organ plans in a band of its own"
    shares = shares_body(scoring=organ)
    assert all(shares.values()), shares
    assert {band(scoring=organ, shares=shares, voice=v) for v in organ.assignments} == {shared_body_frame()}


def check_an_own_body_voice_keeps_its_instruments_band() -> None:
    """Two players: each voice rides its own body and is seated in its own instrument's planning band."""
    duo: Scoring = a_consort_scoring(consort="flute_cello")
    shares = shares_body(scoring=duo)
    assert not any(shares.values()), shares
    for v, inst in duo.assignments.items():
        assert band(scoring=duo, shares=shares, voice=v) == (inst.planning_low(), inst.planning_high())
