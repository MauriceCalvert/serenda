"""Oriented (lower->upper) vertical-dissonance helpers.

`_vertical_dissonant`, `_dissonance_treated`, and `_pair_dissonance_cost` are
the oriented dissonance helpers the joint pair / N-voice solves use. All are
pure: no module-level mutable state, no argument mutation. They live in a
sibling of `solver_constraints`, which re-exports them for the stable public
path.
"""
from __future__ import annotations

from theory.sg_constants import CONSONANT_INTERVAL_CLASSES

from episode.solver_types import (
    SolverConfig,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
)


def _vertical_dissonant(upper_degree: int, lower_degree: int, mode: str) -> bool:
    """True when the diatonic vertical (upper voice over lower voice) is
    dissonant. The interval class MUST be measured lower->upper: a fifth read
    from the bass is class 4 (consonant), but the same pair read top-down is
    class 3 (a fourth, dissonant). Tritones are dissonant regardless."""
    interval: int = (upper_degree - lower_degree) % 7
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    if frozenset({upper_degree, lower_degree}) in tritone_set:
        return True
    return interval not in CONSONANT_INTERVAL_CLASSES


def _dissonance_treated(
    approach_pl: int | None, voice_pl: int, departure_pl: int,
) -> bool:
    """True when a voice treats a dissonance it holds correctly: a
    suspension (held from the approach, resolving down by step) or an
    accented passing tone (step in, step out, one direction). Orientation-
    independent -- it concerns one voice's own melodic motion."""
    if (
        approach_pl is not None
        and approach_pl == voice_pl
        and departure_pl == voice_pl - 1
    ):
        return True
    if approach_pl is not None:
        a_step: int = abs(voice_pl - approach_pl)
        d_step: int = abs(departure_pl - voice_pl)
        a_dir: int = voice_pl - approach_pl
        d_dir: int = departure_pl - voice_pl
        if (
            a_step == 1 and d_step == 1
            and a_dir != 0 and d_dir != 0
            and (a_dir > 0) == (d_dir > 0)
        ):
            return True
    return False


def _pair_dissonance_cost(
    upper_degree: int,
    lower_degree: int,
    beat_strength: str,
    approach_pl: int | None,
    voice_pl: int,
    departure_pl: int,
    mode: str,
    config: SolverConfig,
) -> float:
    """Soft cost of an oriented vertical dissonance, attributed to the
    resolving voice (`voice_pl` = its sounding pl, `approach_pl`/`departure_pl`
    its prior/next attack). Mirrors `dissonance_at_departure` but with the
    interval measured lower->upper. The strong-beat ERROR case is hard-vetoed
    upstream; this still prices the prepared/passing strong dissonances."""
    interval: int = (upper_degree - lower_degree) % 7
    tritone_set: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )
    is_tritone: bool = frozenset({upper_degree, lower_degree}) in tritone_set
    tritone: float = config.tritone_surcharge if is_tritone else 0.0
    if not is_tritone and interval in CONSONANT_INTERVAL_CLASSES:
        return 0.0
    if beat_strength == "strong":
        if (
            approach_pl is not None
            and approach_pl == voice_pl
            and departure_pl == voice_pl - 1
        ):
            return config.suspension_reward + tritone
        if approach_pl is not None:
            a_step: int = abs(voice_pl - approach_pl)
            d_step: int = abs(departure_pl - voice_pl)
            a_dir: int = voice_pl - approach_pl
            d_dir: int = departure_pl - voice_pl
            if (
                a_step == 1 and d_step == 1
                and a_dir != 0 and d_dir != 0
                and (a_dir > 0) == (d_dir > 0)
            ):
                return config.accented_passing_cost + tritone
        return config.unprepared_strong_dissonance + tritone
    approach_by_step: bool = (
        approach_pl is not None and abs(voice_pl - approach_pl) == 1
    )
    departure_by_step: bool = abs(departure_pl - voice_pl) == 1
    if approach_by_step and departure_by_step:
        weak: float = config.passing_tone_cost
    elif approach_by_step or departure_by_step:
        weak = config.half_resolved_cost
    else:
        weak = config.unresolved_dissonance_cost
    if beat_strength == "moderate":
        weak *= config.moderate_beat_multiplier
    return weak + tritone
