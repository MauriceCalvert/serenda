"""The figure ENTRY's facts fill 1's carry reads (`planner.spun_runner_entry`): the bars a phrase breath frees, the
one opening rule the runner plan shares (`entry_opening`), and fill 1's entry on a real register trajectory and a
planned texture over a two-part keyboard: each window opens on its rule at an admitted shift, the parallel family
included. The leash the entry's octaves obey is `admitted_shifts_test`'s. (The voice-led entry and its checks went
with the praeludium, its one texture, 2026-11-25.)
"""
from dataclasses import fields, replace
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_PARALLEL
from common.constants_breath import BREATH_TIER_PLAIN, BREATH_TIER_THINNING
from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_line_plan import RunnerPlan
from common.testing.dto_builders import a_brief, a_seat_targets, a_textured
from common.testing.scoring_builders import a_keyboard_scoring
from planner.figure_register_trajectory import BarSeat, admitted_shifts, stamp_figure_register
from planner.spun_runner_entry import free_bars
from planner.spun_runner_plan import plan_spun_runners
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


_SCORING = a_keyboard_scoring()
_SOPRANO, _BASS = 0, 1
_BARS: int = 5
_SPLIT_BAR: int = 2
_ROTATION = "runner_companions_2v"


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


def _runners(*, texture: str, figurations: list[FigurationSpec]) -> dict[tuple[int, int, int], RunnerPlan]:
    """Fill 1 on *texture*: every runner window's plan, keyed (part, bar, w)."""
    spans, seats = _seated(figurations)
    out = plan_spun_runners(figurations=spans, harmonic_grid=_grid(), scoring=_SCORING,
                            brief=replace(a_brief(metre=_METRE), texture=texture), seats=seats, breaths=())
    door = out[0].gait_variant.line_plan
    return {(part, bar, w): window.runner for part, held in door.items() for (bar, w), window in held.items()
            if window.runner is not None}


def check_a_rotation_entry_texture_opens_on_its_rule_at_an_admitted_shift() -> None:
    """The prelude's preset (carrying LINE since M1c): each window opens its rotation's own member (the
    third above, the foundation's root below) -- its row is that one member -- at a shift its bar's leash admits."""
    spans, seats = _seated(_led())
    runners = _runners(texture=_ROTATION, figurations=_led())
    assert runners and all(plan.shift in admitted_shifts(seat=seats[bar]) for (_p, bar, _w), plan in runners.items())
    rule = {_SOPRANO: entry_opening(runner_is_foundation=False, opens_on_root=False, member=None),
            _BASS: entry_opening(runner_is_foundation=True, opens_on_root=False, member=None)}
    assert all(plan.opening in (None, rule[part]) for (part, _b, _w), plan in runners.items()), runners


def check_the_parallel_family_opens_on_the_root() -> None:
    """The parallel family opens on the root for its shadow (#0329): the prelude's preset plans it, every window
    opening on the root (must-reject: the upper figure's third)."""
    parallel = [replace(_spun(1, 3, _SOPRANO), figure_family=FIGURE_FAMILY_PARALLEL)]
    runners = _runners(texture=_ROTATION, figurations=parallel)
    root = entry_opening(runner_is_foundation=False, opens_on_root=True, member=None)
    assert runners and all(plan.opening in (None, root) for plan in runners.values()), runners
