"""planner.phrase_breath_line: the adapter families read through the phrase breath (the BR design's S5, S5.3).

- `breathing` wraps every adapter of the families' table as a `BreathAdapter` of its own family, the fixed window
  steps untouched;
- on a window no breath touches every read is the family's own;
- on a breath window: the onsets are the role table's, the onset context is re-timed by its role, the candidates and
  the order are kept to the role -- the order a permutation of the candidates -- and `role_of`
  names each onset's role;
- the veto delegates: a landing re-striking the pitch just played is vetoed although D013 passes it;
- G over a plain breath window (the held support under the runner) strikes at P and lands on the root at the landing
  sounding to the release.
"""
from fractions import Fraction

from common.constants_breath import BREATH_ROLE_LAND
from common.constants_figuration import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
)
from planner.line_kernel import greedy_line
from planner.phrase_breath_line import BreathAdapter, breathing
from planner.spun_line_families import SpunAdapter
from tests.spun_window_fixture import fixture_families
from tests.breath_window_fixture import C3, PLAIN, a_breath_window, a_touch

_F = Fraction
# The runner above, its approach quavers from P = 1 into its landing E5 at 3/2, held to the release.
_RUNNER = ((_F(1), _F(1, 8), 79, 5), (_F(9, 8), _F(1, 8), 77, 4), (_F(5, 4), _F(1, 8), 76, 3),
           (_F(11, 8), _F(1, 8), 74, 2), (_F(3, 2), _F(3, 8), 76, 3))
_TABLE = fixture_families()
_HELD: BreathAdapter = breathing(table=_TABLE)[FIGURE_FAMILY_GESTURE]
_BREATH = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, runner_notes=_RUNNER)
_PLAIN = a_breath_window(touch=None, runner_above=True, base_pos=C3, runner_notes=_RUNNER)


def check_every_adapter_is_wrapped_as_its_own_family_and_the_fixed_steps_kept() -> None:
    wrapped = breathing(table=_TABLE)
    for name in (FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE):
        assert isinstance(wrapped[name], BreathAdapter) and wrapped[name].family == name
        assert isinstance(wrapped[name], SpunAdapter) and wrapped[name].order is _TABLE[name].order
    assert wrapped[FIGURE_FAMILY_SUSPENSION] is _TABLE[FIGURE_FAMILY_SUSPENSION]
    assert wrapped[FIGURE_FAMILY_PARALLEL] is _TABLE[FIGURE_FAMILY_PARALLEL]


def check_a_window_no_breath_touches_reads_the_familys_own() -> None:
    base: SpunAdapter = _TABLE[FIGURE_FAMILY_GESTURE]
    onsets = _HELD.onsets(window=_PLAIN)
    assert onsets and onsets == base.onsets(window=_PLAIN)
    state = base.start(window=_PLAIN, state=None)
    for j in range(len(onsets)):
        mine, own = _HELD.onset(window=_PLAIN, j=j, onsets=onsets), base.onset(window=_PLAIN, j=j, onsets=onsets)
        assert mine == own and _HELD.role_of(onset=mine) is None
        assert _HELD.candidates(onset=mine) == base.candidates(onset=own)
        assert _HELD.ordered(onset=mine, state=state) == base.ordered(onset=own, state=state)


def check_a_breath_window_reads_the_role_table() -> None:
    """The support strikes at P and lands on beat 3 (the landing) to the release. At the landing its candidates are
    roots, and its order ranks exactly them."""
    onsets = _HELD.onsets(window=_BREATH)
    assert onsets == (_F(1), _F(3, 2))
    land = _HELD.onset(window=_BREATH, j=1, onsets=onsets)
    assert (land.end, land.strong, land.states_root, land.approach) == (_F(15, 8), True, True, None)
    assert _HELD.role_of(onset=land).kind == BREATH_ROLE_LAND
    cands = _HELD.candidates(onset=land)
    order = _HELD.ordered(onset=land, state=_TABLE[FIGURE_FAMILY_GESTURE].start(window=_BREATH, state=None))
    assert cands and all((p - C3) % 7 == 0 for p in cands) and sorted(order) == sorted(cands)
    assert _HELD.role_of(onset=_HELD.onset(window=_BREATH, j=0, onsets=onsets)) is None


def check_the_veto_delegates_to_the_breaths() -> None:
    """Must reject: the landing on the C3 the support just struck (no parallel: the runner holds its landing)."""
    onsets = _HELD.onsets(window=_BREATH)
    before, land = (_HELD.onset(window=_BREATH, j=j, onsets=onsets) for j in (0, 1))
    picks = ((before, 21),)
    assert not _TABLE[FIGURE_FAMILY_GESTURE].vetoed(onset=land, picks=picks, pos=21)
    assert _HELD.vetoed(onset=land, picks=picks, pos=21) and not _HELD.vetoed(onset=land, picks=picks, pos=14)
    assert not _HELD.faulted(onset=land, picks=picks, pos=21), "a re-strike is the breath's veto, no warning kind"


def check_g_lands_the_support_on_the_root() -> None:
    layers = greedy_line(adapter=_HELD, windows=[_BREATH])
    assert [lay.place.onset for lay in layers] == [_F(1), _F(3, 2)]
    landing = layers[-1]
    assert landing.place.end == _F(15, 8) and (landing.pick - C3) % 7 == 0 and landing.midi != layers[-2].midi
