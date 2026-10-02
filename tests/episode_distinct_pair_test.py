"""Stage M4 (output/nvoice_parts/m4/design.md revision 2): a distinct-body pair on the imitative path crosses freely,
never fuses or collides.

MUST REJECT: a crossed fifth read as a fourth (A1); a joint unison after a joint unison admitted because a single-voice
attack lies between (the checker's run); a unison held past the bound admitted; a pedal the leader parks on past the
bound cleared; an episode that collides between two players emitted; the entry grid's side tiebreak dropped between two
players (S66's side stays until T1: Bob refused the seat it chose without one); S10 raised between two players.
"""
from fractions import Fraction

import pytest

from common.domain import Note
from common.formation_load import load_formation
from episode.render_finalise import _assert_no_episode_part_faults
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


def check_an_episode_that_collides_between_two_players_is_refused() -> None:
    colliding = {0: [Note(pitch=67, onset=_Q * i, duration=_Q, voice=0, degree=5) for i in range(4)],
                 1: [Note(pitch=67, onset=_Q * i, duration=_Q, voice=1, degree=5) for i in range(4)]}
    with pytest.raises(AssertionError, match="part fault between two players"):
        _assert_no_episode_part_faults(natural_by_voice=colliding, metre=(4, 4), scoring=_duo())
    apart = {0: [Note(pitch=72 + 2 * (i % 2), onset=_Q * i, duration=_Q, voice=0, degree=1) for i in range(4)],
             1: [Note(pitch=48 + 3 * (i % 2), onset=_Q * i + _Q / 2, duration=_Q, voice=1, degree=1) for i in range(4)]}
    _assert_no_episode_part_faults(natural_by_voice=apart, metre=(4, 4), scoring=_duo())
    _assert_no_episode_part_faults(natural_by_voice=colliding, metre=(4, 4), scoring=a_keyboard_scoring(voice_count=2))


def check_the_entry_grid_ranks_the_partner_side_between_two_players_as_within_one_body() -> None:
    """A tiebreak below every fault term, never a refusal: the crossing itself stays texture between two players."""
    crossed = [Note(pitch=60, onset=Fraction(0), duration=_Q, voice=0, degree=1),
               Note(pitch=72, onset=Fraction(0), duration=_Q, voice=1, degree=1)]
    for name in ("duo_2", "keyboard_2"):
        assert crossing_vertical_count(notes=crossed, lead_voice=0, cs_voice=1, formation=load_formation(name)) == 1, name
