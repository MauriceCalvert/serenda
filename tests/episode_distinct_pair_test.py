"""Stage M4 (output/nvoice_parts/m4/design.md revision 2): a distinct-body pair on the imitative path crosses freely,
never fuses or collides.

MUST REJECT: a crossed fifth read as a fourth (A1); a joint unison after a joint unison admitted because a single-voice
attack lies between (the checker's run); a unison held past the bound admitted; a pedal the leader parks on past the
bound cleared; an episode's collision between two players unreported, a forced collision refused or left unpriced
(operator ruling 2026-10-07: priced, never vetoed); the entry grid's side tiebreak dropped between two
players (S66's side stays until T1: Bob refused the seat it chose without one); S10 raised between two players.
"""
from fractions import Fraction

import pytest

from common.domain import Note
from common.formation_load import load_formation
from episode.episode_solver import EpisodeKnot, PairVoiceInput, solve_episode_pair
from episode.render_finalise import episode_texture_faults
from episode.render_solve import _SOFT_KNOT_WINDOWS, _solve_with_window_escalation
from episode.render_types import RawEpisodeNote
from episode.solver_pair_distinct import collides, oriented, parks_on
from planner.entry_planner_crossing import crossing_vertical_count
from tests.formed_scoring import formed
from common.testing.dto_builders import a_instrument, a_scoring
from common.testing.scoring_builders import a_keyboard_scoring

_Q = Fraction(1, 4)


def check_a_crossed_vertical_is_oriented_by_its_own_pitches() -> None:
    # The leader is the upper part, but here it sounds BELOW the follower: the follower is the upper voice.
    assert oriented(leader_deg=0, follower_deg=4, leader_pl=3, follower_pl_reg=7, leader_above=True) == (4, 0)
    assert oriented(leader_deg=4, follower_deg=0, leader_pl=7, follower_pl_reg=3, leader_above=True) == (4, 0)
    # A unison keeps the part order's side.
    assert oriented(leader_deg=2, follower_deg=2, leader_pl=5, follower_pl_reg=5, leader_above=False) == (2, 2)


def _walk(*states, onsets, joint):
    """A best path of *states* at merged positions 0..n-1 (pred_map), the state at n-1 the caller's."""
    pred_map = [{states[0]: None}] + [{states[k]: states[k - 1]} for k in range(1, len(states))]
    return dict(state=states[-1], onsets=list(onsets), joint=list(joint), reg_off=0, pred_map=pred_map,
                held_limit=_Q)


def check_a_joint_unison_after_a_joint_unison_collides_across_a_single_voice_attack() -> None:
    # q0 both strike G/G; q1 the leader alone strikes A; p=2 both strike G/G: a run of two joint unisons.
    path = _walk((5, 5, 5, 5), (5, 6, 5, 5), onsets=[0, _Q / 2, _Q], joint=[True, False, True])
    assert collides(p=2, unison_now=True, joint_now=True, **path)


def check_a_single_passing_unison_survives() -> None:
    path = _walk((5, 7, 5, 5), (7, 6, 5, 5), onsets=[0, _Q / 2, _Q], joint=[True, False, True])
    assert not collides(p=2, unison_now=True, joint_now=True, **path)


def check_a_unison_held_past_the_bound_collides() -> None:
    held = _walk((5, 5, 5, 5), onsets=[0, 2 * _Q], joint=[True, True])
    assert collides(p=1, unison_now=False, joint_now=False, **held)
    short = _walk((5, 5, 5, 5), onsets=[0, _Q / 2], joint=[True, True])
    assert not collides(p=1, unison_now=False, joint_now=False, **short)


def check_a_leader_parked_on_the_pedal_past_the_bound_collides() -> None:
    grid = ((Fraction(0), _Q), (_Q, _Q), (2 * _Q, _Q))
    assert parks_on(leader_midis=[62, 62, 64], grid=grid, pitch=62, limit=_Q)
    assert not parks_on(leader_midis=[62, 64, 62], grid=grid, pitch=62, limit=_Q)


def _duo():
    return formed(a_scoring(assignments={0: a_instrument(name="flute", sounding_low=60, sounding_high=96, body="player_1"),
                                         1: a_instrument(name="cello", sounding_low=36, sounding_high=76,
                                                         body="player_2")}), formation="duo_2")


