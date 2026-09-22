"""Pairwise soft-cost term functions for the episode solver.

Each term prices one voice against a partner and is a pure function of its
arguments and a `SolverConfig`: it reads no module-level mutable state and
mutates none of its arguments. The orientation frame differs between the leader
path (`_find_path`) and the pair path (`solve_episode_pair`); those forks are
deliberately NOT unified.

The W4 beat-octave price is NOT here: it compares a vertical with the previous
BEAT's, which may lie several merged onsets back, so it reads the pair DP's
states and backpointers rather than one partner's two pitches, and lives in
`episode.solver_costs_beat` (`beat_octave_term`). `interval_quality_cost` below
is on no live path (only the reference `transition_cost` calls it); the pair
loop inlines its strong-beat perfect price beside the beat term.

Re-exported through the `episode.solver_costs` facade so external callers keep
their original import path.
"""
from __future__ import annotations

from episode.solver_types import (
    PERFECT_INTERVAL_CLASSES,
    SolverConfig,
)
from episode.voice_leading import (
    DissonanceClass,
    dissonance_class,
    is_crossed,
)


def motion_cost(
    prev_follower_pl: int,
    curr_follower_pl: int,
    prev_leader_pl: int,
    curr_leader_pl: int,
    config: SolverConfig,
) -> float:
    f_dir: int = curr_follower_pl - prev_follower_pl
    l_dir: int = curr_leader_pl - prev_leader_pl
    if f_dir * l_dir < 0:
        return config.contrary_bonus
    if f_dir == 0 or l_dir == 0:
        return config.oblique_bonus
    return config.similar_penalty


def direct_perfect_cost(
    prev_follower_pl: int,
    curr_follower_pl: int,
    prev_leader_pl: int,
    curr_leader_pl: int,
    curr_follower_degree: int,
    curr_leader_degree: int,
    config: SolverConfig,
) -> float:
    f_dir: int = curr_follower_pl - prev_follower_pl
    l_dir: int = curr_leader_pl - prev_leader_pl
    if f_dir == 0 or l_dir == 0:
        return 0.0
    if f_dir * l_dir < 0:
        return 0.0
    arrival_iv: int = (curr_follower_degree - curr_leader_degree) % 7
    if arrival_iv in PERFECT_INTERVAL_CLASSES:
        return config.direct_perfect_cost
    return 0.0


def dissonance_at_departure(
    follower_degree: int,
    leader_degree: int,
    beat_strength: str,
    approach_pl: int | None,
    departure_pl: int,
    follower_pl: int,
    leader_pl: int,
    mode: str,
    config: SolverConfig,
) -> float:
    # Classify the vertical via the shared taxonomy (#0090). CONSONANCE returns
    # zero; the tritone surcharge rides only on the TRITONE class, exactly as
    # the former open-coded `is_tritone` flag did. The strong/weak-beat policy
    # below is this caller's own.
    cls: DissonanceClass = dissonance_class(
        upper_degree=follower_degree, lower_degree=leader_degree, mode=mode,
    )
    if cls == DissonanceClass.CONSONANCE:
        return 0.0

    tritone: float = (
        config.tritone_surcharge if cls == DissonanceClass.TRITONE else 0.0
    )

    # Dissonant interval (or tritone override)
    if beat_strength == "strong":
        # Suspension check
        if (
            approach_pl is not None
            and approach_pl == follower_pl
            and departure_pl == follower_pl - 1
        ):
            return config.suspension_reward + tritone

        # Accented passing tone
        if approach_pl is not None:
            approach_step: int = abs(follower_pl - approach_pl)
            departure_step: int = abs(departure_pl - follower_pl)
            approach_dir: int = follower_pl - approach_pl
            departure_dir: int = departure_pl - follower_pl
            if (
                approach_step == 1
                and departure_step == 1
                and approach_dir != 0
                and departure_dir != 0
                and (approach_dir > 0) == (departure_dir > 0)
            ):
                return config.accented_passing_cost + tritone

        return config.unprepared_strong_dissonance + tritone

    # Weak beat dissonance classification
    approach_by_step: bool = (
        approach_pl is not None and abs(follower_pl - approach_pl) == 1
    )
    departure_by_step: bool = abs(departure_pl - follower_pl) == 1

    if approach_by_step and departure_by_step:
        weak_cost: float = config.passing_tone_cost
    elif approach_by_step or departure_by_step:
        weak_cost = config.half_resolved_cost
    else:
        weak_cost = config.unresolved_dissonance_cost

    if beat_strength == "moderate":
        weak_cost *= config.moderate_beat_multiplier

    return weak_cost + tritone


def spacing_cost(
    follower_pl: int,
    leader_pl: int,
    config: SolverConfig,
) -> float:
    distance: int = abs(follower_pl - leader_pl)

    if distance < config.spacing_critical:
        return (
            config.cost_spacing_critical * (config.spacing_critical - distance)
            + config.cost_spacing_tight * (config.spacing_tight - config.spacing_critical)
        )
    if distance < config.spacing_tight:
        return config.cost_spacing_tight * (config.spacing_tight - distance)
    if distance < config.ideal_spacing_low:
        return 2.0 * (config.ideal_spacing_low - distance)
    if distance <= config.ideal_spacing_high:
        return 0.0
    if distance <= config.spacing_wide:
        return config.cost_spacing_wide * (distance - config.ideal_spacing_high)
    above_wide: float = config.cost_spacing_wide * (config.spacing_wide - config.ideal_spacing_high)
    return above_wide + config.cost_spacing_extreme * (distance - config.spacing_wide)


def interval_quality_cost(
    follower_degree: int,
    leader_degree: int,
    beat_strength: str,
    config: SolverConfig,
) -> float:
    if beat_strength != "strong":
        return 0.0
    iv: int = (follower_degree - leader_degree) % 7
    if iv in PERFECT_INTERVAL_CLASSES:
        return config.perfect_on_strong_cost
    return 0.0


def voice_crossing_cost(
    follower_pl: int,
    leader_pl: int,
    is_above: bool,
    config: SolverConfig,
) -> float:
    # SUBSUMED, retained inert: since solve_episode_pair prunes every crossed
    # vertical as an infeasible DP state (the hard non-crossing veto, L004/#0318),
    # this soft term is provably 0 on every surviving state under the default
    # enforce_no_cross=True. It stays as the consort path's (enforce_no_cross=False)
    # soft discouragement and to keep the memoised cost tuple stable; removing it
    # would perturb the tuning for no benefit.
    # `is_above` is the LEADER's side (the kernel's contract), so the FOLLOWER
    # is on the opposite side; a crossing is the follower landing on the wrong
    # side of the leader. The shared predicate decides crossing (#0090); the
    # depth/cost weighting is this caller's own policy.
    if not is_crossed(
        pos=follower_pl, other_pos=leader_pl, pos_is_above=not is_above,
    ):
        return 0.0
    depth: int = abs(follower_pl - leader_pl)
    return config.voice_crossing_base + config.voice_crossing_per_step * depth
