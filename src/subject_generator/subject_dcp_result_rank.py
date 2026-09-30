"""Dedup + ranking of DCP sweep survivors (split from subject_dcp_search under M008).

The ranked order IS the library a piece can reach, and it is SUBJECT QUALITY FIRST (operator rulings R5 and Q2,
2026-09-29; subject_quality_first.md P8): the order itself -- fault-free before faulted, then head class at the
library prior, then note count, then sweep order -- is subject_dcp_quality_order's. 'Rung first' is gone: the
counterpoint tricks (10th/12th invertibility, stretto, mirror stretto, the grail) are nice to have, not essential,
and they never order SUBJECTS. Capability chooses only each subject's COUNTERSUBJECT, which is this module's job.

Dedup is by the SUBJECT -- its MODE and head -- since the solver yields many CS for one subject and the catalogue
wants one entry per subject; mode is part of the identity so a minor and a major subject of the same degree-contour
are kept as the distinct subjects they are. An INVERTIBLE (and a 3-voice) frame keeps each subject's most capable
pair, by `_capability_key`. A LINE frame (`invertible: false`, sg_engaging_subjects_solution.md 4.6) keeps each
subject's first-drawn countersubject -- a line frame's countersubject is chosen by the composer that constructs it.

Every row keeps its certification, so `rung_of` stays the survivor-side twin of the committed-row intricacy query
(_meets_intricacy): the rung is a stamp and a genre query (the duetto's grail, the invention line frame's ordinary),
and every grail stays in the library through the always-full prize span. The `.mid` import ranks by
`rank_countersubjects`, unchanged: every row there is ONE subject, so capability orders its countersubjects.
"""
from collections.abc import Callable

from common.constants import (
    INTRICACY_GRAIL,
    INTRICACY_LEVELS,
    INTRICACY_ORDINARY,
    INTRICACY_RICH,
    INTRICACY_TOUR_DE_FORCE,
)
from counterpoint.subject_heads_library import library_prior
from subject_generator.subject_dcp_quality_order import quality_order, sweep_order
from subject_generator.subject_dcp_search import DcpSubjectResult

# Double counterpoint at the tenth AND the twelfth, in the certification's diatonic-step form -- the
# interval names 10 and 12 a committed row's `invertible_at` records.
_RICH_STEPS: frozenset[int] = frozenset({9, 11})


def rung_of(result: DcpSubjectResult) -> str:
    """The highest intricacy rung *result* meets -- the survivor-side twin of
    subject_source_dcp_select._meets_intricacy, which asks the same question of a committed row
    (a test holds the two equal over every capability combination)."""
    if not _RICH_STEPS <= set(result.certification.certified_distances):
        return INTRICACY_ORDINARY
    if not result.stretto_offsets:
        return INTRICACY_RICH
    if not result.inversion_stretto_offsets:
        return INTRICACY_TOUR_DE_FORCE
    return INTRICACY_GRAIL


def _dedup_key(result: DcpSubjectResult) -> tuple:
    """Dedup by the SUBJECT alone -- distinct subjects, not distinct pairs (the solver
    yields many CS per subject). MODE leads the key: a minor and a major subject sharing a
    degree-contour are DIFFERENT subjects (the degrees are mode-relative), so without mode
    a --mode both sweep dedups every minor subject against the major one collected first
    and loses minor entirely once major coverage saturates the contour space. The PITCH
    LEVELS join the key: two subjects with the same mod-7 degree string but a different
    unwrapped contour (a step vs the octave-displaced leap of the same degree) are distinct
    subjects the render realises differently, so they must not dedup together."""
    pair = result.pair
    return (
        result.brief.mode, tuple(pair.subject_degrees),
        tuple(pair.subject_durations), tuple(pair.subject_pitch_levels),
    )


def _capability_key(result: DcpSubjectResult) -> tuple:
    """The countersubject choice only: which of one subject's pairs it keeps (and the order of an import's
    countersubjects), never the order of subjects. The RUNG first; a grail's joint quality is the weaker of its two
    stretto richnesses (a grail is only as good as its weaker mirror), tie-broken by their average; every other
    rung carries 0 there and falls through to capability (twelfth, tenth, breadth), CS life, stretto and richness.
    The UNIT (mode, opening degree, seed) and the ORDINAL (position in that unit's collection order) break ties
    deterministically, so the choice is independent of the order the process pool completes units in (A005)."""
    certified: tuple[int, ...] = result.certification.certified_distances
    grail: bool = result.is_prize
    jq_min: float = result.grail_quality if grail else 0.0
    jq_avg: float = (result.richness + result.inversion_richness) / 2 if grail else 0.0
    return (
        -INTRICACY_LEVELS.index(rung_of(result)),   # the rung leads the countersubject choice
        -round(jq_min, 4),              # a grail by JOINT quality (the weaker mirror)
        -round(jq_avg, 4),              # tie-broken by the average of the two strettos
        -int(11 in certified),          # then twelfth-capable first
        -int(9 in certified),           # then tenth-capable
        -len(certified),                # then breadth (all three > two > one)
        -result.cs_rhythm_life,         # then the liveliest countersubject
        -int(bool(result.stretto_offsets)),
        -result.richness,
        result.unit,                    # (mode, opening_degree, seed): order-independent
        result.ordinal,                 # position in the unit's own collection order
    )


def _one_row_per_subject(results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """One row per SUBJECT, i.e. the countersubject each subject keeps -- capability's only job. Sort FIRST, then
    keep the first row per _dedup_key (a dedup-before-sort kept whichever pair was collected first, a defect): an
    invertible frame sorts by _capability_key and keeps each subject's most capable pair; a LINE frame (every brief
    `invertible: false`) sorts by sweep order and keeps its first-drawn countersubject. One call is one frame."""
    kinds: set[bool] = {result.brief.invertible for result in results}
    assert len(kinds) <= 1, (
        f"{len(results)} survivors mix an invertible and a line frame; rank each frame's survivors apart")
    choice: Callable[[DcpSubjectResult], tuple] = sweep_order if kinds == {False} else _capability_key
    kept: dict[tuple, DcpSubjectResult] = {}
    for result in sorted(results, key=choice):
        kept.setdefault(_dedup_key(result), result)
    return list(kept.values())


def rank_countersubjects(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """The capability order over survivors that all share ONE subject -- the `.mid` import path
    (subject_dcp_import), where the sweep's own dedup is wrong. rank_results dedupes by the SUBJECT,
    which is right for a sweep (many countersubjects of many subjects; the catalogue wants one entry
    per subject) and collapses an import to a single row, since every row IS the one imported
    subject and what differs is its countersubject. So this keeps every distinct COUNTERSUBJECT, in
    the same _capability_key order, and the operator picks among them by ear."""
    ordered: list[DcpSubjectResult] = sorted(results, key=_capability_key)
    seen: set[tuple] = set()
    unique: list[DcpSubjectResult] = []
    for r in ordered:
        key: tuple = (tuple(r.pair.cs1_degrees), tuple(r.pair.cs1_durations),
                      tuple(r.pair.cs1_pitch_levels), tuple(r.pair.cs2_degrees or ()))
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return unique


def rank_results(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """One frame's survivors as its library order: each subject keeps one countersubject (_one_row_per_subject),
    then the subjects are ordered quality first at the library's class prior (subject_dcp_quality_order)."""
    return quality_order(_one_row_per_subject(results), prior=library_prior())
