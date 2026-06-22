"""#0062/#0063: the exposed-melodic-tritone penalty. Falsifiable fixtures —
it MUST surcharge a bare 4<->7 (major) / 2<->6 (minor) leap left by leap, and
MUST stay silent on a tritone resolved by step, a non-tritone leap, a compound
(octave-displaced) tritone, and whenever the weight is 0 (the wire-but-zeroed
default).

Degrees in C major (opening_degree 1): pl 3 = degree 4 (F), pl 6 = degree 7
(B); the F->B leap (pl 3 -> 6) is the augmented fourth."""

import dataclasses

from episode.episode_solver import (
    SolverConfig,
    load_solver_config,
    melodic_tritone_penalty,
)


def _armed(weight: float = 50.0) -> SolverConfig:
    return dataclasses.replace(
        load_solver_config(), melodic_tritone_penalty=weight,
    )


def check_exposed_major_tritone_is_surcharged() -> None:
    """F(deg4)->B(deg7) leap, then left by leap (B->G, a third): exposed."""
    cost: float = melodic_tritone_penalty(
        prev_prev_pl=3, prev_pl=6, curr_pl=4,
        prev_prev_degree=4, prev_degree=7, mode="major",
        config=_armed(50.0),
    )
    assert cost == 50.0, f"exposed major tritone must be surcharged, got {cost}"


def check_exposed_minor_tritone_is_surcharged() -> None:
    """Minor tritone is degrees 2<->6; same exposure must fire."""
    cost: float = melodic_tritone_penalty(
        prev_prev_pl=1, prev_pl=5, curr_pl=3,
        prev_prev_degree=2, prev_degree=6, mode="minor",
        config=_armed(50.0),
    )
    assert cost == 50.0, f"exposed minor tritone must be surcharged, got {cost}"


def check_tritone_resolved_by_step_is_free() -> None:
    """B(deg7) resolved up by step to C(deg8/1): idiomatic, no surcharge."""
    cost: float = melodic_tritone_penalty(
        prev_prev_pl=3, prev_pl=6, curr_pl=7,
        prev_prev_degree=4, prev_degree=7, mode="major",
        config=_armed(50.0),
    )
    assert cost == 0.0, f"step-resolved tritone must be free, got {cost}"


def check_non_tritone_leap_is_free() -> None:
    """A leap between degrees 4 and 6 is a third, not a tritone."""
    cost: float = melodic_tritone_penalty(
        prev_prev_pl=3, prev_pl=5, curr_pl=2,
        prev_prev_degree=4, prev_degree=6, mode="major",
        config=_armed(50.0),
    )
    assert cost == 0.0, f"non-tritone leap must be free, got {cost}"


def check_compound_tritone_is_free() -> None:
    """A tritone spanning more than a fifth (octave-displaced) is the SEPARATE
    figure-target lever, not this term — leg 7 is outside (3, 4)."""
    cost: float = melodic_tritone_penalty(
        prev_prev_pl=3, prev_pl=10, curr_pl=8,
        prev_prev_degree=4, prev_degree=7, mode="major",
        config=_armed(50.0),
    )
    assert cost == 0.0, f"compound tritone must be free here, got {cost}"


def check_zero_weight_is_inert() -> None:
    """Wire-but-zeroed default: the exposed tritone pays nothing at weight 0."""
    cost: float = melodic_tritone_penalty(
        prev_prev_pl=3, prev_pl=6, curr_pl=4,
        prev_prev_degree=4, prev_degree=7, mode="major",
        config=_armed(0.0),
    )
    assert cost == 0.0, f"weight 0 must be inert, got {cost}"


def check_default_config_ships_zeroed() -> None:
    """The committed config must keep the term off (audition-gated)."""
    assert load_solver_config().melodic_tritone_penalty == 0.0, (
        "melodic_tritone_penalty must ship at 0.0 (no default without audition)"
    )
