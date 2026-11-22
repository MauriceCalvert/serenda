"""The close as ONE body (toccata_implement.md S4h.3): a formation whose separate players sound on one keyboard draws its
3-4-line retrieved close on the one-body row (Bach's spacing, one shared seat), as a hand-spanned body does; separate
instruments keep the per-line row, and a formation stating it over two instruments is refused."""
import dataclasses
from fractions import Fraction

import pytest

from cadence.cadence_retrieval import draw_retrieved_final
from common.close_order import close_body_reach, close_compasses, close_one_body
from common.constants import CLOSE_ROW_ACTUATOR_VOICES, CLOSE_ROW_KEYBOARD_VOICES
from common.domain import Scoring
from driver_scoring import scoring_from_formation
from mix.consort import load_consort_binding


def _scoring(consort: str, layout: str | None = None) -> Scoring:
    return scoring_from_formation(load_consort_binding(consort, voice_count=4, layout=layout))


@pytest.mark.parametrize("consort, layout, one_body, hands", [
    ("harpsichord", "four_hands", True, True),     # one player's hand-spanned body
    ("harpsichord", "four_fixed", False, False),    # fixed-hands formation without a one-body close override
    ("recorder_quartet", None, False, False),     # four instruments
    ("harpsichord", "four_duo", False, False),    # two harpsichords: one stem, two keyboards
])
def check_which_closes_are_one_body(consort: str, layout: str | None, one_body: bool, hands: bool) -> None:
    scoring = _scoring(consort, layout)
    assert close_one_body(scoring=scoring) is one_body
    assert (close_body_reach(scoring=scoring) is not None) is hands


def check_one_body_over_two_instruments_is_refused() -> None:
    scoring = _scoring("recorder_quartet")
    stated = dataclasses.replace(scoring, formation=dataclasses.replace(scoring.formation, close_one_body=True))
    with pytest.raises(AssertionError, match="close_one_body"):
        close_one_body(scoring=stated)


@pytest.mark.parametrize("one_body, row", [(True, CLOSE_ROW_KEYBOARD_VOICES), (False, CLOSE_ROW_ACTUATOR_VOICES)])
def check_the_woven_close_draws_on_the_one_body_row(one_body: bool, row: str) -> None:
    final = draw_retrieved_final(
        mode="minor", metre=(4, 4), subdivision=Fraction(1, 16), variant=0, voice_count=4, tonic_pc=2,
        compasses=close_compasses(scoring=_scoring("harpsichord", "four_fixed")), authentic_frame=False, one_body=None,
        close_one_body=one_body)
    assert final.line_source == row