def _raw(pitches: list[int], *, offset: Fraction = Fraction(0)) -> list[RawEpisodeNote]:
    return [RawEpisodeNote(onset=_Q * i + offset, duration=_Q, rep=0, pl=0, base_pos=0, degree=1, midi=p)
            for i, p in enumerate(pitches)]


def check_an_episode_that_collides_between_two_players_is_reported_not_refused() -> None:
    """The emit gate is a REPORT (operator ruling 2026-10-07: part_collision is a checker WARNING): a colliding
    episode's faults are returned for the cascade to trace, nothing raises. MUST REJECT: a collision not reported
    between two players; one reported between one player's hands, or between players kept apart."""
    colliding = {0: _raw([67] * 4), 1: _raw([67] * 4)}
    reported = episode_texture_faults(raw=colliding, metre=(4, 4), scoring=_duo())
    assert reported and all(f.kind in ("part_collision", "part_fusion") for f in reported), reported
    apart = {0: _raw([72 + 2 * (i % 2) for i in range(4)]), 1: _raw([48 + 3 * (i % 2) for i in range(4)], offset=_Q / 2)}
    assert episode_texture_faults(raw=apart, metre=(4, 4), scoring=_duo()) == []
    assert episode_texture_faults(raw=colliding, metre=(4, 4), scoring=a_keyboard_scoring(voice_count=2)) == []


def _pinned_unison(n: int) -> tuple[PairVoiceInput, PairVoiceInput]:
    """Both voices pinned to one pitch at every knot: no path avoids the collision."""
    grid = [(_Q * i, _Q) for i in range(n)]
    knots = [EpisodeKnot(onset=_Q * i, degree=1, pitch_level=0) for i in range(n)]
    return (PairVoiceInput(rhythm_grid=grid, knots=knots, pl_low=-7, pl_high=7, opening_degree=1, is_above=True,
                           base_pos=0),
            PairVoiceInput(rhythm_grid=grid, knots=list(knots), pl_low=-7, pl_high=7, opening_degree=1,
                           is_above=False, base_pos=0))


def check_a_forced_collision_is_priced_not_refused() -> None:
    """The pair solve PRICES a collision (operator ruling 2026-10-07): a pair with no collision-free path solves and
    reports what it paid (`SolverResult.priced`). MUST REJECT: None (the old veto), or a collision left unpriced."""
    leader, follower = _pinned_unison(2)
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major",
                             enforce_no_cross=False, collision_beats=1)
    assert out is not None, "a forced collision must be priced, never refused"
    assert out[0].priced == out[1].priced >= 1, (out[0].priced, out[1].priced)


def check_a_clean_distinct_pair_prices_nothing() -> None:
    leader, follower = _pinned_unison(1)
    out = solve_episode_pair(leader=leader, follower=follower, metre=(4, 4), mode="major",
                             enforce_no_cross=False, collision_beats=1)
    assert out is not None and out[0].priced == 0


def check_the_window_escalation_ranks_priced_results() -> None:
    """A priced result does not end the escalation; when every window is priced the fewest wins, the narrowest on a
    tie. MUST REJECT: the first feasible result taken while a wider window is clean."""
    widths: tuple[int, ...] = _SOFT_KNOT_WINDOWS
    assert len(widths) == 3, widths
    hits = {widths[0]: 2, widths[1]: 0, widths[2]: 1}
    assert _solve_with_window_escalation(solve=lambda w: w, priced=lambda w: hits[w]) == (widths[1], widths[1])
    all_priced = {widths[0]: 2, widths[1]: 1, widths[2]: 1}
    assert _solve_with_window_escalation(solve=lambda w: w, priced=lambda w: all_priced[w]) == (widths[1], widths[1])
    assert _solve_with_window_escalation(solve=lambda w: w) == (widths[0], widths[0])


def check_the_entry_grid_ranks_the_partner_side_between_two_players_as_within_one_body() -> None:
    """A tiebreak below every fault term, never a refusal: the crossing itself stays texture between two players."""
    crossed = [Note(pitch=60, onset=Fraction(0), duration=_Q, voice=0, degree=1),
               Note(pitch=72, onset=Fraction(0), duration=_Q, voice=1, degree=1)]
    for name in ("duo_2", "keyboard_2"):
        assert crossing_vertical_count(notes=crossed, lead_voice=0, cs_voice=1, formation=load_formation(name)) == 1, name
