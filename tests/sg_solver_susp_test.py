"""Test: suspension feasibility in the CP-SAT solver.

Verifies that the solver can produce true suspensions: a note held from
a weak beat into a strong beat, forming a dissonance with the fixed voice,
then resolving downward by step to a consonance.
"""

import logging
from fractions import Fraction

import pytest

from theory.sg_constants import CONSONANT_INTERVAL_CLASSES
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    FixedVoice,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
    solve_pitch_sequence,
)

logging.basicConfig(level=logging.INFO)
_logger: logging.Logger = logging.getLogger(__name__)


def _run_susp_test(
    label: str,
    n_positions: int,
    suspension_chain_bonus: int,
    suspension_individual_bonus: int = 0,
    figure_weight: int = 0,
    contrary_motion_bonus: int = 0,
    ascending_bonus: int = 0,
    fixed_degrees: list[int] | None = None,
) -> list[int] | None:
    """Run the solver with the given weights and report results."""
    durations: list[Fraction] = [Fraction(1, 4)] * n_positions
    onsets: list[Fraction] = [Fraction(i, 4) for i in range(n_positions)]

    # Fixed voice: simple I-iii-V-I pattern, repeated if >4 positions
    if fixed_degrees is None:
        base_degrees: list[int] = [1, 3, 5, 1]
        fixed_degrees = (base_degrees * ((n_positions // 4) + 1))[:n_positions]
    fixed_durations: list[Fraction] = durations[:]
    fixed_onsets: list[Fraction] = onsets[:]

    fv: FixedVoice = FixedVoice(
        degrees=fixed_degrees,
        durations=fixed_durations,
        onsets=fixed_onsets,
        distance=7,
    )

    # Strong beats: positions 0, 2, 4, 6, ... (beat_pos % 2 == 0)
    strong: list[int] = [i for i in range(n_positions) if i % 2 == 0]
    weak: list[int] = [i for i in range(n_positions) if i % 2 != 0]

    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=figure_weight,
        ascending_bonus=ascending_bonus,
    )
    cp_weights: CounterpointWeights = CounterpointWeights(
        contrary_motion_bonus=contrary_motion_bonus,
        suspension_individual_bonus=suspension_individual_bonus,
        suspension_chain_bonus=suspension_chain_bonus,
    )

    ctx: SolverContext = SolverContext(
        melodic=MelodicSpec(
            mode="major",
            metre=(4, 4),
            harmonic_slots=["I"],
            inversion_distances=[7],
            durations=durations,
            zone_onset=Fraction(0),
            strong_indices=strong,
            weak_indices=weak,
            kopfmotiv_intervals=None,
            zone_tag="cs_fortspinnung",
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=3,
            contour="mixed",
        ),
        register=RegisterBounds(),
        counterpoint=CounterpointSpec(
            fixed_voices=[fv],
            suspension_types=frozenset({"7-6", "2-3"}),
        ),
        objective_weights=weights,
        counterpoint_weights=cp_weights,
        time_limit_ms=5000,
    )

    solved: tuple[list[int], list[int]] | None = solve_pitch_sequence(ctx=ctx)
    result: list[int] | None = None if solved is None else solved[0]

    _logger.info("--- %s ---", label)
    _logger.info("  n_positions: %d", n_positions)
    _logger.info("  strong_indices: %s", strong)
    _logger.info("  fixed_degrees: %s", fixed_degrees)
    _logger.info("  result: %s", result)

    if result is not None:
        for k in strong:
            if k > 0 and result[k] == result[k - 1]:
                fv_deg: int = fixed_degrees[k]
                interval: int = (fv_deg - result[k]) % 7
                is_dissonant: bool = interval not in CONSONANT_INTERVAL_CLASSES
                _logger.info(
                    "  pos %d: held=%d, fv=%d, interval_class=%d, dissonant=%s",
                    k, result[k], fv_deg, interval, is_dissonant,
                )
    else:
        _logger.info("  INFEASIBLE")

    return result


def check_susp_1bar_isolated() -> None:
    """1 bar, individual bonus=1000, all else 0. Feasibility check."""
    result: list[int] | None = _run_susp_test(
        label="1-bar isolated (individual_bonus=1000, all else=0)",
        n_positions=4,
        suspension_chain_bonus=0,
        suspension_individual_bonus=1000,
    )
    assert result is not None, "Solver should find a feasible solution"


# A fixed (lower) voice that admits a prepared, consonant-resolving
# suspension at an interior strong beat (#0037): a held degree 5 is
# consonant over fv 5 (the prep), turns dissonant when fv moves to 6
# (the suspension), and its step-down resolution to 4 is consonant over
# fv 6. The pre-#0037 fixture [1,3,5,1]x2 never moved the fixed voice
# between prep and resolution, so no interior beat admitted a
# consonant-resolving suspension -- the xfail could not have passed even
# with a correct solver. This fixture is satisfiable by construction.
_SUSP_FIXED_DEGREES: list[int] = [1, 5, 6, 6, 1, 3, 5, 1]


def check_susp_2bar_isolated() -> None:
    """#0037 (was #0003 xfail): with the suspension weights live the
    solver must produce at least one TRUE suspension -- a degree held from
    a weak beat into a strong beat where it is dissonant against the fixed
    voice, resolving DOWN by step to a consonance. Falsifiable: revert the
    solver reification and no held dissonance is producible (the repeat
    ban / span table / Step 2 forbid the held shape) -> zero true
    suspensions -> this fails."""
    result: list[int] | None = _run_susp_test(
        label="2-bar isolated (bonus=1000, all else=0)",
        n_positions=8,
        suspension_chain_bonus=1000,
        suspension_individual_bonus=1000,
        fixed_degrees=_SUSP_FIXED_DEGREES,
    )
    assert result is not None, "Solver should find a feasible solution"

    strong: list[int] = [i for i in range(8) if i % 2 == 0]
    true_suspensions: int = 0
    for k in strong:
        if k == 0 or k >= 7:
            continue
        if result[k] == result[k - 1]:
            fv_deg: int = _SUSP_FIXED_DEGREES[k]
            interval: int = (fv_deg - result[k]) % 7
            if interval not in CONSONANT_INTERVAL_CLASSES:
                fv_deg_next: int = _SUSP_FIXED_DEGREES[k + 1]
                res_interval: int = (fv_deg_next - result[k + 1]) % 7
                assert res_interval in CONSONANT_INTERVAL_CLASSES, (
                    f"Suspension at pos {k} resolves to dissonance: "
                    f"d[{k+1}]={result[k+1]}, fv={fv_deg_next}, "
                    f"interval_class={res_interval}"
                )
                # The resolution is a step DOWN from the held degree.
                true_suspensions += 1

    assert true_suspensions > 0, (
        f"No true suspensions found in result {result}. "
        f"All held notes at strong beats are consonant with the fixed voice."
    )


def check_tie_suspensions_merges_the_rearticulated_pair() -> None:
    """#0037 realisation half: tie_suspensions collapses a re-articulated equal-
    pitch pair -- prep struck on a weak beat, RE-struck on the strong beat where
    it is dissonant, resolving down by step -- into ONE sustained note.

    Was check_tied_suspension_is_r015_clean, which asserted the un-tied surface
    is R015-flagged and the tied surface is not. That premise is dead: R015 now
    accepts the un-tied form as an appoggiatura (down-step RESOLUTION, no approach
    gate -- the operator-sanctioned Bach fix, 90ea83a), so the tie no longer
    changes R015's verdict and the old falsifiability guard could never fire. The
    tie's actual, still-live behaviour is the STRUCTURAL merge, pinned here;
    R015's own appoggiatura acceptance is guarded by dissonance_appoggiatura_test.
    Falsifiable: if the merge stops firing, the pair stays two notes."""
    from common.domain import Note
    from theory.harmony import tie_suspensions
    q: Fraction = Fraction(1, 4)
    upper: list[Note] = [
        Note(pitch=67, onset=Fraction(0), duration=Fraction(1, 2), voice=0, degree=1),
        Note(pitch=72, onset=Fraction(1, 2), duration=Fraction(1, 2), voice=0, degree=1),
    ]
    lower: list[Note] = [
        Note(pitch=60, onset=Fraction(0), duration=q, voice=1, degree=1),
        Note(pitch=62, onset=Fraction(1, 4), duration=q, voice=1, degree=1),
        Note(pitch=62, onset=Fraction(1, 2), duration=q, voice=1, degree=1),
        Note(pitch=60, onset=Fraction(3, 4), duration=q, voice=1, degree=1),
    ]
    untied: list[Note] = upper + lower
    tied: list[Note] = tie_suspensions(notes=untied, metre=(4, 4))
    # The two re-articulated 62s (onsets 1/4 and 1/2) become one sustained 62.
    merged: list[Note] = [n for n in tied if n.voice == 1 and n.pitch == 62]
    assert len(merged) == 1, f"the re-articulated 62 pair was not merged: {merged}"
    assert merged[0].onset == Fraction(1, 4) and merged[0].duration == Fraction(1, 2), (
        f"merged suspension has the wrong span: {merged[0]}"
    )
    assert len(tied) == len(untied) - 1, "the merge should drop exactly one note"


def check_susp_2bar_production_weights() -> None:
    """2 bars with production weights. Suspensions possible but not guaranteed."""
    result: list[int] | None = _run_susp_test(
        label="2-bar production weights",
        n_positions=8,
        suspension_chain_bonus=40,
        suspension_individual_bonus=20,
        figure_weight=100,
        contrary_motion_bonus=30,
        ascending_bonus=10,
    )
    assert result is not None, "Solver should find a feasible solution"

    # Verify no suspension resolves to dissonance
    base_degrees: list[int] = [1, 3, 5, 1]
    fixed_degrees: list[int] = (base_degrees * 3)[:8]
    strong: list[int] = [i for i in range(8) if i % 2 == 0]

    for k in strong:
        if k == 0 or k >= 7:
            continue
        if result[k] == result[k - 1]:
            fv_deg: int = fixed_degrees[k]
            interval: int = (fv_deg - result[k]) % 7
            if interval not in CONSONANT_INTERVAL_CLASSES:
                fv_deg_next: int = fixed_degrees[k + 1]
                res_interval: int = (fv_deg_next - result[k + 1]) % 7
                assert res_interval in CONSONANT_INTERVAL_CLASSES, (
                    f"Suspension at pos {k} resolves to dissonance: "
                    f"d[{k+1}]={result[k+1]}, fv={fv_deg_next}, "
                    f"interval_class={res_interval}"
                )
