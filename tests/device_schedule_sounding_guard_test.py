"""composition_model.device_schedule_sounding_guard: the finished grid SOUNDS what the body walk planned (#0527).

Two facts over hand-built grids (D010: the guard detects, it never repairs). Every body bar's downbeat roots on
its plan -- a fixed root's own pitch class, or a walked degree's root set, which carries the semitone above a
minor 6 or 7 where the quality draw may raise the root (#0360). And no barline sounds one root on both sides --
a bar's LAST slot (the half-bar clock's second chord) against the next downbeat -- past the body's run cap,
except inside the gather's authored hold.

Must-ACCEPT: a clean body, the gather's held V7, a raised minor vii, a half-bar second chord that moves on, and a
planned repeat under a cap of two. Must-REJECT (E007): a bar re-rooted off its plan, a raise on a degree the
draw never raises, a barline repeating a root, a V7 repeat that is not a hold, and a half-bar second chord equal
to the next downbeat.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot
from common.testing.dto_builders import a_grid, a_slot
from composition_model.device_schedule_sounding_guard import assert_body_sounds_as_planned
from composition_model.device_schedule_sounding_roots import BodyRoots
from planner.break_plan import NO_BREAK_PLAN
from planner.fixed_roots import FixedRoot, final_approach
from theory.metre import bar_length

_METRE: tuple[int, int] = (4, 4)
_BAR: Fraction = bar_length(metre=_METRE)
_SPIN: str = "D.sequence.down"
_CAP: int = 1                     # the device-schedule body's one-root-per-bar contract
_WIDER_CAP: int = 2               # the shared default, which admits one repeat
_V_OF_V, _DOMINANT, _TONIC = 2, 5, 1
# pitch classes
_C, _D, _DS, _E, _F, _G, _GS, _A = 0, 2, 3, 4, 5, 7, 8, 9

_MAJOR: list[tuple[int, str]] = [(1, "C")]
_MINOR: list[tuple[int, str]] = [(1, "Am")]
# C: I vi | V/V V -- the prep tail over a walked I, vi.
_CLEAN_ROOTS: tuple[int, ...] = (1, 6, _V_OF_V, _DOMINANT)
_CLEAN_FIXED: dict[int, FixedRoot] = {
    3: FixedRoot(key="C", degree=_V_OF_V, approach=final_approach(home="C")), 4: FixedRoot(key="C", degree=_DOMINANT)}
_CLEAN_SOUND: tuple[tuple[int, ...], ...] = ((_C,), (_A,), (_D,), (_G,))
# C: I vi | V7 V7 I -- the gather's arc, its second V7 an authored hold.
_GATHER_ROOTS: tuple[int, ...] = (1, 6, _DOMINANT, _DOMINANT, _TONIC)
_GATHER_SOUND: tuple[tuple[int, ...], ...] = ((_C,), (_A,), (_G,), (_G,), (_C,))


def _gather_fixed(*, hold: bool) -> dict[int, FixedRoot]:
    return {3: FixedRoot(key="C", degree=_DOMINANT), 4: FixedRoot(key="C", degree=_DOMINANT, hold=hold),
            5: FixedRoot(key="C", degree=_TONIC)}


def _grid(*, key: str, sound: tuple[tuple[int, ...], ...]) -> HarmonicGrid:
    """One bar per entry of *sound*, each split evenly into one slot per root pc it lists (two: the half-bar
    clock's split). The guard reads only `root_pc`, so each slot's chord is its root alone."""
    slots: list[HarmonicSlot] = []
    for i, roots in enumerate(sound):
        width: Fraction = _BAR / len(roots)
        for k, pc in enumerate(roots):
            start: Fraction = i * _BAR + k * width
            slots.append(a_slot(start=start, end=start + width, local_key=key, root_pc=pc, chord_pcs=frozenset({pc})))
    return a_grid(slots=tuple(slots))


def _body(*, roots: tuple[int, ...], fixed: dict[int, FixedRoot] | None = None) -> BodyRoots:
    return BodyRoots(blocks=[(1, len(roots), _SPIN)], climax=None, liquidation=None, break_plan=NO_BREAK_PLAN,
                     roots=roots, phrases=(), fixed=fixed or {}, authored=frozenset())


def _guard(*, sound: tuple[tuple[int, ...], ...], body: BodyRoots, journey: list[tuple[int, str]] = _MAJOR,
           cap: int = _CAP) -> None:
    assert_body_sounds_as_planned(grid=_grid(key=journey[0][1], sound=sound), body=body, key_journey=journey,
                                  metre=_METRE, max_root_run=cap)


# ---- must-ACCEPT -----------------------------------------------------------------------------------------

def check_a_body_that_sounds_its_plan_passes() -> None:
    _guard(sound=_CLEAN_SOUND, body=_body(roots=_CLEAN_ROOTS, fixed=_CLEAN_FIXED))


def check_the_gathers_held_dominant_passes() -> None:
    """Two V7 bars on one root: the second is the gather's authored hold, which the run law does not count."""
    _guard(sound=_GATHER_SOUND, body=_body(roots=_GATHER_ROOTS, fixed=_gather_fixed(hold=True)))


def check_a_raised_minor_leading_tone_chord_passes() -> None:
    """Am: i iv vii i, the vii rooted on G# -- the harmonic minor's raised 7, which the quality draw may choose
    after the walk (#0360) -- and, as walked, on the natural G."""
    roots: tuple[int, ...] = (1, 4, 7, 1)
    for leading in (_GS, _G):
        _guard(sound=((_A,), (_D,), (leading,), (_A,)), body=_body(roots=roots), journey=_MINOR)


def check_a_half_bar_second_chord_that_moves_on_passes() -> None:
    """The guard reads the downbeat against the plan and the bar's LAST slot against the next downbeat: a
    second chord on E between A and D sounds no root twice."""
    _guard(sound=((_C,), (_A, _E), (_D,), (_G,)), body=_body(roots=_CLEAN_ROOTS, fixed=_CLEAN_FIXED))


def check_a_planned_repeat_passes_under_a_cap_of_two() -> None:
    """The cap is the caller's: the shared default of two admits the one repeat a cap of one refuses below."""
    _guard(sound=((_C,), (_A,), (_A,), (_G,)), body=_body(roots=(1, 6, 6, _DOMINANT)), cap=_WIDER_CAP)


# ---- must-REJECT -----------------------------------------------------------------------------------------

def check_a_bar_re_rooted_off_its_plan_is_refused() -> None:
    """Bar 2 was walked on vi (A) but sounds F: a pass re-rooted it behind the walk's back."""
    with pytest.raises(AssertionError, match=r"body bar 2 sounds root pc 5 but the walk planned \[9\]"):
        _guard(sound=((_C,), (_F,), (_D,), (_G,)), body=_body(roots=_CLEAN_ROOTS, fixed=_CLEAN_FIXED))


def check_a_fixed_bar_re_rooted_is_refused() -> None:
    """The prep's V/V bar sounding E: a fixed root admits its own pitch class only."""
    with pytest.raises(AssertionError, match=r"body bar 3 sounds root pc 4 but the walk planned \[2\]"):
        _guard(sound=((_C,), (_A,), (_E,), (_G,)), body=_body(roots=_CLEAN_ROOTS, fixed=_CLEAN_FIXED))


def check_a_raise_on_a_degree_the_draw_never_raises_is_refused() -> None:
    """Am iv sounding on D#: only a minor 6 or 7 carries the semitone above, never a blanket +1."""
    with pytest.raises(AssertionError, match=r"body bar 2 sounds root pc 3 but the walk planned \[2\]"):
        _guard(sound=((_A,), (_DS,), (_GS,), (_A,)), body=_body(roots=(1, 4, 7, 1)), journey=_MINOR)


def check_a_barline_repeating_a_root_is_refused() -> None:
    """vi vi across bars 2-3, each downbeat on its plan: the one-root-per-bar contract binds what is heard."""
    with pytest.raises(AssertionError, match=r"bars 2-3 sound one root across the barline"):
        _guard(sound=((_C,), (_A,), (_A,), (_G,)), body=_body(roots=(1, 6, 6, _DOMINANT)))


def check_a_dominant_repeat_that_is_not_a_hold_is_refused() -> None:
    """The gather's arc with its second V7 not marked held: two G bars running past the cap."""
    with pytest.raises(AssertionError, match=r"bars 3-4 sound one root across the barline"):
        _guard(sound=_GATHER_SOUND, body=_body(roots=_GATHER_ROOTS, fixed=_gather_fixed(hold=False)))


def check_a_half_bar_second_chord_on_the_next_downbeats_root_is_refused() -> None:
    """Bar 2 splits A -> D and bar 3 opens on the V/V's D: every downbeat on its plan, the barline a repeat."""
    with pytest.raises(AssertionError, match=r"bars 2-3 sound one root across the barline"):
        _guard(sound=((_C,), (_A, _D), (_D,), (_G,)), body=_body(roots=_CLEAN_ROOTS, fixed=_CLEAN_FIXED))
