"""An infeasible episode solve names where and why its search emptied (D003, #0377).

Both DP solves return None when one column keeps no state. A caller passing `infeasible_out` now
receives one `SolveDeath` for that column: its onset, each voice's candidates and what the surviving
states sounded, and how many transitions each hard constraint vetoed there.

Falsifiable: before the census a None came back with nothing appended, so every death check below
failed; and the census must report only on a death -- a solve that succeeds appends nothing.

The re-strikes these deaths are built on are UNPINNED: the repeated level is reached through a FREE
position that the capability bound leaves a single choice. A re-strike the skeleton pins on two
adjacent knots is exempt from the anti-stasis vetoes and solves (`episode_solver_pinned_restrike_test`).
"""
from fractions import Fraction

from common.testing.service_builders import a_solver_config
from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    SolverResult,
    solve_episode_pair,
    solve_episode_voice,
)
from episode.solver_infeasibility import SolveDeath, VoiceAtDeath

_METRE: tuple[int, int] = (4, 4)
_GRID: list[tuple[Fraction, Fraction]] = [
    (Fraction(0), Fraction(1, 4)), (Fraction(1, 4), Fraction(1, 4)), (Fraction(1, 2), Fraction(1, 2)),
]
_BAND: int = 7   # a diatonic octave either side of the opening, wide enough for every knot below


def _solo(
    *, knots: list[EpisodeKnot], deaths: list[SolveDeath], allowed: frozenset[int] | None = None,
) -> SolverResult | None:
    return solve_episode_voice(
        rhythm_grid=_GRID, knots=knots, existing_voice=None, pl_low=-_BAND, pl_high=_BAND,
        opening_degree=1, metre=_METRE, mode="major", config=a_solver_config(),
        comp_pl_low=-_BAND if allowed is not None else None,
        comp_pl_high=_BAND if allowed is not None else None,
        allowed_pls=allowed, infeasible_out=deaths,
    )


def check_a_solo_solve_that_must_restrike_reports_the_repeat_veto() -> None:
    """An octave leap onto pl 7 at a FREE position the bound leaves only pl 7, then a knot on pl 7:
    a solo line may never re-strike, the re-strike is not pinned (the first note is free), so the
    last column empties and the death names the repeat veto."""
    deaths: list[SolveDeath] = []
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=7),
    ]
    assert _solo(knots=knots, deaths=deaths, allowed=frozenset({7})) is None
    assert len(deaths) == 1, deaths
    death: SolveDeath = deaths[0]
    assert (death.onset, death.states, death.vetoes) == (Fraction(1, 2), 1, (("repeat", 1),)), death
    assert death.voices == (VoiceAtDeath(attacks=True, candidates=(7,), sounding=(7,)),), death


def check_a_feasible_solo_solve_reports_no_death() -> None:
    """The same line resolving to pl 5 instead of re-striking solves, and appends nothing."""
    deaths: list[SolveDeath] = []
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 4), degree=1, pitch_level=7),
        EpisodeKnot(onset=Fraction(1, 2), degree=6, pitch_level=5),
    ]
    assert _solo(knots=knots, deaths=deaths) is not None
    assert deaths == [], deaths


def check_a_pair_solve_whose_leader_must_restrike_names_the_leader_repeat_veto() -> None:
    """The joint solve's leader, like a cantus, may never re-strike: reaching pl 2 at a FREE position
    the bound leaves only pl 2, then a knot on pl 2 against a follower that steps down, the column
    empties on the leader-repeat veto alone, and the death records both voices -- the leader
    attacking {2} after 2, the follower attacking {-1} after 0."""
    deaths: list[SolveDeath] = []
    leader: PairVoiceInput = PairVoiceInput(
        rhythm_grid=_GRID,
        knots=[
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
        ],
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, is_above=True, base_pos=5 * 7,
        comp_pl_low=-_BAND, comp_pl_high=_BAND, allowed_pls=frozenset({2}),
    )
    follower: PairVoiceInput = PairVoiceInput(
        rhythm_grid=[(Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1, 2))],
        knots=[
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 2), degree=7, pitch_level=-1),
        ],
        pl_low=-_BAND, pl_high=_BAND, opening_degree=1, is_above=False, base_pos=4 * 7,
    )
    assert solve_episode_pair(
        leader=leader, follower=follower, metre=_METRE, mode="major", config=a_solver_config(),
        infeasible_out=deaths,
    ) is None
    assert len(deaths) == 1, deaths
    death: SolveDeath = deaths[0]
    assert (death.onset, death.states, death.vetoes) == (
        Fraction(1, 2), 1, (("leader_repeat", 1),)), death
    assert death.voices == (
        VoiceAtDeath(attacks=True, candidates=(2,), sounding=(2,)),
        VoiceAtDeath(attacks=True, candidates=(-1,), sounding=(0,)),
    ), death.voices
