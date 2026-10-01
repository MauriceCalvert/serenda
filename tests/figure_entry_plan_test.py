"""The planned figure ENTRY (docs/Tier3_Design/praeludium_figure_entry.md): the programme's choices, the one opening
rule the runner plan and the entry's candidates share, and fill 1's entry (`planner.spun_runner_entry`).

Each programme check hands `plan_figure_entries` rows whose raw figures are written out, so the barline moves and
the loops are legible in the fixture, and names the choice it MUST REJECT: the cheaper barline a fifth after a
fifth would buy, and the cheaper barline a literal loop would buy. A bar a phrase breath frees (stage BR: every
downbeat in the breath's (P, barline], `spun_runner_entry.free_bars`) is an unpriced transition: no barline, no fifths
rule, no loop window across it -- must reject the priced choice there. Fill 1's checks run the real register
trajectory and a planned texture over a two-part keyboard: the soprano-led whole bars are rows, the bass-led bars and
a bar the harmony splits are not; the runner plan records each chosen entry on its bar's window (`RunnerPlan`'s
opening and shift), a rotation preset plans no entry, and a voice-led texture refuses the parallel family. The leash
the entry's octaves obey is `admitted_shifts_test`'s.
"""
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_PARALLEL
from common.constants_breath import BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_figure_entry import FigureEntry
from common.domain_line_plan import RunnerPlan
from common.domain_note import Note
from common.testing.dto_builders import a_brief, a_seat_targets, a_textured
from common.testing.scoring_builders import a_keyboard_scoring
from planner.figure_entry_plan import EntryBar, plan_figure_entries
from planner.figure_register_trajectory import BarSeat, stamp_figure_register
from planner.spun_runner_entry import free_bars, plan_entries
from planner.spun_runner_plan import plan_spun_runners, runner_windows
from realizer.spun_bar import entry_opening
from tests.phrase_breath_fixtures import a_site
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


def check_a_free_bar_after_a_breath_prices_no_barline() -> None:
    """A phrase breath frees bar 2's barline (stage BR, `EntryBar.free`): the tie-breaks alone decide -- the third,
    whose barline is a leap of 7. MUST REJECT the priced choice there: the same rows unfreed take the fifth, the step."""
    rows = [_row(1, (_THIRD, 0, (64, 67, 69, 72))),
            _row(2, (_THIRD, 0, (79, 76, 72, 71)), (_FIFTH, 0, (74, 77, 81, 79)))]
    assert plan_figure_entries(bars=rows, metre=_METRE)[2] == FigureEntry(_FIFTH, 0), "priced: the step"
    assert plan_figure_entries(bars=[rows[0], replace(rows[1], free=True)], metre=_METRE)[2] == FigureEntry(
        _THIRD, 0), "free: the barline unpriced"


def check_a_free_bar_may_follow_a_fifth_with_a_fifth() -> None:
    """Priced, a bar that can only open on its fifth after a fifth has no entry (refused); free, it takes it."""
    rows = [_row(1, (_FIFTH, 0, (64, 67, 69, 72))), _row(2, (_FIFTH, 0, (72, 76, 79, 81)))]
    with pytest.raises(AssertionError, match="follows a fifth with a fifth"):
        plan_figure_entries(bars=rows, metre=_METRE)
    assert plan_figure_entries(bars=[rows[0], replace(rows[1], free=True)], metre=_METRE)[2] == FigureEntry(_FIFTH, 0)


def check_a_free_bar_admits_a_literal_loop_across_its_barline() -> None:
    """The loop window does not reach across a breath: bar 3's restatement, refused priced (the loop check above),
    is no loop when its barline is free -- the third's tie-break takes it."""
    cell: tuple[int, ...] = (60, 64, 67, 71)
    rows = [_row(1, (_THIRD, 0, cell)), _row(2, (_THIRD, 0, cell)),
            _row(3, (_THIRD, 0, cell), (_FIFTH, 0, (55, 59, 62, 65)))]
    assert plan_figure_entries(bars=[*rows[:2], replace(rows[2], free=True)], metre=_METRE)[3] == FigureEntry(
        _THIRD, 0)


