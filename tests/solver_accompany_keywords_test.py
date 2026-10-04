"""The single-line solve's accompany keywords (docs/Tier3_Design/trio_continuo.md S9).

Must-pass: a SOFT last knot's window honours `forbidden_degrees` (a seam knot is a choice, so it is filtered like a
free position); without the set the knot lands on its anchor.
Must-reject (E007): a window every pitch of which is forbidden refuses loudly.
"""
from fractions import Fraction

import pytest

from episode.solver_path import solve_episode_voice
from episode.solver_types import EpisodeKnot
from episode.solver_types_config import load_solver_config

_F = Fraction
_RHYTHM = [(_F(0), _F(1, 4)), (_F(1, 4), _F(1, 4))]
_KNOTS = [EpisodeKnot(onset=_F(0), degree=1, pitch_level=0), EpisodeKnot(onset=_F(1, 4), degree=3, pitch_level=2)]


def _last(forbidden: list[frozenset[int]] | None) -> int:
    result = solve_episode_voice(rhythm_grid=_RHYTHM, knots=_KNOTS, existing_voice=None, pl_low=-3, pl_high=5,
                                 opening_degree=1, metre=(4, 4), mode="major", config=load_solver_config(),
                                 soft_last_window=2, soft_last_pull=100.0, forbidden_degrees=forbidden)
    assert result is not None
    return result.pitch_levels[-1]


def check_a_soft_last_knot_lands_on_its_anchor_when_nothing_is_forbidden() -> None:
    assert _last(None) == 2


def check_a_soft_last_knot_avoids_a_forbidden_degree_inside_its_window() -> None:
    landed: int = _last([frozenset(), frozenset({3})])
    assert landed != 2 and abs(landed - 2) <= 2, landed


def check_a_soft_last_knot_whose_whole_window_is_forbidden_is_refused() -> None:
    with pytest.raises(AssertionError, match="soft last knot"):
        _last([frozenset(), frozenset(range(1, 8))])
