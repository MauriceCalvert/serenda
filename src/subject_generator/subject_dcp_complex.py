# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The COMPLEX product (product B, sg_engaging_subjects_solution.md 4.3) for one DCP sweep unit: compose a
batch of product-A subjects and, against each FROZEN subject, either solve a countersubject across the
invertibility modes (an INVERTIBLE frame) or CONSTRUCT one from Bach's countersubject figures (a LINE frame,
`invertible: false`, 4.7 -- the plain-mode solve that stood in for it was measured to plunge, 4.6).

Split from subject_dcp_bridge under M008 (2026-09-15); the bridge sends every sweep unit here, the joint
head-first S+CS solve it once dispatched to having been retired (sg_engaging_subjects_solution.md 6, Session 4)."""

import random

from common.domain import GeneratedSubjectPair, HarmonicSlot, ResolvedBrief, Subject
from counterpoint.duration_window import default_window
from counterpoint.frame import INVERTIBILITY_MODES, MODE_PLAIN, SolveFrame
from counterpoint.library import fill_library

from subject_generator.subject_dcp_brief import sweep_head_rhythm_policy

# Product B, per UNIT: how many product-A subjects to compose and, per (subject, mode), how many CS
# rhythm draws to solve. Their product across the five modes (240 solves) kept a unit's cost near the
# retired joint solve's 40-draw-per-mode budget; a subject admitting no clean CS at a mode simply yields
# no row.
_COMPLEX_SUBJECTS_PER_UNIT: int = 12
_COMPLEX_CS_DRAWS_PER_MODE: int = 4


def collect_complex_pairs(
    *, brief: ResolvedBrief, seed: int, slots: tuple[HarmonicSlot, ...],
    ranges: dict[int, tuple[int, int]], modes: tuple[str, ...], arrival_degrees: frozenset[int],
) -> list[GeneratedSubjectPair]:
    """Product B for ONE unit: compose a batch of product-A subjects (gesture-first), each arriving on one of
    *arrival_degrees* (a chord tone of the skeleton's FINAL slot), and, FREEZING each, solve a countersubject
    against it across the invertibility *modes* (fill_library `subject=`, which carries the subject's truthful
    zones and gesture onto every pair). The subject is never bent for its CS; a subject admitting no clean CS at
    a mode contributes no row there (reject-on-infeasible). Deterministic in *seed*: the batch and the CS draws
    both derive from it."""
    from counterpoint.gesture_compose import compose_batch
    from counterpoint.gesture_rhythm import RhythmSource
    subjects = compose_batch(
        n=_COMPLEX_SUBJECTS_PER_UNIT, metre=brief.metre, n_bars=brief.subject_length_bars,
        home_key=brief.home_key, opening_degree=brief.opening_degree, archetype=brief.archetype,
        # Subject i of a batch draws on Random(seed + i): striding the unit seed by the batch size
        # keeps neighbouring units from composing the same subjects on shared rng streams.
        seed=seed * _COMPLEX_SUBJECTS_PER_UNIT,
        # WHICH mined rhythm table the composer draws its window, breath and arrival value from -- the
        # brief's genre key, as DcpSubjectSource.generate_subject builds it (the sweep brief resolves
        # `inventions`). Required since 55af8e76; omitting it crashed every complex unit.
        rhythm=RhythmSource(name=brief.subject_rhythm_source, metre=tuple(brief.metre)),
        arrival_degrees=arrival_degrees,
        head_rhythm_policy=sweep_head_rhythm_policy(length_bars=brief.subject_length_bars))
    window = default_window()

    def frame_for_mode(mode: str) -> SolveFrame:
        # head-free / opening-free: the whole subject is composed and frozen (solve_complex asserts it).
        return SolveFrame(
            metre=brief.metre, window=window, slots=slots, voice_ranges=ranges,
            n_bars=brief.subject_length_bars, invertibility=mode)

    rng: random.Random = random.Random(seed)
    if not brief.invertible:
        return _line_pairs(subjects=subjects, frame=frame_for_mode(MODE_PLAIN), rng=rng,
                           arrival_degrees=arrival_degrees)
    pairs: list[GeneratedSubjectPair] = []
    for subj in subjects:
        pairs.extend(fill_library(
            frame_for_mode=frame_for_mode, per_mode_limit=_COMPLEX_CS_DRAWS_PER_MODE,
            rng=rng, modes=modes, subject=subj))
    return pairs


def _line_pairs(
    *, subjects: list[Subject], frame: SolveFrame, rng: random.Random, arrival_degrees: frozenset[int],
) -> list[GeneratedSubjectPair]:
    """A LINE frame's unit (4.7): each subject gets the invertible sweep's per-subject budget -- its draws per mode
    over every mode -- as CONSTRUCTED countersubjects, landing on the final slot's chord like the subject. The
    frame is head-free and mode-free (plain): it carries the key, metre and slots the export reads."""
    from counterpoint.cs_build_pairs import constructed_pairs
    from counterpoint.cs_build_table import cs_figure_table
    draws: int = _COMPLEX_CS_DRAWS_PER_MODE * len(INVERTIBILITY_MODES)
    table = cs_figure_table()
    return [pair for subject in subjects for pair in constructed_pairs(
        subject=subject, frame=frame, draws=draws, arrival_degrees=arrival_degrees, table=table, rng=rng)]
