"""The crossing PRICE in the episode pair solve (L004/#0318 as amended, operator ruling 2026-10-07: "cost and only
for keyboards").

`solve_episode_pair` prices every crossed or unison vertical between one player's two hands (`shared_crossing_cost`,
above every other term) and counts it on the path (`SolverResult.priced`), so the co-solve finds a non-crossing
realisation where one exists and crosses only where none does -- it never refuses for a crossing. Consort callers
pass `enforce_no_cross=False`: register inversion between separate players is texture and carries no price. The
crossed SEED is priced once on every path; a seed UNISON is not priced (it was always admitted).

MUST REJECT: a forced crossing refused (the old veto), or seated unpriced; a crossing priced between two players; a
crossed seed refused; a unison seed priced; the report missing a crossing between one player's hands, or naming one
between two players.
"""
from __future__ import annotations

from fractions import Fraction

from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    solve_episode_pair,
)
from episode.render_finalise import episode_texture_faults
from episode.render_types import RawEpisodeNote
from episode.solver_infeasibility import SolveDeath
from episode.voice_leading import is_crossed
from common.testing.dto_builders import a_instrument, a_scoring
from common.testing.scoring_builders import a_keyboard_scoring
from tests.formed_scoring import formed


def _quarter_grid(n: int) -> list[tuple[Fraction, Fraction]]:
    return [(Fraction(i, 4), Fraction(1, 4)) for i in range(n)]


def _forced_crossing_pair() -> tuple[PairVoiceInput, PairVoiceInput]:
    """Leader (declared ABOVE) pinned BELOW the follower at every knot, in CONTRARY motion (no parallel), so the
    crossing is the one thing the solve can price -- an all-knot pin leaves it no escape."""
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


def _crossed_seed_pair(follower_seed_pl: int, follower_next_pl: int) -> tuple[PairVoiceInput, PairVoiceInput]:
    """Leader (declared ABOVE) opens on pl 0 and rises to pl 4; the follower opens on *follower_seed_pl* and falls to
    *follower_next_pl* -- contrary motion into a consonance, so the SECOND vertical is clean and only the seed can be
    priced. (2, 0) opens the follower a third ABOVE the leader, a crossed seed, into an open fifth; (0, -5) opens it on
    the leader's own pitch, a unison, into a tenth."""
    grid = _quarter_grid(2)
    leader = PairVoiceInput(
        rhythm_grid=grid,
        knots=[EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
               EpisodeKnot(onset=Fraction(1, 4), degree=5, pitch_level=4)],
        pl_low=-7, pl_high=7, opening_degree=1, is_above=True, base_pos=0,
    )
    follower = PairVoiceInput(
        rhythm_grid=grid,
        knots=[EpisodeKnot(onset=Fraction(0), degree=1 + follower_seed_pl, pitch_level=follower_seed_pl),
               EpisodeKnot(onset=Fraction(1, 4), degree=1 + (follower_next_pl % 7), pitch_level=follower_next_pl)],
        pl_low=-7, pl_high=7, opening_degree=1, is_above=False, base_pos=0,
    )
    return leader, follower


def check_a_forced_crossing_is_priced_not_refused() -> None:
    leader, follower = _forced_crossing_pair()
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major")
    assert out is not None, "a forced crossing between one player's hands is priced, never refused"
    lr, fr = out
    assert lr.pitch_levels[0] < fr.pitch_levels[0]
    assert lr.priced == fr.priced == 2, (lr.priced, fr.priced)


def check_a_consort_crosses_unpriced() -> None:
    """enforce_no_cross=False (separate players): the same pinned pair solves to its crossed realisation, unpriced."""
    leader, follower = _forced_crossing_pair()
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major",
                             enforce_no_cross=False, collision_beats=1)
    assert out is not None
    lr, fr = out
    assert lr.pitch_levels[0] < fr.pitch_levels[0] and lr.priced == 0


def check_a_crossed_seed_is_priced_not_refused() -> None:
    """Duetto Dm/1030 bar 8: both first knots are hard pins, so a crossed seed has no path to steer to. It is priced
    once and the solve goes on: no death is reported."""
    leader, follower = _crossed_seed_pair(follower_seed_pl=2, follower_next_pl=0)
    deaths: list[SolveDeath] = []
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major", infeasible_out=deaths)
    assert out is not None and deaths == [], (out, deaths)
    assert out[0].pitch_levels[0] < out[1].pitch_levels[0] and out[0].priced == 1


def check_a_crossed_seed_is_unpriced_for_a_consort() -> None:
    leader, follower = _crossed_seed_pair(follower_seed_pl=2, follower_next_pl=0)
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major", enforce_no_cross=False,
                             collision_beats=1)
    assert out is not None and out[0].priced == 0


def check_a_unison_seed_is_not_priced() -> None:
    """A seed unison was always admitted (the checker grades it a warning, #0325), so the pair opening on one pitch
    solves clean."""
    leader, follower = _crossed_seed_pair(follower_seed_pl=0, follower_next_pl=-5)
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major")
    assert out is not None and out[0].pitch_levels[0] == out[1].pitch_levels[0] == 0
    assert out[0].priced == 0


def check_is_crossed_unison_is_not_a_crossing() -> None:
    """The predicate's boundary: two voices on the SAME realised position have not crossed (strict `<`/`>`)."""
    assert not is_crossed(pos=5, other_pos=5, pos_is_above=True)
    assert not is_crossed(pos=5, other_pos=5, pos_is_above=False)
    assert is_crossed(pos=4, other_pos=5, pos_is_above=True)
    assert is_crossed(pos=6, other_pos=5, pos_is_above=False)


def _raw(pitches: list[int]) -> list[RawEpisodeNote]:
    return [RawEpisodeNote(onset=Fraction(i, 4), duration=Fraction(1, 4), rep=0, pl=0, base_pos=0, degree=1, midi=p)
            for i, p in enumerate(pitches)]


def check_the_report_names_a_crossing_between_one_players_hands_only() -> None:
    """The emit gate is a REPORT: a crossing is returned for the cascade to trace, nothing raises; between two
    players crossing is texture and is not reported."""
    crossed = {0: _raw([60, 62]), 1: _raw([64, 65])}   # voice 0 is the upper hand, under the lower one
    reported = episode_texture_faults(raw=crossed, metre=(4, 4), scoring=a_keyboard_scoring(voice_count=2))
    assert [f.kind for f in reported] and all(f.kind == "voice_crossing" for f in reported), reported
    duo = formed(a_scoring(assignments={
        0: a_instrument(name="violin", sounding_low=55, sounding_high=96, body="player_1"),
        1: a_instrument(name="cello", sounding_low=36, sounding_high=76, body="player_2")}), formation="duo_2")
    assert not [f for f in episode_texture_faults(raw=crossed, metre=(4, 4), scoring=duo) if f.kind == "voice_crossing"]
