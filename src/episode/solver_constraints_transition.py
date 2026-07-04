"""The tested composite transition cost (section 5.16).

`transition_cost` is the falsifiable REFERENCE surface for the single-voice
cost model: production-dead (only tests call it -- `_find_path` inlines its own
hot-loop copy for performance) but kept as the documented, unit-tested
expression of the rules, and wired to the shared `solver_costs` functions so
the reference cannot drift from the terms `_voice_melodic_cost` also calls.

The two term-collectors return their costs in accumulation order: dict
insertion order IS the summation order the caller relies on for byte-identity.
This function is pure: no module-level mutable state, no argument mutation. It
lives in a sibling of `solver_constraints`, which re-exports it for the stable
public path.
"""
from __future__ import annotations

from episode.solver_constraints_hard import _transition_hard_veto
from episode.solver_costs import (
    chord_tone_cost,
    contour_cost,
    direct_perfect_cost,
    dissonance_at_departure,
    interval_quality_cost,
    leap_recovery_cost,
    motion_cost,
    phrase_position_cost,
    pitch_return_cost,
    run_penalty,
    spacing_cost,
    step_cost,
    voice_crossing_cost,
    zigzag_cost,
)
from episode.solver_types import (
    INF,
    SolverConfig,
    _pl_to_degree,
)