def check_the_bar_after_a_free_bar_reads_no_loop_window_across_it() -> None:
    """Bar 2 is free, so bar 3's loop window starts at bar 2: bars 1 | 2 | 3 stating one figure is no loop there (the
    breath stands between bars 1 and 2) -- the third, the cheaper barline, takes it. MUST REJECT the stale read across
    the freed barline: the same rows with bar 2 priced refuse bar 3's restatement and take the fifth."""
    cell: tuple[int, ...] = (60, 64, 67, 71)
    rows = [_row(1, (_THIRD, 0, cell)), _row(2, (_THIRD, 0, cell)),
            _row(3, (_THIRD, 0, cell), (_FIFTH, 0, (55, 59, 62, 65)))]
    assert plan_figure_entries(bars=rows, metre=_METRE)[3] == FigureEntry(_FIFTH, 0), "priced: the loop refused"
    freed = [rows[0], replace(rows[1], free=True), rows[2]]
    assert plan_figure_entries(bars=freed, metre=_METRE)[3] == FigureEntry(_THIRD, 0), "free: no window across it"


def _breath(tier: str) -> PhraseBreath:
    """Bar 2's breath landing at 3/2 (tests/phrase_breath_fixtures.py): plain, P at 1; thinning, P at 3/4."""
    site = replace(a_site(landing=Fraction(3, 2), tier=tier), seconds=Fraction(30))
    return PhraseBreath(**{f.name: getattr(site, f.name) for f in fields(BreathSite)}, motion=Fraction(30),
                        preferred_over=None)


def check_the_free_bars_are_every_downbeat_in_p_to_the_barline() -> None:
    """P at bar 2's downbeat frees only bar 3 (the downbeat AT P is priced: its figure still sounds into it); a
    thinning comma's P inside bar 1 frees bars 2 and 3 (the barline into the landing bar too, critique 2 build m1).
    MUST REJECT a priced barline inside (P, barline]: none is left out."""
    plain, thinning = _breath(BREATH_TIER_PLAIN), _breath(BREATH_TIER_THINNING)
    assert (plain.approach, thinning.approach) == (Fraction(1), Fraction(3, 4))
    assert free_bars(breaths=[plain], bar_length=Fraction(1)) == {3}
    assert free_bars(breaths=[thinning], bar_length=Fraction(1)) == {2, 3}
    assert free_bars(breaths=[], bar_length=Fraction(1)) == frozenset()


def check_the_plan_refuses_rows_out_of_order() -> None:
    with pytest.raises(AssertionError, match="ascending order"):
        plan_figure_entries(bars=[_row(2, (_THIRD, 0, (60, 64))), _row(1, (_THIRD, 0, (60, 64)))], metre=_METRE)


def check_a_row_refuses_no_candidate_and_an_empty_figure() -> None:
    with pytest.raises(AssertionError, match="no candidate"):
        EntryBar(bar=1, candidates=())
    with pytest.raises(AssertionError, match="no candidate"):
        EntryBar(bar=1, candidates=((FigureEntry(_THIRD, 0), ()),))


# ---- the opening and the entry --------------------------------------------------------------------------------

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


# ---- fill 1's entry -------------------------------------------------------------------------------------------

_SCORING = a_keyboard_scoring()
_SOPRANO, _BASS = 0, 1
_BARS: int = 5
_SPLIT_BAR: int = 2
_VOICE_LED, _ROTATION = "leaping_bass_2v", "runner_companions_2v"


def _spun(start: int, bars: int, part: int) -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=bars, from_key="Am", progression=(1,) * bars,
                          lead_part=part, spun_cell=GestureCell(intervals=(2, 2), durations=(Fraction(1, 8),) * 3))


def _led() -> list[FigurationSpec]:
    """Soprano-led bars 1-3 over the bass, then bass-led bars 4-5 under the soprano."""
    return [_spun(1, 3, _SOPRANO), _spun(4, 2, _BASS)]


