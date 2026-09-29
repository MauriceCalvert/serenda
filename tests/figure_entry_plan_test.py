"""The planned figure ENTRY (docs/Tier3_Design/praeludium_figure_entry.md): the programme's choices, the leash its
octaves obey, the one opening rule the render and the plan share, and the stamp's gate.

Each programme check hands `plan_figure_entries` rows whose raw figures are written out, so the barline moves and
the loops are legible in the fixture, and names the choice it MUST REJECT: the cheaper barline a fifth after a
fifth would buy, and the cheaper barline a literal loop would buy. The stamp's checks run the real register
trajectory and a planned texture over a two-part keyboard: the soprano-led bars are planned, the bass-led bars are
not, and a rotation preset leaves the spans untouched.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_PARALLEL
from common.domain import FigurationSpec, GestureCell
from common.domain_figure_entry import FigureEntry
from common.domain_note import Note
from common.testing.dto_builders import a_brief, a_seat_targets, a_textured
from common.testing.scoring_builders import a_keyboard_scoring
from composition_model.device_schedule_entry import stamp_figure_entries
from planner.figure_entry_plan import EntryBar, admitted_shifts, plan_figure_entries
from planner.figure_register_trajectory import BarSeat, stamp_figure_register
from realizer.spun_bar import entry_opening
from tests.surface_fixtures import am_grid

_METRE: tuple[int, int] = (4, 4)
_THIRD, _FIFTH = 2, 4


def _bar(bar: int, pitches: tuple[int, ...]) -> tuple[Note, ...]:
    """One bar's raw figure: *pitches* in even notes across the whole-note bar, on voice 0."""
    step: Fraction = Fraction(1, len(pitches))
    return tuple(Note(pitch=p, onset=(bar - 1) + i * step, duration=step, voice=0, degree=1)
                 for i, p in enumerate(pitches))


def _row(bar: int, *options: tuple[int, int, tuple[int, ...]]) -> EntryBar:
    """A row of (member, shift, pitches) candidates, in order."""
    return EntryBar(bar=bar, candidates=tuple(
        (FigureEntry(member=m, shift=s), _bar(bar, pitches)) for m, s, pitches in options))


# ---- the programme --------------------------------------------------------------------------------------------

def check_the_plan_takes_the_entry_that_steps_across_the_barline() -> None:
    """Bar 1 closes on 72. Bar 2's third opens 7 semitones away (79), its fifth 2 (74): the plan takes the fifth,
    whose barline is the step. MUST REJECT the third (the rotation's own opening, the leap)."""
    plan = plan_figure_entries(bars=[
        _row(1, (_THIRD, 0, (64, 67, 69, 72))),
        _row(2, (_THIRD, 0, (79, 76, 72, 71)), (_FIFTH, 0, (74, 77, 81, 79))),
    ], metre=_METRE)
    assert plan == {1: FigureEntry(_THIRD, 0), 2: FigureEntry(_FIFTH, 0)}, plan


def check_the_plan_never_follows_a_fifth_with_a_fifth() -> None:
    """Bar 1 can only open on its fifth. Bar 2's fifth would cross the barline by 0, its third by 7: the plan
    takes the third. MUST REJECT the fifth after a fifth, the cheaper barline."""
    plan = plan_figure_entries(bars=[
        _row(1, (_FIFTH, 0, (64, 67, 69, 72))),
        _row(2, (_THIRD, 0, (79, 76, 72, 71)), (_FIFTH, 0, (72, 76, 79, 81))),
    ], metre=_METRE)
    assert plan[2] == FigureEntry(_THIRD, 0), plan


def check_bars_that_do_not_join_carry_no_barline_and_no_fifths_rule() -> None:
    """Bars 1 and 3 do not join (bar 2 is not a row): no barline is paid across the gap, so bar 3's tie-breaks
    alone decide -- the third over the fifth -- and a fifth after bar 1's fifth is no fault there."""
    plan = plan_figure_entries(bars=[
        _row(1, (_FIFTH, 0, (64, 67, 69, 72))),
        _row(3, (_FIFTH, 0, (72, 74, 76, 77)), (_THIRD, 0, (40, 43, 45, 48))),
    ], metre=_METRE)
    assert plan == {1: FigureEntry(_FIFTH, 0), 3: FigureEntry(_THIRD, 0)}, plan
    only_fifths = plan_figure_entries(bars=[
        _row(1, (_FIFTH, 0, (64, 67, 69, 72))), _row(3, (_FIFTH, 0, (72, 74, 76, 77)))], metre=_METRE)
    assert only_fifths[3] == FigureEntry(_FIFTH, 0), only_fifths


def check_the_plan_refuses_an_entry_that_closes_a_literal_loop() -> None:
    """Bars 1 and 2 state one four-note figure; bar 3's third restates it (a 3-copy hard loop, the checker's own)
    across a barline of 11, its fifth moves elsewhere across 16. MUST REJECT the loop, the cheaper barline."""
    cell: tuple[int, ...] = (60, 64, 67, 71)
    plan = plan_figure_entries(bars=[
        _row(1, (_THIRD, 0, cell)), _row(2, (_THIRD, 0, cell)),
        _row(3, (_THIRD, 0, cell), (_FIFTH, 0, (55, 59, 62, 65))),
    ], metre=_METRE)
    assert plan[3] == FigureEntry(_FIFTH, 0), plan


def check_ties_go_to_the_third_then_the_trajectorys_octave() -> None:
    """Every candidate crosses the barline by the same 2 semitones: the third at the trajectory's octave wins.
    MUST REJECT the fifth and the shifted third, which cost the same barline and a tie-break more."""
    plan = plan_figure_entries(bars=[
        _row(1, (_THIRD, 0, (64, 67, 69, 72))),
        _row(2, (_THIRD, 1, (74, 76, 79, 83)), (_FIFTH, 0, (70, 74, 77, 81)), (_THIRD, 0, (74, 72, 69, 65))),
    ], metre=_METRE)
    assert plan[2] == FigureEntry(_THIRD, 0), plan


