"""D018's falsifiable half: no two seeds share an entry grid, and every entry has a cause.

The retired density grid placed a statement every (subject + MIN_EPISODE_BARS) bars, so every
seed of a genre had the SAME development entry bars -- a period no listener could account for and
the thing Bob heard as "clockwork entries every three bars". W1 replaces it with causes and a
corpus-drawn link.

The gaps are no longer held to Bach's per-work bar-bin envelope here: THE RULER replaces that
check (`tests/development_ruler_test.py`, the W1 layout settle LS2.4). The envelope admitted the
failed duetto G/1's clock -- five equal 3-bar gaps, its 2-3 bin at 0.571 against a p90 of 0.667 --
because bins in bars, compared with Bach's bars across his subjects of 1/2 to 6 3/8 bars, were
never commensurate. The ruler measures in subject lengths, and conditions the draw on it.

Compose-free: the plan alone, so this runs at the gate without a render.
"""
from __future__ import annotations

from planner import formal_planner
from tests.formed_scoring import formed
from tests.genre_fixture import form_field

_SEEDS: tuple[int, ...] = (1000, 1001, 1002, 1003, 1004)
_SLICE: str = form_field(form="imitative", field="device_grammar")


def _entry_bars_of(plan) -> list[int]:
    """The DEVELOPMENT entry bars: the exposition's chain is the same on every seed by
    construction (one statement per voice from bar 1), so it says nothing about the draw."""
    return sorted(e.bar for e in plan.entries if e.cause not in ("", "exposition"))


def _plan_for(seed: int):
    from common.testing.dto_builders import a_brief, a_pair, a_scoring
    from planner.entry_planner_spans import _entry_bars
    import dataclasses
    # A REAL answer: the DTO subject's head carries no structural dominant, so a tonal answer
    # has nothing to answer at the fourth. A property of this fixture's subject, not of a genre.
    pair = dataclasses.replace(a_pair(), answer_type="real")
    brief = dataclasses.replace(
        a_brief(), seed=seed, device_grammar=_SLICE,
        # The frame is what the subject library is INDEXED by, so it must agree with the pair the
        # fixture hands over -- the engine asserts the identity and this is where it comes from.
        subject_length_bars=_entry_bars(pair),
        continuous_flow=bool(form_field(form="imitative", field="continuous_flow")))
    # The two-hand keyboard on its formation: the plan's root pins and template closes read it (K6).
    return formal_planner.plan(
        brief=brief, pair=pair, scoring=formed(a_scoring(), formation="keyboard_2"), tension_curve="arch")


def check_no_two_seeds_share_the_development_entry_grid() -> None:
    """The D018 signature test. Under the retired grid all five lists were identical."""
    grids = {seed: _entry_bars_of(_plan_for(seed)) for seed in _SEEDS}
    for a in _SEEDS:
        for b in _SEEDS:
            if a < b:
                assert grids[a] != grids[b], (
                    f"seeds {a} and {b} share the entry grid {grids[a]}: the development is on a "
                    f"period again")


def check_every_development_entry_has_a_cause_and_every_arrival_is_stated() -> None:
    """The invariants, exercised end to end on a real plan rather than a DTO."""
    for seed in _SEEDS:
        plan = _plan_for(seed)
        development = [e for e in plan.entries if e.cause not in ("", "exposition")]
        assert development, f"seed {seed} planned no development entry"
        assert all(e.cause for e in plan.entries), f"seed {seed} has an uncaused entry"
        assert all(ep.device for ep in plan.episodes), f"seed {seed} has an episode with no device"
        assert sum(1 for e in plan.entries if e.cause == "peroration") == 1
