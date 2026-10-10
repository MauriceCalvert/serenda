"""Scarlatti's hand chords, mined (analysis.keyboard_grips{,_shape,_chain,_table}, common.grip_eligibility;
docs/Tier3_Design/scarlatti_grips/design.md S6.3, S9 'Miner'): on hand-built onset groups. Must-reject first: an
unequal release is not lockstep, a span of 13 is no grip, an off-8th or 16th onset is ineligible, an upper grip with
the lower staff silent is not counted, an unknown chord type and a non-positive grid are refused, a near-chordless or
stay-unobserved movement gives no row, a figure cell the subsets miss is refused at the mine."""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.keyboard_grips import GripBar, HandGrips, StaffOnsets, lockstep, staff_grips
from analysis.keyboard_grips_chain import chain, longest, passage_class, restrikes, row
from analysis.keyboard_grips_shape import Label, line_role
from common.grip_classes import band, lower_shape, upper_interval
from analysis.keyboard_grips_table import assert_covers, grip_table
from common.grip_eligibility import cell_signature, eligible_indices, is_eligible, table_key

_E: Fraction = Fraction(1, 8)
_S: Fraction = Fraction(1, 16)
_BAR: Fraction = Fraction(3, 8)
_C_MAJOR: tuple[Label, ...] = (Label(at_tick=0, root_pc=0, bass_pc=0, chord_type="M"),)
_COMMON: dict = {"labels": _C_MAJOR, "bar_length": _BAR, "grid": _E, "shortest": _E, "span": 12}


def _onsets(*groups: tuple[int, Fraction, dict[int, int]]) -> StaffOnsets:
    """(bar, offset, {pitch: release}) groups -> onsets keyed by a tick (10 per 16th, bars 60 apart)."""
    return {(bar - 1) * 60 + int(offset * 160): (bar, offset, pitches) for bar, offset, pitches in groups}


def _grips(onsets: StaffOnsets, *, upper: bool = True, safe: bool = True) -> HandGrips:
    return staff_grips(onsets=onsets, upper=upper, safe=lambda _t: safe, **_COMMON)


# --- eligibility (the one definition) ---------------------------------------------------------------------------

@pytest.mark.parametrize("cell, indices, signature", [
    ((_E, _E, _E), (0, 1, 2), (0, _E, 2 * _E)),
    ((_S,) * 6, (), ()),                                           # six 16ths: never eligible
    ((_S, _S, _E, _E), (2, 3), (_E, 2 * _E)),                      # the downbeat 16th is too short
    ((2 * _E, _E), (0, 1), (0, 2 * _E)),
    ((3 * _S, _S, _E), (0, 2), (0, 2 * _E)),                       # the off-8th 16th is ineligible
])
def check_a_cell_s_eligible_onsets_are_on_the_8th_and_an_8th_long(cell, indices, signature) -> None:
    assert eligible_indices(cell, grid=_E, shortest=_E) == indices
    assert cell_signature(cell, grid=_E, shortest=_E) == signature


def check_the_table_key_spells_offsets_and_positions() -> None:
    assert table_key((Fraction(0), _E, 2 * _E)) == "0,1/8,1/4" and table_key((0, 2)) == "0,2" and table_key(()) == ""


@pytest.mark.parametrize("grid, value", [(Fraction(0), _E), (_E, Fraction(0))])
def check_a_non_positive_grid_or_value_is_refused(grid: Fraction, value: Fraction) -> None:
    """MUST-REJECT: eligibility is undefined without a positive grid and value."""
    with pytest.raises(AssertionError, match="all positive"):
        is_eligible(offset=Fraction(0), value=value, grid=grid, shortest=_E)


# --- lockstep, hand-safety, eligibility of corpus onsets ----------------------------------------------------------

@pytest.mark.parametrize("pitches, gripped", [
    ({72: 100, 76: 100}, True),
    ({72: 100, 76: 90}, False),           # MUST-REJECT: an unequal release is two voices, not a grip
    ({60: 100, 73: 100}, False),          # MUST-REJECT: a span of 13 is beyond the hand
    ({60: 100, 72: 100}, True),           # the octave fits
    ({72: 100}, False),
])
def check_a_grip_is_two_or_more_pitches_released_together_within_the_span(pitches, gripped) -> None:
    assert lockstep(pitches, span=12) is gripped