def check_the_plan_refuses_rows_out_of_order() -> None:
    with pytest.raises(AssertionError, match="ascending order"):
        plan_figure_entries(bars=[_row(2, (_THIRD, 0, (60, 64))), _row(1, (_THIRD, 0, (60, 64)))], metre=_METRE)


def check_a_row_refuses_no_candidate_and_an_empty_figure() -> None:
    with pytest.raises(AssertionError, match="no candidate"):
        EntryBar(bar=1, candidates=())
    with pytest.raises(AssertionError, match="no candidate"):
        EntryBar(bar=1, candidates=((FigureEntry(_THIRD, 0), ()),))


# ---- the leash, the opening and the entry ---------------------------------------------------------------------

@pytest.mark.parametrize("seat, shifts", [
    # Both neighbouring octaves are seats but 12 from home: the leash (7) admits neither.
    (BarSeat(home=64, seats=(52, 64, 76), chosen=64), (0,)),
    # The octave above is a seat 4 from home: admitted; the octave below is no seat.
    (BarSeat(home=70, seats=(62, 74), chosen=62), (0, 1)),
    # The octave below sits within the leash of home but the compass offers no seat there: refused.
    (BarSeat(home=54, seats=(62, 74), chosen=62), (0,)),
    # The trajectory's own root is admitted even where it sits outside the leash.
    (BarSeat(home=50, seats=(62, 74), chosen=62), (0,)),
], ids=["both-too-far", "above-within", "below-no-seat", "own-root-always"])
def check_admitted_shifts_obey_the_trajectorys_leash(seat: BarSeat, shifts: tuple[int, ...]) -> None:
    assert admitted_shifts(seat=seat) == shifts


@pytest.mark.parametrize("foundation, on_root, member, opening", [
    (False, False, None, 2),         # no planned entry: an upper figure opens on its third
    (False, False, 4, 4),            # a planned fifth
    (True, False, 4, 0),             # the foundation's figure keeps the root whatever the plan says
    (False, True, 4, 0),             # so does the locked parallel sixth
])
def check_entry_opening_takes_the_member_off_the_roots_two_cases(
        foundation: bool, on_root: bool, member: int | None, opening: int) -> None:
    assert entry_opening(runner_is_foundation=foundation, opens_on_root=on_root, member=member) == opening


@pytest.mark.parametrize("member, shift", [(0, 0), (6, 0), (2, 2), (4, -2)])
def check_a_figure_entry_refuses_a_member_or_shift_outside_its_sets(member: int, shift: int) -> None:
    with pytest.raises(AssertionError, match="outside members"):
        FigureEntry(member=member, shift=shift)


# ---- the stamp ------------------------------------------------------------------------------------------------

_SCORING = a_keyboard_scoring()
_SOPRANO, _BASS = 0, 1
_BARS: int = 5


def _spun(start: int, bars: int, part: int) -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=bars, from_key="Am", lead_voice=0, progression=(1,) * bars,
                          lead_part=part, spun_cell=GestureCell(intervals=(2, 2), durations=(Fraction(1, 8),) * 3))


def _stamped(*, texture: str, figurations: list[FigurationSpec]) -> tuple[list[FigurationSpec], list]:
    grid = am_grid(bars=_BARS, bl=Fraction(1))
    registered = stamp_figure_register(figurations=figurations, harmonic_grid=grid, scoring=_SCORING, metre=_METRE,
                                       total_bars=_BARS, seat_targets=a_seat_targets())
    textured = [a_textured(spec=s, scoring=_SCORING) for s in registered]
    return textured, stamp_figure_entries(
        figurations=textured, pre_stamp=figurations, harmonic_grid=grid, scoring=_SCORING,
        brief=replace(a_brief(metre=_METRE), texture=texture), total_bars=_BARS, seat_targets=a_seat_targets())


def check_a_voice_led_texture_plans_the_bars_its_runner_leads_from_above() -> None:
    """Soprano-led bars 1-3 over the bass, then bass-led bars 4-5 under the soprano: the plan names bars 1-3 and
    carries the same absolute tuple on every span. MUST REJECT an entry on bars 4-5 (a figure below keeps the
    rotation's entry)."""
    _plain, out = _stamped(texture="leaping_bass_2v", figurations=[_spun(1, 3, _SOPRANO), _spun(4, 2, _BASS)])
    entries = out[0].gait_variant.figure_entries
    assert len(entries) == _BARS and all(fg.gait_variant.figure_entries == entries for fg in out), entries
    assert all(isinstance(e, FigureEntry) for e in entries[:3]) and entries[3:] == (None, None), entries


def check_a_rotation_texture_leaves_the_spans_untouched() -> None:
    plain, out = _stamped(texture="runner_companions_2v", figurations=[_spun(1, 3, _SOPRANO), _spun(4, 2, _BASS)])
    assert out is plain


def check_a_voice_led_texture_refuses_the_parallel_family() -> None:
    """The parallel family opens on the root for its shadow (#0329): a voice-led entry over it is refused."""
    spec = replace(_spun(1, 2, _SOPRANO), figure_family=FIGURE_FAMILY_PARALLEL)
    with pytest.raises(AssertionError, match="parallel family"):
        stamp_figure_entries(
            figurations=[spec], pre_stamp=[], harmonic_grid=am_grid(bars=2, bl=Fraction(1)), scoring=_SCORING,
            brief=replace(a_brief(metre=_METRE), texture="leaping_bass_2v"), total_bars=2,
            seat_targets=a_seat_targets())
