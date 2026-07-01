"""Isolation tests for the RngSource shell port (Phase 2, A005).

Two guarantees:
  1. `random.Random` and the `ScriptedRng` fake are interchangeable at any
     `RngSource` parameter -- the retype is a pure typing cut, and a planner
     stage is drivable with a scripted, seed-free RNG.
  2. The executor / realisation layer receives NO RNG (A005: RNG lives in the
     planner). A signature-introspection guard asserts no render entry point
     declares an `RngSource` / `random.Random` parameter, and ships a fixture
     it MUST reject (a fake executor that DOES take one) so the guard is
     falsifiable, not inert (E007 / CLAUDE.md).
"""
import inspect
import random

import pytest

from common.testing.fakes import ScriptedRng
from planner.key_planner import allocate_key_bars

# The realisation-layer entry points: the render functions that turn a plan
# into Notes. A005 forbids any of them from taking an RNG.
from cadence.cadence_renderer import render_cadence
from entry.entry_renderer import render_entry
from episode.episode_renderer import render_episode
from exordium.exordium_section import render_exordium
from figuration.figuration_renderer import render_figuration
from figuration.gait_renderer import render_gait
from figuration.ground_renderer import render_variation
from figuration.melody_core.melody_core import render_melody_core

_EXECUTOR_ENTRY_POINTS: tuple[object, ...] = (
    render_cadence, render_entry, render_episode, render_exordium,
    render_figuration, render_gait, render_variation, render_melody_core,
)


def _has_rng_param(func: object) -> bool:
    """True iff *func* declares a parameter typed as an RNG (`RngSource` or
    `random.Random`). Handles both string annotations (the executor modules
    use `from __future__ import annotations`) and evaluated types."""
    for p in inspect.signature(func).parameters.values():
        ann: object = p.annotation
        text: str = ann if isinstance(ann, str) else getattr(ann, "__name__", str(ann))
        if "Rng" in text or "Random" in text:
            return True
    return False


def check_scripted_rng_drives_allocate_key_bars() -> None:
    """The fake fully governs a real planner draw: with two scripted jitters
    the journey is deterministic. keys C->G->Am over 32 bars anchors to
    (1,C),(12,G),(26,Am); jitters +1 then -1 shift the two arrivals to 13 and
    25 (both inside the re-clamp band)."""
    journey: list[tuple[int, str]] = allocate_key_bars(
        keys=["C", "G", "Am"], total_bars=32,
        jitter_rng=ScriptedRng(ints=[1, -1]),
    )
    assert journey == [(1, "C"), (13, "G"), (25, "Am")]


def check_random_random_satisfies_the_port() -> None:
    """A concrete `random.Random` is accepted at the `RngSource` parameter and
    yields a valid ascending journey -- proving the two are interchangeable at
    the port (structural satisfaction, exercised at a real call site)."""
    journey: list[tuple[int, str]] = allocate_key_bars(
        keys=["C", "G", "Am"], total_bars=32, jitter_rng=random.Random(0),
    )
    bars: list[int] = [b for b, _ in journey]
    assert bars == sorted(bars) and len(set(bars)) == len(bars)
    assert journey[0] == (1, "C")


def check_scripted_rng_over_draw_asserts() -> None:
    """A test that draws more than it scripted trips an assert rather than
    returning a silent default (falsifies a mis-scripted test)."""
    rng: ScriptedRng = ScriptedRng(ints=[5])
    assert rng.randint(0, 9) == 5
    with pytest.raises(AssertionError, match="over-drawn"):
        rng.randint(0, 9)


def check_scripted_rng_shuffle_is_deterministic() -> None:
    x: list[int] = [1, 2, 3]
    rng: ScriptedRng = ScriptedRng()
    rng.shuffle(x)
    assert x == [3, 2, 1]
    assert rng.shuffles == 1


def check_executor_entry_points_take_no_rng() -> None:
    """A005: no realisation-layer render entry point receives an RNG."""
    offenders: list[str] = [
        getattr(fn, "__name__", str(fn))
        for fn in _EXECUTOR_ENTRY_POINTS
        if _has_rng_param(fn)
    ]
    assert not offenders, (
        f"A005 violation: executor entry points take an RNG: {offenders}. "
        f"Draw the choice in the planner and pass the resolved value, not the "
        f"generator, into the renderer."
    )


def _executor_with_rng(notes: "list[int]", rng: "RngSource") -> None:
    """The rejecting fixture (E007): a fake render entry point that DOES take an
    RNG. The A005 guard MUST flag it, else the guard is inert."""
    return None


def _clean_executor(notes: "list[int]") -> None:
    """A clean render signature the guard must NOT flag (no false positive)."""
    return None


def check_a005_guard_is_falsifiable() -> None:
    """The guard rejects a known-bad executor and passes a clean one -- proving
    it is a real check, not one that trivially returns False for everything."""
    assert _has_rng_param(_executor_with_rng)
    assert not _has_rng_param(_clean_executor)
