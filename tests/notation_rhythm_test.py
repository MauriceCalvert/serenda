"""Beat-revealing split fixtures (notation_output.md S7, S11.5; rung 0)."""

from fractions import Fraction

import pytest

from output.bar_geometry import BarGeometry
from output.rhythm_split import split_span, split_symbols, symbol_for

_44 = (4, 4)
_34 = (3, 4)
_32 = (3, 2)
_38 = (3, 8)


def _f(*pair) -> Fraction:
    return Fraction(*pair)


class CheckSymbols:
    def check_symbol_names_and_dots(self) -> None:
        assert symbol_for(_f(1)) == ("whole", 0)
        assert symbol_for(_f(3, 4)) == ("half", 1)
        assert symbol_for(_f(3, 16)) == ("eighth", 1)
        assert symbol_for(_f(1, 16)) == ("16th", 0)

    def check_non_symbol_asserts(self) -> None:
        with pytest.raises(AssertionError, match="not a single engravable symbol"):
            symbol_for(_f(5, 16))

    def check_greedy_split_is_exact(self) -> None:
        assert split_symbols(_f(5, 16)) == [_f(1, 4), _f(1, 16)]
        assert sum(split_symbols(_f(15, 16))) == _f(15, 16)

    def check_off_grid_duration_asserts_never_quantises(self) -> None:
        with pytest.raises(AssertionError, match="left the 1/32 grid"):
            split_symbols(_f(1, 24))  # a triplet value: upstream fault


class CheckNoteSplits44:
    def check_spec_worked_example_and_of_one_to_beat_three(self) -> None:
        # S7: 'and of 1' through beat 3 = 8th tied to quarter tied to quarter,
        # revealing the mid-bar and beat 3.
        pieces = split_span(
            offset_in_bar=_f(1, 8), duration=_f(5, 8), metre=_44,
            attacked=True, is_rest=False,
        )
        assert pieces == [_f(1, 8), _f(1, 4), _f(1, 4)]

    def check_whole_bar_and_conventional_spans_stay_whole(self) -> None:
        for offset, dur in ((_f(0), _f(1)), (_f(0), _f(3, 4)),
                            (_f(0), _f(1, 2)), (_f(1, 2), _f(1, 2))):
            assert split_span(
                offset_in_bar=offset, duration=dur, metre=_44,
                attacked=False, is_rest=False,
            ) == [dur]

    def check_attacked_syncopated_half_kept_continuation_split(self) -> None:
        kept = split_span(offset_in_bar=_f(1, 4), duration=_f(1, 2),
                          metre=_44, attacked=True, is_rest=False)
        assert kept == [_f(1, 2)], "an ATTACK may syncopate"
        tied = split_span(offset_in_bar=_f(1, 4), duration=_f(1, 2),
                          metre=_44, attacked=False, is_rest=False)
        assert tied == [_f(1, 4), _f(1, 4)], (
            "a tied continuation must never hide the mid-bar (REJECT fixture)"
        )

    def check_dotted_half_from_beat_two_splits(self) -> None:
        pieces = split_span(offset_in_bar=_f(1, 4), duration=_f(3, 4),
                            metre=_44, attacked=True, is_rest=False)
        assert pieces == [_f(1, 4), _f(1, 2)]


class CheckNoteSplits34:
    def check_half_from_beat_one_kept(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(1, 2), metre=_34,
                          attacked=False, is_rest=False) == [_f(1, 2)]

    def check_whole_bar_dotted_half(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(3, 4), metre=_34,
                          attacked=False, is_rest=False) == [_f(3, 4)]


class CheckNoteSplits32:
    """3/2 -- the hornpipe's metre, whose absent table crashed every engrave."""

    def check_whole_from_beat_one_kept(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(1), metre=_32,
                          attacked=False, is_rest=False) == [_f(1)]

    def check_attacked_syncopated_whole_kept_continuation_split(self) -> None:
        kept = split_span(offset_in_bar=_f(1, 2), duration=_f(1),
                          metre=_32, attacked=True, is_rest=False)
        assert kept == [_f(1)], "an ATTACK may syncopate to the barline"
        tied = split_span(offset_in_bar=_f(1, 2), duration=_f(1),
                          metre=_32, attacked=False, is_rest=False)
        assert tied == [_f(1, 2), _f(1, 2)], (
            "a tied continuation must never hide beat 3 (REJECT fixture)"
        )

    def check_span_ending_mid_beat_two_splits(self) -> None:
        pieces = split_span(offset_in_bar=_f(0), duration=_f(3, 4),
                            metre=_32, attacked=True, is_rest=False)
        assert pieces == [_f(1, 2), _f(1, 4)], "beat 2 may not be hidden"

    def check_whole_bar_dotted_whole(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(3, 2), metre=_32,
                          attacked=False, is_rest=False) == [_f(3, 2)]