def check_an_upper_grip_with_the_lower_staff_silent_is_neither_counted_nor_observable() -> None:
    """MUST-REJECT: where the lower staff is silent the upper staff may be two hands (W1-11)."""
    hand = _grips(_onsets((1, Fraction(0), {76: 50, 72: 50}), (1, _E, {77: 70}), (1, 2 * _E, {79: 90})), safe=False)
    assert (hand.eligible, hand.grips, hand.contexts) == (0, 0, ())
    assert len(hand.bars) == 1 and not hand.bars[0].observable and hand.bars[0].gripped == ()


def check_an_off_8th_or_16th_onset_is_never_eligible() -> None:
    """MUST-REJECT: a 16th (value or position) carries no grip; the 8th-grid onsets of the bar do."""
    hand = _grips(_onsets((1, Fraction(0), {76: 10, 72: 10}), (1, _S, {77: 20, 74: 20}), (1, _E, {79: 40, 76: 40}),
                          (1, 2 * _E, {77: 60, 74: 60})))
    bar: GripBar = hand.bars[0]
    assert bar.signature == (_E, 2 * _E) and bar.gripped == (0, 1) and (hand.eligible, hand.grips) == (2, 2)


def check_a_grip_is_classed_by_its_line_role_and_interval() -> None:
    """E5 over C5 under a C major label: the line is the chord's third and the grip a third below it."""
    hand = _grips(_onsets((1, Fraction(0), {76: 60, 72: 60})))
    assert hand.contexts == (("third", "third"),) and hand.bars[0].classes == ("third",)


def check_a_lower_grip_is_classed_by_its_band_and_shape() -> None:
    hand = _grips(_onsets((1, Fraction(0), {48: 60, 52: 60, 55: 60})), upper=False)
    assert hand.contexts == (("48-54", "triad_53"),)


@pytest.mark.parametrize("pitches, shape", [((43, 55), "octave"), ((60, 64), "third"), ((60, 67), "fifth"),
                                            ((60, 69), "sixth"), ((52, 55, 60), "triad_63"),
                                            ((55, 60, 64), "triad_64"), ((59, 62, 65), "triad_53"),
                                            ((60, 66), "other"), ((48, 52, 60), "other")])
def check_the_lower_shapes(pitches: tuple[int, ...], shape: str) -> None:
    assert lower_shape(pitches) == shape


def check_the_upper_interval_and_the_bands() -> None:
    assert [upper_interval(line=76, pitches=(76, p)) for p in (72, 67, 64, 69, 70)] == [
        "third", "sixth", "octave", "fifth", "other"]
    assert upper_interval(line=76, pitches=(67, 72, 76)) == "other"
    assert [band(p) for p in (47, 48, 54, 55, 59, 60)] == ["<48", "48-54", "48-54", "55-59", "55-59", ">=60"]


def check_an_unknown_chord_type_is_refused() -> None:
    """MUST-REJECT: a role read off a chord type the reader cannot stack would be a guess."""
    with pytest.raises(AssertionError, match="not a DCML type"):
        line_role(pc=0, label=Label(at_tick=0, root_pc=0, bass_pc=0, chord_type="Ger"))


def check_the_italian_sixth_stacks_above_its_bass() -> None:
    label = Label(at_tick=0, root_pc=4, bass_pc=6, chord_type="It")       # Gb Bb E: It6/V in Eb
    assert [line_role(pc=pc, label=label) for pc in (6, 10, 4, 7)] == ["root", "third", "seventh", "other"]


# --- the chain and the rows ---------------------------------------------------------------------------------------

def _bar(bar: int, gripped: tuple[int, ...], *, signature: tuple[Fraction, ...] = (0, _E, 2 * _E),
         classes: tuple[str, ...] | None = None, observable: bool = True) -> GripBar:
    return GripBar(bar=bar, signature=signature, observable=observable, gripped=gripped,
                   classes=classes if classes is not None else ("third",) * len(gripped),
                   line=((0, 72), (_E, 74), (2 * _E, 76)))


def _hand(*bars: GripBar, eligible: int = 30, grips: int = 10) -> HandGrips:
    return HandGrips(bars=bars, eligible=eligible, grips=grips, contexts=(), class_pairs=(), roles=(), built_pairs=())


_SIG: set = {(0, _E, 2 * _E)}


