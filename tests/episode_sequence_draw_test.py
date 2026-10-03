"""Woven EPISODES draw their sequence step (`planner.episode_sequence_draw`) and the march follows the plan
(`weave.weave_march_plan`), 2026-10-03.

Must-reject first (E007): no slice named, a slice the table lacks, a table missing a type, an episode of no unit. Then
the draw (the four types, never the previous episode's, a step only within the drift cap) and the planned levels (the
roots' folded steps, register-neutral; None outside a sequenced episode).
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import EPISODE_DRIFT_CAP_DIATONIC
from planner.episode_sequence_draw import draw_episode_steps, load_episode_steps


def _table(tmp: Path, steps: dict) -> Path:
    path = tmp / "episode_sequences.yaml"
    path.write_text(yaml.safe_dump({"slices": {"fx": {"bar": {"steps": steps}}}}), encoding="utf-8")
    return path


def check_no_slice_refused() -> None:
    with pytest.raises(AssertionError, match="none was named"):
        load_episode_steps(slice_name="")


def check_unknown_slice_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no slice 'gx'"):
        load_episode_steps(slice_name="gx", path=_table(tmp_path, {3: 1, -3: 1, 1: 1, -1: 1}))


def check_a_missing_type_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="must count every step"):
        load_episode_steps(slice_name="fx", path=_table(tmp_path, {3: 5, -3: 2, 1: 4}))


def check_episode_of_no_unit_refused() -> None:
    with pytest.raises(AssertionError, match="at least one"):
        draw_episode_steps(units=[2, 0], slice_name="wtc4", seed=1)


def check_shipped_slices_load_the_four_types() -> None:
    for slice_name in ("wtc4", "organ_trios", "trio_sonatas"):
        assert [s for s, _c in load_episode_steps(slice_name=slice_name)] == [3, -3, 1, -1]


@pytest.mark.parametrize("seed", range(12))
def check_no_two_adjacent_episodes_share_a_step(seed: int) -> None:
    steps = draw_episode_steps(units=[3, 2, 4, 2, 3, 2, 2, 3], slice_name="wtc4", seed=seed)
    assert all(a != b for a, b in zip(steps, steps[1:])) and set(steps) <= {3, -3, 1, -1}


def check_a_panel_draws_in_its_own_direction() -> None:
    """A walked D.sequence.down panel draws the falling fifth or the step down, an .up panel their reverse, whatever
    the episode before it drew."""
    for seed in range(12):
        steps = draw_episode_steps(units=[2, 3, 3, 2], slice_name="organ_trios", seed=seed,
                                   devices=["link", "D.sequence.down", "D.sequence.up", "link"])
        assert steps[1] in (3, -1) and steps[2] in (-3, 1)


def check_a_long_episode_draws_a_fifth() -> None:
    """A step of 1 drifts a degree a unit: past the cap only the folded fifth (register-neutral) is admissible."""
    long: int = EPISODE_DRIFT_CAP_DIATONIC + 2
    for seed in range(8):
        assert all(abs(s) == 3 for s in draw_episode_steps(units=[long, long], slice_name="wtc4", seed=seed))


def check_planned_levels_follow_the_roots(monkeypatch: pytest.MonkeyPatch) -> None:
    """A falling-fifths plan (roots 1 4 7 3 6 2 per half bar, each a fourth up) marches 0 3 -1 2 ...; a chunk outside
    the sequenced window, or with no grid, is the parity march (None)."""
    from common.domain import HarmonicGrid
    from weave.weave_march_plan import planned_levels

    class _Slot:
        def __init__(self, degree: int) -> None:
            self.root_pc, self.local_key = (0, 5, 11, 4, 9, 2)[degree], "C"

    class _Cx:
        metre = (4, 4)
        march_spans = ((Fraction(0), Fraction(3)),)

    monkeypatch.setattr("weave.weave_march_plan.slot_at", lambda grid, onset: _Slot(int(onset * 2)))
    grid = HarmonicGrid.__new__(HarmonicGrid)
    assert planned_levels(cx=_Cx(), grid=grid, onset=Fraction(0), copies=4) == (0, 3, -1, 2)
    assert planned_levels(cx=_Cx(), grid=grid, onset=Fraction(2), copies=4) is None   # runs past the window
    assert planned_levels(cx=_Cx(), grid=None, onset=Fraction(0), copies=2) is None