class Check38IsSimpleTriple:
    """#0476, settled 2026-09-21: 3/8 is SIMPLE TRIPLE (three eighth beats), so its notated
    values reveal the eighth exactly as 3/4's reveal the quarter -- 3/4's rows halved. It read
    as COMPOUND here until then (one dotted-quarter beat to the bar), disagreeing with
    `theory.metre.is_compound_metre`, which every other reader uses."""

    def check_quarter_from_beat_one_is_kept_whole(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(1, 4), metre=_38,
                          attacked=False, is_rest=False) == [_f(1, 4)], (
            "beats 1-2 of 3/8 are a quarter, as beats 1-2 of 3/4 are a half")

    def check_attacked_syncopation_from_beat_two_is_kept_whole(self) -> None:
        assert split_span(offset_in_bar=_f(1, 8), duration=_f(1, 4), metre=_38,
                          attacked=True, is_rest=False) == [_f(1, 4)]

    def check_a_tied_continuation_may_not_hide_the_beat(self) -> None:
        """THE REJECT FIXTURE: the same span NOT attacked must split. A tied continuation that
        kept the quarter whole would hide beat 3, which is the whole point of the split."""
        assert split_span(offset_in_bar=_f(1, 8), duration=_f(1, 4), metre=_38,
                          attacked=False, is_rest=False) == [_f(1, 8), _f(1, 8)]

    def check_a_span_crossing_the_eighth_off_the_beat_splits(self) -> None:
        """A dotted eighth from the barline reveals the second eighth: the compound reading
        kept it whole as a single dotted eighth and showed the reader one beat where there
        are three."""
        assert split_span(offset_in_bar=_f(0), duration=_f(3, 16), metre=_38,
                          attacked=False, is_rest=False) == [_f(1, 8), _f(1, 16)]

    def check_the_whole_bar_is_still_one_dotted_quarter(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(3, 8), metre=_38,
                          attacked=False, is_rest=False) == [_f(3, 8)]

    def check_no_dotted_rest_in_this_simple_metre(self) -> None:
        assert split_span(offset_in_bar=_f(1, 8), duration=_f(3, 16), metre=_38,
                          attacked=False, is_rest=True) == [_f(1, 8), _f(1, 16)]


class CheckUnknownMetreRefuses:
    def check_unknown_metre_names_its_fix(self) -> None:
        """REJECT fixture: a metre with no table refuses BY NAME, never KeyError."""
        with pytest.raises(AssertionError, match="has no beat-split table"):
            split_span(offset_in_bar=_f(0), duration=_f(1, 4), metre=(5, 4),
                       attacked=False, is_rest=False)


class CheckRestSplits:
    def check_44_half_bar_rests_allowed(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(1, 2), metre=_44,
                          attacked=False, is_rest=True) == [_f(1, 2)]

    def check_44_no_dotted_rest_in_simple_metre(self) -> None:
        pieces = split_span(offset_in_bar=_f(0), duration=_f(3, 8), metre=_44,
                            attacked=False, is_rest=True)
        assert pieces == [_f(1, 4), _f(1, 8)]

    def check_34_rests_split_per_beat(self) -> None:
        pieces = split_span(offset_in_bar=_f(0), duration=_f(1, 2), metre=_34,
                            attacked=False, is_rest=True)
        assert pieces == [_f(1, 4), _f(1, 4)]

    def check_68_full_beat_dotted_rest_allowed(self) -> None:
        assert split_span(offset_in_bar=_f(0), duration=_f(3, 8), metre=(6, 8),
                          attacked=False, is_rest=True) == [_f(3, 8)]


class CheckBarGeometry:
    def check_no_anacrusis_matches_note_convention(self) -> None:
        g = BarGeometry(metre=_44, total_bars=8, anacrusis=_f(0))
        assert g.first_bar == 1
        assert g.bar_of(_f(0)) == 1
        assert g.bar_of(_f(7, 2)) == 4
        assert g.offset_in_bar(_f(7, 2)) == _f(1, 2)

    def check_anacrusis_bar_zero_and_short_final(self) -> None:
        g = BarGeometry(metre=_44, total_bars=4, anacrusis=_f(1, 8))
        assert g.first_bar == 0
        assert g.bar_of(_f(1, 16)) == 0
        assert g.offset_in_bar(_f(0)) == _f(7, 8), "a pickup sits at the bar END"
        assert g.bar_length_of(0) == _f(1, 8)
        assert g.bar_length_of(4) == _f(7, 8), "the final bar compensates"
        assert g.piece_end == _f(4)

    def check_anacrusis_must_be_shorter_than_a_bar(self) -> None:
        with pytest.raises(AssertionError, match="anacrusis"):
            BarGeometry(metre=_44, total_bars=4, anacrusis=_f(1))