def check_the_walk_starts_plain_and_carries_across_a_bar_off_the_chain() -> None:
    """The first chain bar is an ENTER trial; a bar whose signature was never chorded is skipped, the state kept."""
    off = _bar(3, (), signature=(0,))
    hand = _hand(_bar(1, (0,)), _bar(2, (0, 1)), off, _bar(4, (0,)), _bar(5, ()), _bar(6, ()))
    assert [b.bar for b in chain(hand, _SIG)] == [1, 2, 4, 5, 6]
    assert row(hand, _SIG, upper=False) == ([5, 3, 2, 2, 1], "")


def check_an_unobservable_bar_is_off_the_chain() -> None:
    hand = _hand(_bar(1, (0,)), _bar(2, (0,), observable=False), _bar(3, (0,)))
    assert [b.bar for b in chain(hand, _SIG)] == [1, 3]


def check_a_near_chordless_hand_gives_no_row() -> None:
    """MUST-REJECT (R3): a hand gripping under 0.05 of its eligible onsets is not a chord-using sonata."""
    hand = _hand(_bar(1, (0,)), _bar(2, (0,)), _bar(3, ()), eligible=100, grips=4)
    assert row(hand, _SIG, upper=False) == (None, "near_chordless")
    assert row(_hand(_bar(1, ()), eligible=0, grips=0), _SIG, upper=False) == (None, "near_chordless")


def check_a_hand_whose_stay_is_unobserved_gives_no_row() -> None:
    """MUST-REJECT: its only grip bar is its last chain bar, so P(stay) has no trial."""
    assert row(_hand(_bar(1, ()), _bar(2, (0,))), _SIG, upper=False) == (None, "unobserved_stay")


def check_an_upper_hand_of_unbuilt_classes_gives_no_row() -> None:
    """MUST-REJECT: every passage of a class the plan does not build (fifths, triads) leaves no class to draw."""
    hand = _hand(_bar(1, (0,), classes=("fifth",)), _bar(2, (0,), classes=("other",)), _bar(3, ()))
    assert row(hand, _SIG, upper=True) == (None, "no_built_class")


def check_an_upper_row_counts_its_passages_by_majority_class_and_carries_no_name() -> None:
    hand = _hand(_bar(1, (0, 1), classes=("sixth", "third")), _bar(2, (0,), classes=("third",)), _bar(3, ()),
                 _bar(4, (0,), classes=("octave",)), _bar(5, ()))
    found, why = row(hand, _SIG, upper=True)
    assert why == "" and found == [5, 3, 1, 2, 2, 1, 0, 1]      # passages {1, 2}: third (2 of 3), {4}: octave
    assert all(isinstance(x, int) for x in found)


def check_a_passage_tie_goes_to_the_earlier_class() -> None:
    assert passage_class([_bar(1, (0, 1), classes=("sixth", "third"))]) == "third"


# --- G3d.2: the bass's role, the longest passage, the re-strikes, the built-shape pairs ----------------------------

def _struck(bar: int, *grips: tuple[int, ...]) -> list[tuple[int, Fraction, dict[int, int]]]:
    """A 3/8 bar of three 8th onsets, each a lockstep group (or one note) released at the next 8th."""
    return [(bar, i * _E, {p: (bar - 1) * 60 + (i + 1) * 20 for p in g}) for i, g in enumerate(grips)]


def check_a_lower_grip_s_role_is_its_bass_s_role_in_the_label_in_force() -> None:
    """C E G over C under C major is on the root; E G C (a 6/3) is on the third."""
    hand = _grips(_onsets(*_struck(1, (48, 52, 55), (50,), (52, 55, 60))), upper=False)
    assert hand.roles == ("root", "third") and [c[1] for c in hand.contexts] == ["triad_53", "triad_63"]


def check_a_bar_re_strikes_only_when_it_strikes_two_or_more_grips_on_one_bass() -> None:
    """Bar 1: three grips on C3, re-struck; bar 2: grips on C3 and E3, not; bar 3: one grip, not counted."""
    hand = _grips(_onsets(*_struck(1, (48, 52), (48, 55), (48, 52)), *_struck(2, (48, 52), (52, 55), (48, 52)),
                          *_struck(3, (48, 52), (50,), (52,))), upper=False)
    assert restrikes(hand, _SIG) == (2, 1)