def _grid() -> HarmonicGrid:
    """`am_grid` with bar 2's iv entering at its half-bar: the harmony splits bar 2 into two chord windows."""
    slots = am_grid(bars=_BARS, bl=Fraction(1)).slots
    half: Fraction = Fraction(_SPLIT_BAR - 1) + Fraction(1, 2)
    before, split = slots[_SPLIT_BAR - 2], slots[_SPLIT_BAR - 1]
    return HarmonicGrid(slots=(*slots[:_SPLIT_BAR - 2], replace(before, end=half), replace(split, start=half),
                               *slots[_SPLIT_BAR:]))


def _seated(figurations: list[FigurationSpec]) -> tuple[list[FigurationSpec], dict[int, BarSeat]]:
    """*figurations* on the real register trajectory and a planned texture, with each bar's register decision."""
    registered, seats = stamp_figure_register(figurations=figurations, harmonic_grid=_grid(), scoring=_SCORING,
                                              metre=_METRE, total_bars=_BARS, seat_targets=a_seat_targets())
    return [a_textured(spec=s, scoring=_SCORING) for s in registered], seats


def _entries(figurations: list[FigurationSpec]) -> dict[int, FigureEntry]:
    spans, seats = _seated(figurations)
    parts = runner_windows(figurations=spans, grid=_grid(), scoring=_SCORING, metre=_METRE)
    return plan_entries(parts=parts, seats=seats, metre=_METRE, breaths=())


def _runners(*, texture: str, figurations: list[FigurationSpec]) -> dict[tuple[int, int, int], RunnerPlan]:
    """Fill 1 on *texture*: every runner window's plan, keyed (part, bar, w)."""
    spans, seats = _seated(figurations)
    out = plan_spun_runners(figurations=spans, harmonic_grid=_grid(), scoring=_SCORING,
                            brief=replace(a_brief(metre=_METRE), texture=texture), seats=seats, breaths=())
    door = out[0].gait_variant.line_plan
    return {(part, bar, w): window.runner for part, held in door.items() for (bar, w), window in held.items()
            if window.runner is not None}


def check_the_rows_are_the_whole_bars_a_runner_leads_from_above() -> None:
    """Soprano-led bars 1 and 3 are rows. MUST REJECT an entry on bar 2 (the harmony splits it: the rotation's entry
    stands) and on bars 4-5 (a figure below keeps the rotation's entry)."""
    assert set(_entries(_led())) == {1, 3}


def check_the_runner_plan_records_each_entry_on_its_bars_window() -> None:
    """On the voice-led preset each chosen entry is its bar's runner window's opening member and shift. MUST REJECT
    a shift on any bar the plan does not name."""
    entries = _entries(_led())
    runners = _runners(texture=_VOICE_LED, figurations=_led())
    for bar, entry in entries.items():
        assert (runners[(_SOPRANO, bar, 0)].opening, runners[(_SOPRANO, bar, 0)].shift) == (
            entry.member, entry.shift), (bar, entry, runners[(_SOPRANO, bar, 0)])
    assert {bar for (_p, bar, _w), plan in runners.items() if plan.shift} <= set(entries), runners


def check_a_rotation_texture_plans_no_entry() -> None:
    """The rotation preset: every window at the trajectory's octave, each opening its rotation's own member (the
    third above, the foundation's root below)."""
    runners = _runners(texture=_ROTATION, figurations=_led())
    assert runners and all(plan.shift == 0 for plan in runners.values()), runners
    rule = {_SOPRANO: entry_opening(runner_is_foundation=False, opens_on_root=False, member=None),
            _BASS: entry_opening(runner_is_foundation=True, opens_on_root=False, member=None)}
    assert all(plan.opening in (None, rule[part]) for (part, _b, _w), plan in runners.items()), runners


def check_a_voice_led_texture_refuses_the_parallel_family() -> None:
    """The parallel family opens on the root for its shadow (#0329): the rotation texture plans it, a voice-led
    entry over it is refused (must-reject)."""
    parallel = [replace(_spun(1, 3, _SOPRANO), figure_family=FIGURE_FAMILY_PARALLEL)]
    assert _runners(texture=_ROTATION, figurations=parallel)
    with pytest.raises(AssertionError, match="a voice_led texture cannot wear it"):
        _runners(texture=_VOICE_LED, figurations=parallel)
