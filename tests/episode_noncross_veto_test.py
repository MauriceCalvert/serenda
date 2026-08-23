"""The temporal non-crossing veto in the episode pair solve (L004/#0318).

`solve_episode_pair` prunes every crossed vertical as an infeasible DP state (the
hard temporal non-crossing veto), so the co-solve either finds a non-crossing
realisation or -- when the pinned knots admit none -- returns None (the seat /
subject residue the planner must fix, #0054). Consort callers pass
`enforce_no_cross=False`, keeping register inversion between independent
instruments idiomatic. Unison is NOT a crossing (`is_crossed` is strict).

The clean-pair-still-feasible direction is covered by
`CheckSolveEpisodePair.check_clean_pair_returns_knots` (the veto must not distort
a non-crossing skeleton); these tests cover the veto firing, its consort
inertness, and the unison boundary.
"""
from __future__ import annotations

from fractions import Fraction

from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    solve_episode_pair,
)
from episode.voice_leading import is_crossed


def _quarter_grid(n: int) -> list[tuple[Fraction, Fraction]]:
    return [(Fraction(i, 4), Fraction(1, 4)) for i in range(n)]


def _forced_crossing_pair() -> tuple[PairVoiceInput, PairVoiceInput]:
    """Leader (declared ABOVE) pinned BELOW the follower at every knot, in
    CONTRARY motion (no parallel), so the ONLY reason a realised path is refused
    is the crossing itself -- an all-knot pin leaves the solver no escape."""
    grid = _quarter_grid(2)
    leader = PairVoiceInput(
        rhythm_grid=grid,
        knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
               EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1)],
        pl_low=-7, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
    )
    follower = PairVoiceInput(
        rhythm_grid=grid,
        knots=[EpisodeKnot(onset=Fraction(0), degree=6, pitch_level=5),
               EpisodeKnot(onset=Fraction(1, 4), degree=5, pitch_level=4)],
        pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
    )
    return leader, follower


class CheckTemporalNonCrossVeto:
    def check_veto_refuses_a_forced_crossing(self) -> None:
        """FALSIFIES the veto: with enforce_no_cross (default True) a pair pinned
        into a crossing at every knot has no feasible non-crossing path -> None.
        Delete the `is_crossed` prune in solve_episode_pair and this returns a
        (crossed) result."""
        leader, follower = _forced_crossing_pair()
        out = solve_episode_pair(
            leader=leader, follower=follower, metre=(4, 4), mode="major",
        )
        assert out is None, "a forced crossing must be infeasible under the veto"

    def check_consort_keeps_the_crossing(self) -> None:
        """enforce_no_cross=False (a distinct-body consort) does NOT veto the
        crossing: register inversion between independent instruments is idiomatic,
        so the same pinned pair solves to its crossed realisation (the leader,
        declared above, sounds below the follower)."""
        leader, follower = _forced_crossing_pair()
        out = solve_episode_pair(
            leader=leader, follower=follower, metre=(4, 4), mode="major",
            enforce_no_cross=False,
        )
        assert out is not None, "consort inversion must remain feasible"
        lr, fr = out
        assert lr.pitch_levels[0] < fr.pitch_levels[0], (
            f"consort crossing must be kept: leader {lr.pitch_levels} "
            f"follower {fr.pitch_levels}"
        )

    def check_is_crossed_unison_is_not_a_crossing(self) -> None:
        """The veto's boundary: two voices on the SAME realised position have not
        crossed (strict `<`/`>`, never `<=`/`>=`), so a unison never trips it."""
        assert not is_crossed(pos=5, other_pos=5, pos_is_above=True)
        assert not is_crossed(pos=5, other_pos=5, pos_is_above=False)
        assert is_crossed(pos=4, other_pos=5, pos_is_above=True)
        assert is_crossed(pos=6, other_pos=5, pos_is_above=False)
