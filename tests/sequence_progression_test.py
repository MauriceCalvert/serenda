"""A same-key D.sequence panel's step and harmony (W6 section 3.1, `planner.sequence_progression`).

The step is drawn from the slice's floor-3 runs, conditioned on the drift cap; the harmony is ONE
model shifted by the line's offset every unit, so the roots follow the interval (blind Bob, on the
panel that did not: *"The cells are never moved by a fixed interval, so this is not a
sequence"*). Fixtures are authored, or read from the committed artefact through the loader the
engine reads (E008).
"""
from __future__ import annotations

import random
from pathlib import Path

import pytest

from common.constants import SEED_EPISODE_HARMONY_SALT
from common.episode_transposition import sequence_offset
from planner.sequence_progression import (
    draw_step,
    load_sequence_steps,
    sequence_progression,
    units_of,
)

# The slice the imitative genres walk (ruling 5): a corpus slice, not a roster genre (M010).
_INVENTIONS: str = "inventions"


def _authored(*, tmp_path: Path, body: str) -> Path:
    path = tmp_path / "sequence_spans.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def check_the_committed_table_is_the_floor_three_runs() -> None:
    table = load_sequence_steps(slice_name=_INVENTIONS)
    assert table["D.sequence.down"] == ((-2, 4), (-1, 9), (3, 8))
    assert table["D.sequence.up"] == ((-3, 4), (1, 5), (2, 3))


def check_a_table_without_the_floor_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: the two-bar floor alone is not a heard sequence."""
    path = _authored(tmp_path=tmp_path, body=(
        "pooled:\n  min_bars_2:\n    D.sequence.down: {steps: {-1: 3}}\n"
        "    D.sequence.up: {steps: {1: 3}}\n"))
    with pytest.raises(AssertionError, match="min_bars_3"):
        load_sequence_steps(slice_name="fixture", path=path)


def check_a_zero_step_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a step of 0 is not a sequence."""
    path = _authored(tmp_path=tmp_path, body=(
        "pooled:\n  min_bars_3:\n    D.sequence.down: {steps: {0: 3}}\n"
        "    D.sequence.up: {steps: {1: 3}}\n"))
    with pytest.raises(AssertionError, match="folded diatonic step"):
        load_sequence_steps(slice_name="fixture", path=path)


def check_the_drift_cap_conditions_the_step() -> None:
    """Five units: a third (|2|, drift 8) is inadmissible; a step and a fifth are."""
    table = {"D.sequence.down": ((-2, 1000), (-1, 1), (3, 1))}
    drawn = {draw_step(device="D.sequence.down", units=5, table=table, rng=random.Random(s))
             for s in range(60)}
    assert drawn <= {-1, 3} and drawn, drawn
    assert draw_step(device="D.sequence.down", units=3,
                     table={"D.sequence.down": ((-2, 1),)}, rng=random.Random(0)) == -2


def check_a_table_the_cap_empties_is_refused() -> None:
    """MUST-REJECT: only thirds, over five units, leaves nothing admissible."""
    with pytest.raises(AssertionError, match="drift cap"):
        draw_step(device="D.sequence.up", units=5, table={"D.sequence.up": ((2, 3),)},
                  rng=random.Random(0))


@pytest.mark.parametrize("step", [-2, -1, 1, 2, 3, -3])
def check_every_unit_is_the_model_shifted_by_the_lines_offset(step: int) -> None:
    roots = sequence_progression(bars=4, unit=1, step=step, key="C", rng=random.Random(7))
    model = roots[:2]
    for u in range(4):
        shift = sequence_offset(step=step, unit=u)
        assert roots[2 * u:2 * u + 2] == tuple((d - 1 + shift) % 7 + 1 for d in model), (step, roots)


@pytest.mark.parametrize("seed", range(20))
def check_no_root_is_held_across_a_unit_seam(seed: int) -> None:
    roots = sequence_progression(bars=4, unit=1, step=-1, key="G", rng=random.Random(seed))
    assert all(roots[i] != roots[i + 1] for i in range(len(roots) - 1)), roots


def check_a_falling_fifth_sequence_walks_the_circle() -> None:
    """The bar roots of a +3 panel fall by fifths: each is a fourth above the last, folded."""
    roots = sequence_progression(bars=4, unit=1, step=3, key="C", rng=random.Random(5))
    firsts = roots[0::2]
    assert all((b - a) % 7 == 3 for a, b in zip(firsts, firsts[1:])), roots


def check_a_partial_last_unit_counts() -> None:
    assert units_of(bars=5, unit=2) == 3
    assert units_of(bars=4, unit=1) == 4


def _link(*, start_bar: int, bars: int, key: str, device: str = "link"):
    from dataclasses import replace

    from common.testing.dto_builders import a_episode_spec
    return replace(a_episode_spec(start_bar=start_bar, bars=bars, from_key=key, to_key=key,
                                  transposition_interval=0), device=device)


def check_a_link_into_its_own_key_closes_on_the_dominant() -> None:
    """Bob: "it gets there from IV, not V". A link whose next bar keeps its key ends on V."""
    from planner.progression_planner import assign_episode_progressions
    journey = [(1, "G"), (20, "D")]
    [ep] = assign_episode_progressions(
        [_link(start_bar=4, bars=4, key="G")], seed=3, voice_count=2, key_journey=journey)
    assert ep.harmonic_progression[-1] == 5, ep.harmonic_progression


def check_a_link_into_a_new_key_keeps_its_open_walk() -> None:
    """MUST-REJECT the old key's V before a NEW key's arrival: that approach is the arrival's."""
    from planner.progression_planner import assign_episode_progressions, plan_episode_progression
    journey = [(1, "G"), (8, "D")]
    [ep] = assign_episode_progressions(
        [_link(start_bar=4, bars=4, key="G")], seed=3, voice_count=2, key_journey=journey)
    open_walk = plan_episode_progression(
        bars=4, key="G", rng=random.Random(3 + SEED_EPISODE_HARMONY_SALT), voice_count=2)
    assert ep.harmonic_progression == open_walk


def check_only_a_link_is_closed() -> None:
    """A dominant-prep or a modulating panel keeps its own harmony: the close is the link's."""
    from planner.progression_planner import assign_episode_progressions, plan_episode_progression
    journey = [(1, "G"), (20, "D")]
    [ep] = assign_episode_progressions(
        [_link(start_bar=4, bars=4, key="G", device="D.modulate")], seed=3, voice_count=2,
        key_journey=journey)
    assert ep.harmonic_progression == plan_episode_progression(
        bars=4, key="G", rng=random.Random(3 + SEED_EPISODE_HARMONY_SALT), voice_count=2)
