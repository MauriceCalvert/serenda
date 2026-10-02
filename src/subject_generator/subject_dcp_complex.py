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
from common.hashdraw import stream_rng
from counterpoint.duration_window import default_window
from counterpoint.frame import INVERTIBILITY_MODES, MODE_PLAIN, SolveFrame
from counterpoint.library import fill_library

from subject_generator.subject_dcp_brief import sweep_head_rhythm_policy

# Product B, per UNIT: how many product-A subjects to compose and, per (subject, mode), how many CS
# rhythm draws to solve. Their product across the five modes (240 solves) kept a unit's cost near the
# retired joint solve's 40-draw-per-mode budget; a subject admitting no clean CS at a mode simply yields
# no row.
COMPLEX_SUBJECTS_PER_UNIT: int = 12
_COMPLEX_CS_DRAWS_PER_MODE: int = 4
# The last coordinate of a unit's countersubject stream (A8), beside its subjects' ordinals.
_CS_STREAM: str = "cs"


def collect_complex_pairs(
    *, brief: ResolvedBrief, seed: int, slots: tuple[HarmonicSlot, ...],
    ranges: dict[int, tuple[int, int]], modes: tuple[str, ...], arrival_degrees: frozenset[int],
    restrike_max: int | None,
) -> list[GeneratedSubjectPair]:
    """Product B for ONE unit: compose a batch of LIBRARY subjects and, FREEZING each, solve a countersubject
    against it across the invertibility *modes* (fill_library `subject=`, which carries the subject's truthful
    zones and gesture onto every pair). The subject is never bent for its CS; a subject admitting no clean CS at
    a mode contributes no row there (reject-on-infeasible). Deterministic in *seed*: the batch and the CS draws
    both derive from it, each on its own stream (subject_quality_first.md addendum A8). Every countersubject, solved
    or constructed, re-strikes at most *restrike_max* notes (R1, the library sweep's cap).

    The SUBJECTS are the LIBRARY composer's (counterpoint.subject_library_compose): Bach's voice-faithful heads, a
    drawn operation chain and a close whose final degree is drawn from Bach's endings over all seven degrees (operator
    ruling E1), so a subject may end OFF *arrival_degrees* (the chord tones of the skeleton's FINAL slot); the
    countersubjects still arrive on them."""
    from counterpoint.gesture_rhythm import RhythmSource
    from counterpoint.subject_library_compose import compose_batch
    subjects = compose_batch(
        n=COMPLEX_SUBJECTS_PER_UNIT, metre=tuple(brief.metre), n_bars=brief.subject_length_bars,
        home_key=brief.home_key, opening_degree=brief.opening_degree, archetype=brief.archetype,
        # Subject i draws on stream_rng(home_key, opening_degree, seed, i) (A8): the unit's own coordinates, so
        # no two units share a stream and the seed needs no stride.
        seed=seed,
        # WHICH mined rhythm table the composer draws its window and breath from -- the brief's genre key, as
        # DcpSubjectSource.generate_subject builds it (the sweep brief resolves `inventions`). Required since
        # 55af8e76; omitting it crashed every complex unit.
        rhythm=RhythmSource(name=brief.subject_rhythm_source, metre=tuple(brief.metre)),
        head_rhythm_policy=sweep_head_rhythm_policy(length_bars=brief.subject_length_bars))
    window = default_window()

    def frame_for_mode(mode: str) -> SolveFrame:
        # head-free / opening-free: the whole subject is composed and frozen (solve_complex asserts it).
        return SolveFrame(
            metre=brief.metre, window=window, slots=slots, voice_ranges=ranges,
            n_bars=brief.subject_length_bars, invertibility=mode)

    # The countersubjects' own stream (A8): the unit's coordinates and 'cs', never a subject's stream.
    rng: random.Random = stream_rng(brief.home_key, brief.opening_degree, seed, _CS_STREAM)
    if not brief.invertible:
        return _line_pairs(subjects=subjects, frame=frame_for_mode(MODE_PLAIN), rng=rng,
                           arrival_degrees=arrival_degrees, restrike_max=restrike_max)
    pairs: list[GeneratedSubjectPair] = []
    for subj in subjects:
        pairs.extend(fill_library(
            frame_for_mode=frame_for_mode, per_mode_limit=_COMPLEX_CS_DRAWS_PER_MODE,
            rng=rng, modes=modes, subject=subj, restrike_max=restrike_max,
            # The LIBRARY sweep prices the metric class in the invertible fill (M3c.2, operator ruling 2026-10-02).
            price_class=True))
    return pairs


def _line_pairs(
    *, subjects: list[Subject], frame: SolveFrame, rng: random.Random, arrival_degrees: frozenset[int],
    restrike_max: int | None,
) -> list[GeneratedSubjectPair]:
    """A LINE frame's unit (4.7): each subject gets the invertible sweep's per-subject budget -- its draws per mode
    over every mode -- as CONSTRUCTED countersubjects, landing on the final slot's chord (the subject may end off
    it, E1). The
    frame is head-free and mode-free (plain): it carries the key, metre and slots the export reads."""
    from counterpoint.cs_build_pairs import constructed_pairs
    from counterpoint.cs_build_table import cs_figure_table
    draws: int = _COMPLEX_CS_DRAWS_PER_MODE * len(INVERTIBILITY_MODES)
    table = cs_figure_table()
    return [pair for subject in subjects for pair in constructed_pairs(
        subject=subject, frame=frame, draws=draws, arrival_degrees=arrival_degrees, table=table, rng=rng,
        restrike_max=restrike_max)]
