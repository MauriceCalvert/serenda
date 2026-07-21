"""Phase 4: Countersubject generation via CP-SAT with transformed kopfmotiv prefix.

Facade (M008 size split): the CS machinery now lives in cohesive siblings --
``countersubject_dud_beats`` (the double-counterpoint dud screen + tessitura
compass), ``countersubject_scoring`` (harsh-contact/suspension counters + the
per-solution score), ``countersubject_realised_gate`` (the realised-pitch pair-gate
predicate), and ``countersubject_solve`` (the CP-SAT solve driver). This module keeps
the public orchestrator ``generate_countersubject`` and the expressive-weights loader
(whose ``_CS_WEIGHTS_CACHE`` a test monkeypatches on THIS module, so both must stay
here), and re-imports the moved public names so external callers resolve unchanged.
"""

import logging
import random
from fractions import Fraction

from common.domain import ResolvedBrief, SubjectZones
from theory.sg_constants import (
    CONTRARY_MOTION_BONUS,
    LEAP_BONUS,
    STEPWISE_WEIGHT,
)
from theory.harmony import compute_variable_intervals
from subject_generator.solver import (
    CounterpointWeights,
    FixedVoice,
    ObjectiveWeights,
)
from subject_generator.transform import (
    TransformResult,
    generate_cs_kopfmotiv_candidates,
)
from subject_generator.countersubject_dud_beats import double_counterpoint_dud_beats
from subject_generator.countersubject_realised_gate import _cs_realised_clean
from subject_generator.countersubject_solve import _solve_best_cs_safe

__all__ = ["double_counterpoint_dud_beats", "generate_countersubject"]


_logger: logging.Logger = logging.getLogger(__name__)

_CS_WEIGHTS_CACHE: dict[str, int] | None = None


def _load_cs_weights() -> dict[str, int]:
    """Expressive CS weights from data/rules/cs_weights.yaml
    (wire-but-zeroed, #0003): defaults to zeros when absent so the v8
    output stays byte-identical until the operator moves a weight."""
    global _CS_WEIGHTS_CACHE
    if _CS_WEIGHTS_CACHE is not None:
        return _CS_WEIGHTS_CACHE
    import yaml
    from common.constants import _ROOT
    path = _ROOT / "data" / "rules" / "cs_weights.yaml"
    weights: dict[str, int] = {
        "suspension_chain_bonus": 0,
        "suspension_individual_bonus": 0,
        "strong_beat_dissonance_penalty": 0,
    }
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            data: dict = yaml.safe_load(fh)
        for key in weights:
            if key in data:
                weights[key] = int(data[key])
    _CS_WEIGHTS_CACHE = weights
    return weights


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_countersubject(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    km_degrees: tuple[int, ...],
    km_durations: tuple[Fraction, ...],
    fixed_voices: list[FixedVoice],
    harmonic_slots: list[str],
    objective_weights: ObjectiveWeights,
    max_leap_diatonic: int,
    rng: random.Random,
    zones: SubjectZones,
    stretto_offset: Fraction,
) -> tuple[list[int], list[int], list[Fraction], str] | None:
    """Generate CS via full CP-SAT solve with transformed kopfmotiv as prefix.

    Step 1: derive CS kopfmotiv degrees from subject kopfmotiv via inversion.
    Step 2: solve entire CS duration with prefix_degrees fixed to the
            transformed kopfmotiv (solver sees the full picture).

    Returns (degrees, pitch_levels, durations, transform_name) or None.
    """
    expressive: dict[str, int] = _load_cs_weights()
    cs_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=objective_weights.figure_weight,
        ascending_bonus=objective_weights.ascending_bonus,
        stepwise_bonus=STEPWISE_WEIGHT,
        leap_bonus=LEAP_BONUS,
        # #0027 Move 4: the CS line span also feeds the (demoted) hard
        # reject, so the CS solve carries the same relaxable texture cost.
        line_span_excess_penalty=objective_weights.line_span_excess_penalty,
        line_span_soft_target=objective_weights.line_span_soft_target,
    )
    # The four counterpoint-only weights (Wave 4a-1 split): contrary motion is
    # the subject solve's constant (CONTRARY_MOTION_BONUS, the value the subject
    # path always carried), the suspension bonuses and the #0036 strong-beat
    # dissonance price come wire-but-zeroed from cs_weights.yaml.
    cs_cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=CONTRARY_MOTION_BONUS,
        strong_beat_dissonance_penalty=expressive["strong_beat_dissonance_penalty"],
        suspension_individual_bonus=expressive["suspension_individual_bonus"],
        suspension_chain_bonus=expressive["suspension_chain_bonus"],
    )
    susp_types: frozenset[str] = frozenset()

    # Step 1: CS kopfmotiv via transformation
    cs_km_candidates: list[TransformResult] = generate_cs_kopfmotiv_candidates(
        subject_kopfmotiv_degrees=km_degrees,
        subject_kopfmotiv_durations=km_durations,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        brief=brief,
        harmonic_slots=harmonic_slots,
        zone_onset=Fraction(0),
        metre=brief.metre,
    )
    cs_transform: str = "cp_sat"
    prefix: list[int] | None = None
    if cs_km_candidates:
        best_km: TransformResult = cs_km_candidates[0]
        prefix = list(best_km.degrees)
        cs_transform = best_km.transform_name

    # R6: variable intervals and stretto offsets
    var_intervals: frozenset[int] = compute_variable_intervals(
        distances=brief.inversion_distances,
    )
    stretto_offs: list[Fraction] | None = None
    if brief.stretto != "none":
        stretto_offs = [stretto_offset]

    # Step 2: full CP-SAT solve with prefix
    result: tuple[list[int], list[Fraction]] | None = _solve_best_cs_safe(
        brief=brief,
        fixed_voices=fixed_voices,
        harmonic_slots=harmonic_slots,
        zone_duration=sum(subject_durations),
        zone_onset=Fraction(0),
        objective_weights=cs_weights,
        counterpoint_weights=cs_cp_weights,
        max_leap_diatonic=max_leap_diatonic,
        rng=rng,
        zone_tag="cs",
        suspension_types=susp_types,
        prefix_degrees=prefix,
        variable_intervals=var_intervals,
        stretto_offsets=stretto_offs,
    )
    if result is None:
        return None
    return (result[0], result[1], result[2], cs_transform)
