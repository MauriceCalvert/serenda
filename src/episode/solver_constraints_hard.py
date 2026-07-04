"""Hard-constraint reference and the composite hard-veto for transition cost.

`hard_constraint_cost` is the falsifiable REFERENCE surface for the pairwise
hard rules (HC1-HC6): production-dead (only tests call it -- `_find_path`
inlines its own hot-loop copy) but kept as the documented, unit-tested
expression of the rules. `_transition_hard_veto` runs the full hard-constraint
gauntlet (the suspension license, suspension resolution, `hard_constraint_cost`,
and HC7 strong-beat parallels) for `transition_cost`.

These functions are pure: no module-level mutable state, no argument mutation.
They live in a sibling of `solver_constraints`, which re-exports the public
`hard_constraint_cost` for the stable public path.
"""
from __future__ import annotations

from theory.sg_constants import CONSONANT_INTERVAL_CLASSES

from episode.solver_types import (
    INF,
    PERFECT_INTERVAL_CLASSES,
    SolverConfig,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    _pl_to_degree,
)


def hard_constraint_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_degree: int,
    curr_degree: int,
    leader_prev_degree: int,
    leader_curr_degree: int,
    config: SolverConfig,
) -> tuple[float, str]:
    # HC1: anti-stasis -- no consecutive repeated pitches
    if prev_pl == curr_pl:
        return (INF, "stasis")

    # HC2: spacing ceiling
    if abs(curr_pl - leader_curr_pl) > config.max_spacing:
        return (INF, "spacing_ceiling")

    # Compute motion for both voices
    f_dir: int = curr_pl - prev_pl
    l_dir: int = leader_curr_pl - leader_prev_pl
    both_move: bool = f_dir != 0 and l_dir != 0

    # HC3: parallel perfects
    if both_move:
        prev_iv: int = (prev_degree - leader_prev_degree) % 7
        curr_iv: int = (curr_degree - leader_curr_degree) % 7
        if (
            prev_iv in PERFECT_INTERVAL_CLASSES
            and curr_iv in PERFECT_INTERVAL_CLASSES
            and prev_iv == curr_iv
            and (f_dir > 0) == (l_dir > 0)
        ):
            return (INF, "parallel_perfects")

    # HC6: similar-motion leaps into perfect consonance
    if both_move and (f_dir > 0) == (l_dir > 0):
        f_step: int = abs(f_dir)
        l_step: int = abs(l_dir)
        if f_step >= 2 and l_step >= 2:
            curr_iv_hc6: int = (curr_degree - leader_curr_degree) % 7
            if curr_iv_hc6 in PERFECT_INTERVAL_CLASSES:
                return (INF, "similar_leaps_into_perfect")

    # HC7: strong-beat parallels (same perfect interval on consecutive
    # strong/moderate beats separated by one weak beat)
    # This requires beat-strength context not available here; handled
    # in the transition_cost wrapper which has grid context.

    return (0.0, "")


def _repeat_license(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    curr_beat_strength: str,
    phrase_position: float,
    curr_degree: int,
    leader_curr_degree: int,
    mode: str,
    has_leader: bool,
    config: SolverConfig,
) -> tuple[dict[str, float] | None, float]:
    """HC1 with suspension license (v1.1 item 1; zone-gated and chain-rewarded
    by v1.2 Phase R item 7): a repeat is admitted only as a suspension
    preparation -- into a strong beat dissonant against the leader, never twice
    in a row, and only in the pre-cadential zone. A preparation that IS the
    previous resolution (prev reached by step down) is a chain link and earns
    suspension_chain_reward. Returns (veto_or_none, suspension_chain)."""
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    licensed: bool = (
        has_leader
        and curr_beat_strength == "strong"
        and phrase_position >= config.suspension_zone_onset
        and (prev_prev_pl is None or prev_prev_pl != prev_pl)
        and (
            frozenset({curr_degree, leader_curr_degree}) in tritone_set
            or ((curr_degree - leader_curr_degree) % 7)
            not in CONSONANT_INTERVAL_CLASSES
        )
    )
    if not licensed:
        return ({"hard": INF, "rule": "stasis"}, 0.0)
    if prev_prev_pl is not None and prev_prev_pl == prev_pl + 1:
        return (None, config.suspension_chain_reward)
    return (None, 0.0)