def _transition_melodic_costs(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    curr_degree: int,
    curr_beat_strength: str,
    run_count: int,
    phrase_position: float,
    target_pl: int,
    contour_target_pl: int,
    chord_tones: frozenset[int] | None,
    config: SolverConfig,
) -> dict[str, float]:
    """Always-applies melodic terms, in accumulation order (insertion order is
    the summation order the caller relies on for byte-identity)."""
    terms: dict[str, float] = {}
    terms["step"] = step_cost(prev_pl=prev_pl, curr_pl=curr_pl, config=config)
    terms["leap_recovery"] = leap_recovery_cost(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    terms["zigzag"] = zigzag_cost(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    terms["pitch_return"] = pitch_return_cost(
        prev_prev_pl=prev_prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    terms["run"] = run_penalty(run_count=run_count, config=config)
    terms["chord_tone"] = chord_tone_cost(
        follower_degree=curr_degree,
        chord_tones=chord_tones,
        beat_strength=curr_beat_strength,
        config=config,
    )
    terms["phrase_position"] = phrase_position_cost(
        curr_pl=curr_pl,
        target_pl=target_pl,
        phrase_position=phrase_position,
        config=config,
    )
    terms["contour"] = contour_cost(
        curr_pl=curr_pl,
        contour_target_pl=contour_target_pl,
        config=config,
    )
    return terms


def _transition_pairwise_costs(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_beat_strength: str,
    curr_beat_strength: str,
    prev_degree: int,
    curr_degree: int,
    leader_prev_degree: int,
    leader_curr_degree: int,
    mode: str,
    is_above: bool,
    config: SolverConfig,
) -> dict[str, float]:
    """Leader-dependent terms, in accumulation order (insertion order is the
    summation order the caller relies on for byte-identity)."""
    terms: dict[str, float] = {}
    terms["motion"] = motion_cost(
        prev_follower_pl=prev_pl,
        curr_follower_pl=curr_pl,
        prev_leader_pl=leader_prev_pl,
        curr_leader_pl=leader_curr_pl,
        config=config,
    )
    terms["direct_perfect"] = direct_perfect_cost(
        prev_follower_pl=prev_pl,
        curr_follower_pl=curr_pl,
        prev_leader_pl=leader_prev_pl,
        curr_leader_pl=leader_curr_pl,
        curr_follower_degree=curr_degree,
        curr_leader_degree=leader_curr_degree,
        config=config,
    )
    terms["dissonance"] = dissonance_at_departure(
        follower_degree=prev_degree,
        leader_degree=leader_prev_degree,
        beat_strength=prev_beat_strength,
        approach_pl=prev_prev_pl,
        departure_pl=curr_pl,
        follower_pl=prev_pl,
        leader_pl=leader_prev_pl,
        mode=mode,
        config=config,
    )
    terms["spacing"] = spacing_cost(
        follower_pl=curr_pl,
        leader_pl=leader_curr_pl,
        config=config,
    )
    terms["interval_quality"] = interval_quality_cost(
        follower_degree=curr_degree,
        leader_degree=leader_curr_degree,
        beat_strength=curr_beat_strength,
        config=config,
    )
    terms["voice_crossing"] = voice_crossing_cost(
        follower_pl=curr_pl,
        leader_pl=leader_curr_pl,
        is_above=is_above,
        config=config,
    )
    return terms


def transition_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_beat_strength: str,
    curr_beat_strength: str,
    prev_prev_beat_strength: str | None,
    run_count: int,
    phrase_position: float,
    target_pl: int,
    contour_target_pl: int,
    chord_tones: frozenset[int] | None,
    mode: str,
    opening_degree: int,
    leader_opening_degree: int,
    config: SolverConfig,
    hard_constraints: bool = True,
    has_leader: bool = True,
    is_above: bool = False,
) -> tuple[float, dict[str, float]]:
    curr_degree: int = _pl_to_degree(pl=curr_pl, opening_degree=opening_degree)
    prev_degree: int = _pl_to_degree(pl=prev_pl, opening_degree=opening_degree)
    leader_curr_degree: int = _pl_to_degree(pl=leader_curr_pl, opening_degree=leader_opening_degree)
    leader_prev_degree: int = _pl_to_degree(pl=leader_prev_pl, opening_degree=leader_opening_degree)

    breakdown: dict[str, float] = {}

    # Hard constraints (pairwise ones only when leader exists)
    suspension_chain: float = 0.0
    if hard_constraints:
        veto, suspension_chain = _transition_hard_veto(
            prev_prev_pl=prev_prev_pl,
            prev_pl=prev_pl,
            curr_pl=curr_pl,
            leader_prev_pl=leader_prev_pl,
            leader_curr_pl=leader_curr_pl,
            prev_beat_strength=prev_beat_strength,
            curr_beat_strength=curr_beat_strength,
            prev_prev_beat_strength=prev_prev_beat_strength,
            phrase_position=phrase_position,
            prev_degree=prev_degree,
            curr_degree=curr_degree,
            leader_prev_degree=leader_prev_degree,
            leader_curr_degree=leader_curr_degree,
            opening_degree=opening_degree,
            mode=mode,
            has_leader=has_leader,
            config=config,
        )
        if veto is not None:
            return (INF, veto)

    total: float = 0.0

    # Suspension chain reward (item 7): set in the HC1 license above.
    if suspension_chain != 0.0:
        breakdown["suspension_chain"] = suspension_chain
        total += suspension_chain

    melodic: dict[str, float] = _transition_melodic_costs(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        curr_degree=curr_degree,
        curr_beat_strength=curr_beat_strength,
        run_count=run_count,
        phrase_position=phrase_position,
        target_pl=target_pl,
        contour_target_pl=contour_target_pl,
        chord_tones=chord_tones,
        config=config,
    )
    for name, value in melodic.items():
        breakdown[name] = value
        total += value

    # Pairwise costs: only when there is an existing voice
    if has_leader:
        pairwise: dict[str, float] = _transition_pairwise_costs(
            prev_prev_pl=prev_prev_pl,
            prev_pl=prev_pl,
            curr_pl=curr_pl,
            leader_prev_pl=leader_prev_pl,
            leader_curr_pl=leader_curr_pl,
            prev_beat_strength=prev_beat_strength,
            curr_beat_strength=curr_beat_strength,
            prev_degree=prev_degree,
            curr_degree=curr_degree,
            leader_prev_degree=leader_prev_degree,
            leader_curr_degree=leader_curr_degree,
            mode=mode,
            is_above=is_above,
            config=config,
        )
        for name, value in pairwise.items():
            breakdown[name] = value
            total += value

    return (total, breakdown)