def check_a_row_s_longest_passage_is_its_longest_chain_run() -> None:
    """A bar off the chain inside a run is skipped, as the walk skips it; a hand without a grip bar has 0."""
    off = _bar(5, (0,), signature=(0,))
    hand = _hand(_bar(1, (0,)), _bar(2, (0,)), _bar(3, ()), _bar(4, (0,)), off, _bar(6, (0,)), _bar(7, (0,)))
    assert longest(hand, _SIG) == 3 and longest(_hand(_bar(1, ()), _bar(2, ())), _SIG) == 0


def check_a_built_shape_pair_into_other_is_not_counted_in_class_keep() -> None:
    """MUST-REJECT: a pair with an `other` shape is not one a class chain produces; the pairs across a bar line count."""
    lower = _grips(_onsets(*_struck(1, (48, 52), (48, 52, 58), (48, 52)), *_struck(2, (48, 52), (48, 52), (50,))),
                   upper=False)
    assert lower.class_pairs == (False, False, True, True)
    assert lower.built_pairs == (("third", "third"), ("third", "third"))
    keep = grip_table([(_hand(_bar(1, (0,))), lower)], grid=_E, shortest=_E)["lower"]["class_keep"]
    assert keep["third"] == {"n": 2, "kept": 2, "into": 2}
    assert all(keep[c] == {"n": 0, "kept": 0, "into": 0} for c in ("octave", "fifth", "sixth", "triad"))


def check_the_lower_table_appends_its_g3d2_keys_aligned_with_its_rows() -> None:
    """The four keys come after `shape_by_band` (no earlier line of the file moves); the per-row lists follow the
    sorted rows; the role table sums over roles to `shape_by_band`."""
    a = _hand(_bar(1, (0, 1)), _bar(2, (0,)), _bar(3, ()), _bar(4, (0,)), _bar(5, ()), eligible=10, grips=5)
    b = _hand(_bar(1, (0,)), _bar(2, (0,)), _bar(3, (0,)), _bar(4, ()), eligible=10, grips=3)
    lower = grip_table([(a, a), (b, b)], grid=_E, shortest=_E)["lower"]
    assert list(lower)[-5:] == ["shape_by_band", "shape_by_role_band", "class_keep", "rows_longest", "rows_restrike"]
    assert lower["rows"] == [[4, 3, 2, 1, 1], [5, 3, 1, 2, 2]]                 # b, then a
    assert lower["rows_longest"] == [3, 2] and lower["rows_restrike"] == [[0, 0], [1, 0]]


# --- the table ----------------------------------------------------------------------------------------------------

def _movement(rh_bars: tuple[GripBar, ...], lh_bars: tuple[GripBar, ...]) -> tuple[HandGrips, HandGrips]:
    return _hand(*rh_bars), _hand(*lh_bars)


def check_a_never_chorded_signature_is_listed_empty_and_rows_are_anonymous() -> None:
    rh = (_bar(1, (0, 1, 2)), _bar(2, (0, 1, 2)), _bar(3, ()), _bar(4, (), signature=(_E,)))
    table = grip_table([_movement(rh, rh)], grid=_E, shortest=_E)
    assert table["upper"]["subsets"] == {"0,1/8,1/4": {"0,1,2": 2}, "1/8": {}}
    assert table["eligible"] == {"grid": "1/8", "shortest": "1/8"}
    assert all(len(r) == 8 for r in table["upper"]["rows"]) and all(len(r) == 5 for r in table["lower"]["rows"])
    # bars 2 and 3 restate the grip bar before them exactly; bar 2 keeps its slots, bar 3 drops them
    assert table["upper"]["restate"] == {"n": 2, "kept": 1}


def check_a_figure_cell_the_subsets_miss_is_refused_at_the_mine() -> None:
    """MUST-REJECT: the planner would find no subset table for a bar of this cell."""
    rh = (_bar(1, (0, 1, 2)), _bar(2, (0,)))
    table = grip_table([_movement(rh, rh)], grid=_E, shortest=_E)
    figures = {"cells": [{"cell": ["1/8", "1/8", "1/8"], "n": 3}, {"cell": ["1/4", "1/8"], "n": 1}],
               "lower_part": {"cells": [{"cell": ["1/8", "1/8", "1/8"], "n": 1}]}}
    with pytest.raises(AssertionError, match="no grip subsets entry"):
        assert_covers(table, figures, metre="3/8")
    assert_covers(table, {"cells": figures["cells"][:1] + [{"cell": ["1/16"] * 6, "n": 2}],
                          "lower_part": figures["lower_part"]}, metre="3/8")
