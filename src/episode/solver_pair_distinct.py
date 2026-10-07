"""The episode pair solve on a DISTINCT-BODY pair (stage M4, `output/nvoice_parts/m4/design.md` revision 2; the parts
ruling item 3, L004: distinct bodies cross freely). Two readers the solve (`episode.solver_pair`) calls only where the
pair's two parts are two players (`enforce_no_cross` False):

- `oriented`: a vertical's (upper, lower) scale degrees by its OWN sounding pitch levels (A1), so a crossed vertical is
  judged by its real interval -- a crossed fifth is no longer read as a fourth. A unison keeps the part order's side
  (`partner_side`, the leader's `is_above`); a shared pair never calls it (the solve prunes its crossed and unison
  states first, so its orientation is the part order's everywhere).
- `collides`: the COLLISION the solve PRICES inside one repetition (S5.3; the checker's `part_collision`, a WARNING,
  so a cost and never a veto: operator ruling 2026-10-07):
  - a joint attack in unison whose previous JOINT attack was a unison too -- the checker's run of common onsets,
    whatever single-voice attacks lie between;
  - any position reached while one unison has sounded longer than `collision_max_beats` beats.
  No cadence exemption: the empty set is a subset of the checker's, so every collision the checker counts is priced and
  the search may price more (an episode carries no cadence arrival). Unison is compared in the solve's diatonic pitch
  levels; under an alteration the solve over-prices, the safe direction.

The checker reports what the episode emits (`check_piece`'s part faults; the cascade traces them,
`episode.render_finalise.episode_texture_faults`). A DP state is
(leader prev-prev, leader prev, follower prev-prev, follower prev) pitch levels, the state at merged position k the
vertical sounding from `onsets[k]`. Pure; no RNG.
"""
from __future__ import annotations

from collections.abc import Iterator
from fractions import Fraction

PairState = tuple[int, int, int, int]


def oriented(*, leader_deg: int, follower_deg: int, leader_pl: int, follower_pl_reg: int,
             leader_above: bool) -> tuple[int, int]:
    """(upper degree, lower degree) of one vertical of a distinct pair (module docstring)."""
    above: bool = leader_above if leader_pl == follower_pl_reg else leader_pl > follower_pl_reg
    return (leader_deg, follower_deg) if above else (follower_deg, leader_deg)


def collides(*, p: int, state: PairState, unison_now: bool, joint_now: bool, onsets: list[Fraction],
             joint: list[bool], reg_off: int, pred_map: list[dict[PairState, PairState | None]],
             held_limit: Fraction) -> bool:
    """Whether reaching merged position *p* from *state* -- the best path's state at p - 1 -- collides, priced (module
    docstring). *joint* marks the merged positions where both voices attack; *held_limit* is `collision_max_beats`
    beats of the metre."""
    if unison_now and joint_now and _last_joint_was_unison(p=p, state=state, joint=joint, reg_off=reg_off,
                                                           pred_map=pred_map):
        return True
    return _held_too_long(p=p, state=state, onsets=onsets, reg_off=reg_off, pred_map=pred_map, held_limit=held_limit)


def _path(*, p: int, state: PairState, pred_map: list[dict[PairState, PairState | None]]
          ) -> Iterator[tuple[int, PairState]]:
    """(k, the best path's state at k) for k = p - 1 down to the seed."""
    k, held = p - 1, state
    while True:
        yield k, held
        prior: PairState | None = pred_map[k][held]
        if prior is None:
            return
        held, k = prior, k - 1


def _last_joint_was_unison(*, p: int, state: PairState, joint: list[bool], reg_off: int,
                           pred_map: list[dict[PairState, PairState | None]]) -> bool:
    for k, held in _path(p=p, state=state, pred_map=pred_map):
        if joint[k]:
            return held[1] == held[3] + reg_off
    return False


def _held_too_long(*, p: int, state: PairState, onsets: list[Fraction], reg_off: int,
                   pred_map: list[dict[PairState, PairState | None]], held_limit: Fraction) -> bool:
    pitch: int = state[1]
    if pitch != state[3] + reg_off:
        return False
    since: Fraction = onsets[p - 1]
    for k, held in _path(p=p, state=state, pred_map=pred_map):
        if held[1] != pitch or held[3] + reg_off != pitch:
            break
        since = onsets[k]
    return onsets[p] - since > held_limit


def parks_on(*, leader_midis: list[int], grid: tuple[tuple[Fraction, Fraction], ...], pitch: int,
             limit: Fraction) -> bool:
    """Whether one run of a leader's consecutive attacks on *pitch* sounds longer than *limit*: the COLLISION
    of a leader parked on a held pedal (the dominant-pedal rep bypasses the pair solve,
    `episode.render_repetition_solve._pedal_clears_leader`)."""
    run: Fraction = Fraction(0)
    for midi, (_onset, duration) in zip(leader_midis, grid, strict=True):
        run = run + duration if midi == pitch else Fraction(0)
        if run > limit:
            return True
    return False
