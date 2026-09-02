"""The close engine's plan-time append (close_append; unified_close.md Stage 3).

Every function ships the fixture it must REJECT (E007): a final not planned at the body's end, a
total that does not agree with the appended final, an interior cadence past the body, an arc padded
DOWN. The positive fixtures pin the one arithmetic the whole tree reads: the final planned AT
``body_bars`` resolves at ``body_bars + its span`` and the piece is that long.
"""
import pytest

from close.close_append import (
    append_final_cadence,
    close_bars,
    pad_arc_to,
    piece_total_bars,
)
from common.testing.dto_builders import a_cadence_spec, a_arc


def _final(*, bar: int, bars: int = 2):
    return a_cadence_spec(bar=bar, bars=bars, slot="final")


def _interior(*, bar: int):
    return a_cadence_spec(bar=bar, bars=1, slot="modulation", cadence_type="IAC")


# ---- append_final_cadence ------------------------------------------------------------------

def check_the_final_planned_at_the_body_end_is_appended_past_it() -> None:
    out = append_final_cadence(cadences=[_final(bar=20, bars=2)], body_bars=20)
    assert [c.bar for c in out] == [22]
    assert out[0].bars == 2                       # the span is the final's own, untouched


def check_a_three_bar_final_appends_three_bars() -> None:
    out = append_final_cadence(cadences=[_final(bar=20, bars=3)], body_bars=20)
    assert out[0].bar == 23


def check_interior_cadences_are_left_where_they_were() -> None:
    interior = _interior(bar=9)
    out = append_final_cadence(cadences=[interior, _final(bar=20)], body_bars=20)
    assert out[0] is interior and out[1].bar == 22


def check_no_cadence_stamp_appends_nothing() -> None:
    """The canon: its coda is body music and it plans no cadence at all."""
    assert append_final_cadence(cadences=[], body_bars=26) == []


def check_a_final_not_at_the_body_end_is_rejected() -> None:
    with pytest.raises(AssertionError, match="body's last bar 20"):
        append_final_cadence(cadences=[_final(bar=19)], body_bars=20)


# ---- piece_total_bars / close_bars -----------------------------------------------------------

def check_the_piece_is_the_body_plus_the_appended_final() -> None:
    cadences = append_final_cadence(cadences=[_interior(bar=9), _final(bar=20)], body_bars=20)
    assert piece_total_bars(body_bars=20, cadences=cadences) == 22
    assert close_bars(body_bars=20, cadences=cadences) == range(21, 23)


def check_a_body_with_no_cadence_is_the_whole_piece() -> None:
    assert piece_total_bars(body_bars=26, cadences=[]) == 26
    assert len(close_bars(body_bars=26, cadences=[])) == 0


def check_an_unappended_final_is_rejected_by_the_total() -> None:
    with pytest.raises(AssertionError, match="append_final_cadence first"):
        piece_total_bars(body_bars=20, cadences=[_final(bar=20)])


def check_an_interior_past_the_body_is_rejected() -> None:
    with pytest.raises(AssertionError, match="past the body"):
        piece_total_bars(body_bars=20, cadences=[_interior(bar=21), _final(bar=22)])


# ---- pad_arc_to ----------------------------------------------------------------------------

def check_the_arc_is_padded_with_its_arrival_value() -> None:
    arc = a_arc(tension_curve=[0.1, 0.5, 0.9, 0.4])
    padded = pad_arc_to(arc=arc, total_bars=6)
    assert padded.tension_curve == [0.1, 0.5, 0.9, 0.4, 0.4, 0.4]
    assert padded.climax_bar == arc.climax_bar


def check_padding_to_the_same_length_is_the_identity() -> None:
    arc = a_arc(tension_curve=[0.1, 0.5, 0.9, 0.4])
    assert pad_arc_to(arc=arc, total_bars=4).tension_curve == arc.tension_curve


def check_padding_down_is_rejected() -> None:
    with pytest.raises(AssertionError, match="cannot pad"):
        pad_arc_to(arc=a_arc(tension_curve=[0.1, 0.5, 0.9, 0.4]), total_bars=3)
