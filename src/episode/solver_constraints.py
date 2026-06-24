"""Hard constraints and the tested composite transition cost.

`hard_constraint_cost` and `transition_cost` are the falsifiable REFERENCE
surface for the single-voice cost model: they are production-dead (only tests
call them — `_find_path` inlines its own hot-loop copy for performance) but
are kept as the documented, unit-tested expression of the rules, and
`transition_cost` is wired to the shared `solver_costs` functions so the
reference cannot drift from the terms `_voice_melodic_cost` also calls.

`_vertical_dissonant`, `_dissonance_treated`, and `_pair_dissonance_cost` are
the oriented (lower->upper) dissonance helpers the joint pair / N-voice solves
use. All functions here are pure: no module-level mutable state, no argument
mutation.
"""
from __future__ import annotations

from subject_generator.sg_constants import CONSONANT_INTERVAL_CLASSES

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
    PERFECT_INTERVAL_CLASSES,
    SolverConfig,
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    _pl_to_degree,
)

# ---------------------------------------------------------------------------
# Hard constraint reference (section 5)
# ---------------------------------------------------------------------------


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
    # HC1: anti-stasis — no consecutive repeated pitches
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


# ---------------------------------------------------------------------------
# Composite transition cost (section 5.16)
# ---------------------------------------------------------------------------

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
        # HC1 with suspension license (v1.1 item 1; zone-gated and
        # chain-rewarded by v1.2 Phase R item 7): a repeat is admitted
        # only as a suspension preparation — into a strong beat
        # dissonant against the leader, never twice in a row, and only
        # in the pre-cadential zone. A preparation that IS the
        # previous resolution (prev reached by step down) is a chain
        # link and earns suspension_chain_reward.
        if prev_pl == curr_pl:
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
                return (INF, {"hard": INF, "rule": "stasis"})
            if prev_prev_pl is not None and prev_prev_pl == prev_pl + 1:
                suspension_chain = config.suspension_chain_reward
        # Suspension resolution: after a licensed repeat the only legal
        # move is a step down (R015).
        if (
            prev_prev_pl is not None
            and prev_prev_pl == prev_pl
            and curr_pl != prev_pl - 1
        ):
            return (INF, {"hard": INF, "rule": "suspension_resolution"})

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
                return (INF, {"hard": INF, "rule": rule})

            # HC7: strong-beat parallels check
            if prev_prev_beat_strength is not None and prev_prev_pl is not None:
                if (
                    prev_prev_beat_strength in ("strong", "moderate")
                    and curr_beat_strength in ("strong", "moderate")
                    and prev_beat_strength == "weak"
                ):
                    pp_degree: int = _pl_to_degree(pl=prev_prev_pl, opening_degree=opening_degree)
                    leader_pp_degree: int = leader_prev_degree
                    prev_prev_iv: int = (pp_degree - leader_pp_degree) % 7
                    curr_iv: int = (curr_degree - leader_curr_degree) % 7
                    if (
                        prev_prev_iv in PERFECT_INTERVAL_CLASSES
                        and curr_iv in PERFECT_INTERVAL_CLASSES
                        and prev_prev_iv == curr_iv
                    ):
                        return (INF, {"hard": INF, "rule": "strong_beat_parallels"})

    total: float = 0.0

    # Suspension chain reward (item 7): set in the HC1 license above.
    if suspension_chain != 0.0:
        breakdown["suspension_chain"] = suspension_chain
        total += suspension_chain

    # Step cost (melodic, always applies)
    sc: float = step_cost(prev_pl=prev_pl, curr_pl=curr_pl, config=config)
    breakdown["step"] = sc
    total += sc

    # Leap recovery (melodic, always applies)
    lrc: float = leap_recovery_cost(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    breakdown["leap_recovery"] = lrc
    total += lrc

    # Zigzag (melodic, always applies)
    zc: float = zigzag_cost(
        prev_prev_pl=prev_prev_pl,
        prev_pl=prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    breakdown["zigzag"] = zc
    total += zc

    # Pitch return (melodic, always applies)
    prc: float = pitch_return_cost(
        prev_prev_pl=prev_prev_pl,
        curr_pl=curr_pl,
        config=config,
    )
    breakdown["pitch_return"] = prc
    total += prc

    # Run penalty (melodic, always applies)
    rp: float = run_penalty(run_count=run_count, config=config)
    breakdown["run"] = rp
    total += rp

    # Chord tone (always applies if chord context given)
    ctc: float = chord_tone_cost(
        follower_degree=curr_degree,
        chord_tones=chord_tones,
        beat_strength=curr_beat_strength,
        config=config,
    )
    breakdown["chord_tone"] = ctc
    total += ctc

    # Phrase position (melodic, always applies)
    ppc: float = phrase_position_cost(
        curr_pl=curr_pl,
        target_pl=target_pl,
        phrase_position=phrase_position,
        config=config,
    )
    breakdown["phrase_position"] = ppc
    total += ppc

    # Contour (melodic, always applies)
    cc: float = contour_cost(
        curr_pl=curr_pl,
        contour_target_pl=contour_target_pl,
        config=config,
    )
    breakdown["contour"] = cc
    total += cc

    # Pairwise costs: only when there is an existing voice
    if has_leader:
        # Motion cost
        mc: float = motion_cost(
            prev_follower_pl=prev_pl,
            curr_follower_pl=curr_pl,
            prev_leader_pl=leader_prev_pl,
            curr_leader_pl=leader_curr_pl,
            config=config,
        )
        breakdown["motion"] = mc
        total += mc

        # Direct perfect cost
        dpc: float = direct_perfect_cost(
            prev_follower_pl=prev_pl,
            curr_follower_pl=curr_pl,
            prev_leader_pl=leader_prev_pl,
            curr_leader_pl=leader_curr_pl,
            curr_follower_degree=curr_degree,
            curr_leader_degree=leader_curr_degree,
            config=config,
        )
        breakdown["direct_perfect"] = dpc
        total += dpc

        # Dissonance at departure
        diss: float = dissonance_at_departure(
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
        breakdown["dissonance"] = diss
        total += diss

        # Spacing
        spc: float = spacing_cost(
            follower_pl=curr_pl,
            leader_pl=leader_curr_pl,
            config=config,
        )
        breakdown["spacing"] = spc
        total += spc

        # Interval quality
        iqc: float = interval_quality_cost(
            follower_degree=curr_degree,
            leader_degree=leader_curr_degree,
            beat_strength=curr_beat_strength,
            config=config,
        )
        breakdown["interval_quality"] = iqc
        total += iqc

        # Voice crossing
        vcc: float = voice_crossing_cost(
            follower_pl=curr_pl,
            leader_pl=leader_curr_pl,
            is_above=is_above,
            config=config,
        )
        breakdown["voice_crossing"] = vcc
        total += vcc

    return (total, breakdown)


# ---------------------------------------------------------------------------
# Oriented dissonance helpers (joint pair / N-voice solves)
# ---------------------------------------------------------------------------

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
