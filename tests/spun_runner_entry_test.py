"""The voice-led figure ENTRY's facts fill 1's carry reads (`planner.spun_runner_entry`; praeludium_figure_entry.md):
the bars a phrase breath frees, the one opening rule the runner plan and the entry's candidates share, and fill 1's
entry on a real register trajectory and a planned texture over a two-part keyboard -- the soprano-led whole bars are
ROWS, the bass-led bars and a bar the harmony splits are not; the runner plan records each carried member and an
admitted shift on its window (`RunnerPlan`'s opening and shift); a rotation preset opens on its rule; a voice-led
texture refuses the parallel family. The programme that chooses each row's entry is LINE's b0 (its rules are
`spun_runner_line_test`'s; the approved programme a0 was deleted at M1c after b0 equalled it on all 201 rows). The
leash the entry's octaves obey is `admitted_shifts_test`'s.
"""
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_PARALLEL
from common.constants_breath import BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.constants_texture import FIGURE_CARRY_CHORALE, FIGURE_CARRY_ROTATION
from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS, FigureEntry
from common.domain_line_plan import RunnerPlan
from common.testing.dto_builders import a_brief, a_seat_targets, a_textured
from common.testing.scoring_builders import a_keyboard_scoring
from planner.figure_register_trajectory import BarSeat, admitted_shifts, stamp_figure_register
from planner.spun_runner_carry import plan_carry
from planner.spun_runner_entry import free_bars, voice_led_rows
from planner.spun_runner_plan import plan_spun_runners, runner_windows
from planner.texture_preset_load import load_texture_preset
from realizer.spun_bar import entry_opening
from tests.phrase_breath_fixtures import a_site
from tests.surface_fixtures import am_grid

_METRE: tuple[int, int] = (4, 4)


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


def _rows(figurations: list[FigurationSpec]) -> set[int]:
    """The bars LINE's b0 plans an entry on: every whole bar a runner leads from above."""
    spans, _seats = _seated(figurations)
    parts = runner_windows(figurations=spans, grid=_grid(), scoring=_SCORING, metre=_METRE)
    return {rw.bar for rw in voice_led_rows(parts)}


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
    assert _rows(_led()) == {1, 3}


def check_the_runner_plan_records_the_carrys_member_and_an_admitted_shift() -> None:
    """On the voice-led preset fill 1 CARRIES each part (M1c, LINE: the entry programme generalised to every
    statement), so a row's window opens on a member of the entry row and every bar holds a shift its seat's leash
    admits. MUST REJECT a member outside the row on a row, or a shift the leash refuses."""
    spans, seats = _seated(_led())
    runners = _runners(texture=_VOICE_LED, figurations=_led())
    for bar in _rows(_led()):
        assert runners[(_SOPRANO, bar, 0)].opening in FIGURE_ENTRY_MEMBERS, (bar, runners[(_SOPRANO, bar, 0)])
    assert all(plan.shift in admitted_shifts(seat=seats[bar]) for (_p, bar, _w), plan in runners.items()), runners


def check_a_rotation_entry_texture_opens_on_its_rule_at_an_admitted_shift() -> None:
    """The `figure_entry: rotation` preset (carrying LINE since M1c): each window opens its rotation's own member (the
    third above, the foundation's root below) -- its row is that one member -- at a shift its bar's leash admits."""
    spans, seats = _seated(_led())
    runners = _runners(texture=_ROTATION, figurations=_led())
    assert runners and all(plan.shift in admitted_shifts(seat=seats[bar]) for (_p, bar, _w), plan in runners.items())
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


@pytest.mark.parametrize("carry", [FIGURE_CARRY_ROTATION, FIGURE_CARRY_CHORALE])
def check_a_voice_led_entry_refuses_any_carry_but_line(carry: str) -> None:
    """A voice_led entry IS LINE's b0, so its preset must carry LINE (Chaz, M1c): rotation would apply b0's shifts and
    drop its members, CHORALE would fail deep in its own scope assert (must-reject)."""
    preset = replace(load_texture_preset(name=_VOICE_LED), figure_carry=carry)
    with pytest.raises(AssertionError, match="needs `figure_carry: line`"):
        plan_carry(parts={}, figurations=[], preset=preset, seats={}, metre=_METRE, breaths=[], bar_length=Fraction(1))
