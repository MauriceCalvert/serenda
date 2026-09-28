"""The guard that the device-schedule body SOUNDS what its walk planned (#0527; D010: guards detect,
generators prevent).

The walk plans every body bar against the roots later passes fix (`device_schedule_sounding_roots`), so
two facts must hold of the finished grid, and a violation is a planning defect, never a surface to repair:

1. Every body bar's downbeat roots on what was planned there: a fixed root's own pitch class, or a walked
   degree's root set (its natural pc, or the semitone above where the quality draw may raise a minor 6 or
   7, #0360). A pass that re-roots a bar the walk did not know about fails here -- that is the class of
   defect #0527 is (the prep, the pivot and the gather each re-rooted bars behind the walk's back).
2. No barline sounds one root on both sides -- a bar's LAST slot (the half-bar clock's second chord where
   it split) against the next bar's first -- beyond the body's run cap (`body_max_root_run`), except
   inside the gather's authored hold (its second and later V7 over the pedal).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from composition_model.device_schedule_sounding_roots import BodyRoots
from planner.fixed_roots import FixedRoot, root_set
from planner.key_planner import key_at_bar
from theory.grid_harmony import natural_scale_pcs, slot_at
from theory.metre import bar_length as metre_bar_length


def assert_body_sounds_as_planned(
    *, grid: HarmonicGrid, body: BodyRoots, key_journey: list[tuple[int, str]], metre: tuple[int, int],
    max_root_run: int,
) -> None:
    """Refuse a grid whose body does not sound its plan (module docstring)."""
    bar_length: Fraction = metre_bar_length(metre=metre)
    start: int = body.blocks[0][0] if body.blocks else 1
    for i, degree in enumerate(body.roots):
        bar: int = start + i
        planned: frozenset[int] = _planned(body=body, bar=bar, degree=degree, key_journey=key_journey)
        heard: int = slot_at(grid, (bar - 1) * bar_length).root_pc
        assert heard in planned, (
            f"body bar {bar} sounds root pc {heard} but the walk planned {sorted(planned)} there: a pass "
            f"re-rooted a bar the walk did not know it would -- declare it as a fixed root "
            f"(device_schedule_sounding_roots) through the predicate the pass fires on")
    run: int = 1
    for bar in range(start, start + len(body.roots) - 1):
        held: bool = bar + 1 in body.fixed and body.fixed[bar + 1].hold
        same: bool = _last_slot(grid=grid, bar=bar, bar_length=bar_length).root_pc == slot_at(
            grid, bar * bar_length).root_pc
        run = run + 1 if same and not held else 1
        assert run <= max_root_run, (
            f"bars {bar}-{bar + 1} sound one root across the barline ({run} bars running, the body admits "
            f"{max_root_run}): the walk, the phrase plan or the half-bar clock let a root repeat that "
            f"sounds -- the one-root-per-bar contract (operator 2026-08-16) binds what is heard")


def _planned(*, body: BodyRoots, bar: int, degree: int, key_journey: list[tuple[int, str]]) -> frozenset[int]:
    """The root pitch classes the plan admits on *bar*'s downbeat."""
    fixed: FixedRoot | None = body.fixed.get(bar)
    if fixed is not None:
        return frozenset({natural_scale_pcs(key=fixed.key)[fixed.degree - 1]})
    return root_set(key=key_at_bar(key_journey=key_journey, bar=bar), degree=degree)


def _last_slot(*, grid: HarmonicGrid, bar: int, bar_length: Fraction) -> HarmonicSlot:
    """The slot sounding at the end of *bar* (its second half where the half-bar clock split it)."""
    end: Fraction = bar * bar_length
    inside: list[HarmonicSlot] = [s for s in grid.slots if s.start < end and s.end > end - bar_length]
    assert inside, f"bar {bar} has no harmonic slot; the grid must cover every body bar"
    return max(inside, key=lambda s: s.start)
