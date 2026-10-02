"""planner.phrase_breath_line: the adapter families read through the phrase breath (the BR design's S5, S5.3).

- `breathing` wraps every adapter of the families' table as a `BreathAdapter` of its own family, the fixed window
  steps untouched;
- on a window no breath touches every read is the family's own;
- on a breath window: the onsets are the role table's, the onset context is re-timed by its role, the candidates and
  the order are kept to the role -- the order a permutation of the candidates (L's order invariant) -- and `role_of`
  names each onset's role;
- the veto delegates: a landing re-striking the pitch just played is vetoed although D013 passes it;
- G over a plain breath window (the leaping bass under the runner) strikes on through P, lands on the root at the
  landing sounding to the release, and the landing and the onset before it are held for L.
"""
from fractions import Fraction

from common.constants_breath import BREATH_ROLE_LAND
from common.constants_figuration import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
)
from common.testing.dto_builders import a_grid, a_slot
from planner.line_kernel import greedy_line
from planner.phrase_breath_line import BreathAdapter, breathing
from planner.spun_line_families import SpunAdapter
from tests.spun_window_fixture import fixture_families
from realizer.spun_support import HeldState
from tests.breath_window_fixture import C3, PLAIN, a_breath_window, a_touch

_F = Fraction
_GRID = a_grid(slots=(a_slot(start=_F(0), end=_F(2)),))
# The runner above, its approach quavers from P = 1 into its landing E5 at 3/2, held to the release.
_RUNNER = ((_F(1), _F(1, 8), 79, 5), (_F(9, 8), _F(1, 8), 77, 4), (_F(5, 4), _F(1, 8), 76, 3),
           (_F(11, 8), _F(1, 8), 74, 2), (_F(3, 2), _F(3, 8), 76, 3))
_TABLE = fixture_families(grid=_GRID)
_LEAP: BreathAdapter = breathing(table=_TABLE)[FIGURE_FAMILY_LEAPBASS]
_BREATH = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, runner_notes=_RUNNER)
_PLAIN = a_breath_window(touch=None, runner_above=True, base_pos=C3, runner_notes=_RUNNER)


def check_every_adapter_is_wrapped_as_its_own_family_and_the_fixed_steps_kept() -> None:
    wrapped = breathing(table=_TABLE)
    for name in (FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS):
        assert isinstance(wrapped[name], BreathAdapter) and wrapped[name].family == name
        assert isinstance(wrapped[name], SpunAdapter) and wrapped[name].order is _TABLE[name].order
    assert wrapped[FIGURE_FAMILY_SUSPENSION] is _TABLE[FIGURE_FAMILY_SUSPENSION]
    assert wrapped[FIGURE_FAMILY_PARALLEL] is _TABLE[FIGURE_FAMILY_PARALLEL]


def check_a_window_no_breath_touches_reads_the_familys_own() -> None:
    base: SpunAdapter = _TABLE[FIGURE_FAMILY_LEAPBASS]
    onsets = _LEAP.onsets(window=_PLAIN)
    assert onsets == base.onsets(window=_PLAIN) == (_F(1), _F(5, 4), _F(3, 2), _F(7, 4))
    for j in range(len(onsets)):
        mine, own = _LEAP.onset(window=_PLAIN, j=j, onsets=onsets), base.onset(window=_PLAIN, j=j, onsets=onsets)
        assert mine == own and _LEAP.role_of(onset=mine) is None
        assert _LEAP.candidates(onset=mine) == base.candidates(onset=own)
        assert _LEAP.ordered(onset=mine, state=HeldState(prev_pos=21)) == base.ordered(
            onset=own, state=HeldState(prev_pos=21))


def check_a_breath_window_reads_the_role_table() -> None:
    """The bass strikes beats 1 and 2, lands on beat 3 (the landing) to the release; its fourth beat is gone. At the
    landing its candidates are roots, and its order ranks exactly them."""
    onsets = _LEAP.onsets(window=_BREATH)
    assert onsets == (_F(1), _F(5, 4), _F(3, 2))
    land = _LEAP.onset(window=_BREATH, j=2, onsets=onsets)
    assert (land.end, land.strong, land.states_root, land.approach) == (_F(15, 8), True, True, None)
    assert _LEAP.role_of(onset=land).kind == BREATH_ROLE_LAND
    cands = _LEAP.candidates(onset=land)
    order = _LEAP.ordered(onset=land, state=HeldState(prev_pos=23))
    assert cands and all((p - C3) % 7 == 0 for p in cands) and sorted(order) == sorted(cands)
    strike = _LEAP.onset(window=_BREATH, j=1, onsets=onsets)
    assert _LEAP.role_of(onset=strike) is None and strike.end == _F(5, 4) + _F(1, 8)


def check_the_veto_delegates_to_the_breaths() -> None:
    """Must reject: the landing on the C3 the bass just struck (no parallel: the runner holds its landing)."""
    onsets = _LEAP.onsets(window=_BREATH)
    before, land = (_LEAP.onset(window=_BREATH, j=j, onsets=onsets) for j in (1, 2))
    picks = ((before, 21),)
    assert not _TABLE[FIGURE_FAMILY_LEAPBASS].vetoed(onset=land, picks=picks, pos=21)
    assert _LEAP.vetoed(onset=land, picks=picks, pos=21) and not _LEAP.vetoed(onset=land, picks=picks, pos=14)


def check_g_lands_the_bass_on_the_root_and_holds_the_breath_for_l() -> None:
    layers = _LEAP.held(layers=greedy_line(adapter=_LEAP, windows=[_BREATH]))
    assert [lay.place.onset for lay in layers] == [_F(1), _F(5, 4), _F(3, 2)]
    landing = layers[-1]
    assert landing.place.end == _F(15, 8) and (landing.pick - C3) % 7 == 0 and landing.midi != layers[-2].midi
    assert [lay.held for lay in layers] == [False, True, True]