def _strong_beat_parallels_veto(
    prev_prev_pl: int,
    prev_beat_strength: str,
    curr_beat_strength: str,
    prev_prev_beat_strength: str,
    curr_degree: int,
    leader_curr_degree: int,
    leader_prev_degree: int,
    opening_degree: int,
) -> dict[str, float] | None:
    """HC7: same perfect interval on two strong/moderate beats one weak beat
    apart. Returns the veto dict or None."""
    if not (
        prev_prev_beat_strength in ("strong", "moderate")
        and curr_beat_strength in ("strong", "moderate")
        and prev_beat_strength == "weak"
    ):
        return None
    pp_degree: int = _pl_to_degree(pl=prev_prev_pl, opening_degree=opening_degree)
    leader_pp_degree: int = leader_prev_degree
    prev_prev_iv: int = (pp_degree - leader_pp_degree) % 7
    curr_iv: int = (curr_degree - leader_curr_degree) % 7
    if (
        prev_prev_iv in PERFECT_INTERVAL_CLASSES
        and curr_iv in PERFECT_INTERVAL_CLASSES
        and prev_prev_iv == curr_iv
    ):
        return {"hard": INF, "rule": "strong_beat_parallels"}
    return None


def _transition_hard_veto(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_beat_strength: str,
    curr_beat_strength: str,
    prev_prev_beat_strength: str | None,
    phrase_position: float,
    prev_degree: int,
    curr_degree: int,
    leader_prev_degree: int,
    leader_curr_degree: int,
    opening_degree: int,
    mode: str,
    has_leader: bool,
    config: SolverConfig,
) -> tuple[dict[str, float] | None, float]:
    """Run all hard constraints. Returns (veto_or_none, suspension_chain): a
    non-None veto dict means the caller returns (INF, veto) immediately."""
    suspension_chain: float = 0.0
    if prev_pl == curr_pl:
        veto, suspension_chain = _repeat_license(
            prev_prev_pl=prev_prev_pl,
            prev_pl=prev_pl,
            curr_pl=curr_pl,
            curr_beat_strength=curr_beat_strength,
            phrase_position=phrase_position,
            curr_degree=curr_degree,
            leader_curr_degree=leader_curr_degree,
            mode=mode,
            has_leader=has_leader,
            config=config,
        )
        if veto is not None:
            return (veto, 0.0)
    # Suspension resolution: after a licensed repeat the only legal move is a
    # step down (R015).
    if (
        prev_prev_pl is not None
        and prev_prev_pl == prev_pl
        and curr_pl != prev_pl - 1
    ):
        return ({"hard": INF, "rule": "suspension_resolution"}, 0.0)

    if has_leader and prev_pl != curr_pl:
        hc, rule = hard_constraint_cost(
            prev_prev_pl=prev_prev_pl,
            prev_pl=prev_pl,
            curr_pl=curr_pl,
            leader_prev_pl=leader_prev_pl,
            leader_curr_pl=leader_curr_pl,
            prev_degree=prev_degree,
            curr_degree=curr_degree,
            leader_prev_degree=leader_prev_degree,
            leader_curr_degree=leader_curr_degree,
            config=config,
        )
        if hc == INF:
            return ({"hard": INF, "rule": rule}, 0.0)

        if prev_prev_beat_strength is not None and prev_prev_pl is not None:
            veto = _strong_beat_parallels_veto(
                prev_prev_pl=prev_prev_pl,
                prev_beat_strength=prev_beat_strength,
                curr_beat_strength=curr_beat_strength,
                prev_prev_beat_strength=prev_prev_beat_strength,
                curr_degree=curr_degree,
                leader_curr_degree=leader_curr_degree,
                leader_prev_degree=leader_prev_degree,
                opening_degree=opening_degree,
            )
            if veto is not None:
                return (veto, 0.0)

    return (None, suspension_chain)
