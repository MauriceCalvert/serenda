"""Dedup + ranking of DCP sweep survivors (split from subject_dcp_search under M008).

The ranked order IS the library a piece can reach: a compose draws only from the manifest's listed top
span. So the order is stratified, not scored (operator rulings 2026-09-15). Survivors group by intricacy
RUNG -- grail, tour_de_force, rich, ordinary: the rungs `_meets_intricacy` queries on a committed row --
and inside a rung they ALTERNATE over the subject's HEAD CLASS at the Bach class shares
(counterpoint.gesture_class.corpus_prior). The listed top therefore keeps the corpus class mix instead
of the stretto-quality order, which favours run-shaped heads (a scale run is consonant with its own
delayed copy). Inside a class the rows ALTERNATE over their NOTE COUNT at that class's own survivor
shares, so the listed top keeps the density the composer made: the capability keys favour thin subjects
(a sparse line strettos more easily and gives its countersubject more to dovetail against), and ranked by
them the complex 1-bar frame listed 6.8 notes from a 7.9-note survivor pool, a fifth of it five notes or
fewer. Within one note count of one class the capability keys order the rows: joint stretto quality, the
twelfth, the tenth, breadth, CS rhythmic life, stretto, richness. No head-memorability score ranks
(the one the joint path computed was retired with it): product A draws its heads on corpus class
shares, so a head score says nothing there. Dedup is by the SUBJECT -- its MODE and head -- since the solver yields many
CS for one subject and the catalogue wants one entry per subject; mode is part of the identity so a
minor and a major subject of the same degree-contour are kept as the distinct subjects they are.

A LINE frame (`invertible: false`, sg_engaging_subjects_solution.md 4.6; none is promoted yet) has no rung. Each
subject keeps its first-drawn countersubject -- a line frame's countersubject is chosen by the composer that
constructs it -- and the subjects keep sweep order inside the same head-class and note-count alternation:
capability, stretto and CS life never order a line frame.
"""
from collections import Counter
from collections.abc import Callable, Hashable
from itertools import groupby

from common.constants import (
    INTRICACY_GRAIL,
    INTRICACY_LEVELS,
    INTRICACY_ORDINARY,
    INTRICACY_RICH,
    INTRICACY_TOUR_DE_FORCE,
)
from counterpoint.gesture_class import corpus_prior
from counterpoint.gesture_source import HEAD_CLASSES, classify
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


def head_class_of(result: DcpSubjectResult) -> str:
    """The subject's head class: the corpus classifier over its kopfmotiv pitch levels. Product-free --
    a composed head classifies as the class it was drawn from, and so does the pinned head of a row in a frame
    the retired joint solve built."""
    pair = result.pair
    return classify(tuple(pair.subject_pitch_levels[:pair.zones.kopfmotiv_end]))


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


def _rank_key(result: DcpSubjectResult) -> tuple:
    """The RUNG first, then the order within one note count of one class. A grail's joint quality is the weaker of its two
    stretto richnesses (a grail is only as good as its weaker mirror), tie-broken by their average;
    every other rung carries 0 there and falls through to capability (twelfth, tenth, breadth), CS
    life, stretto and richness. The UNIT (mode, opening degree, seed) and the ORDINAL (position in that
    unit's collection order) break ties deterministically, so the ranking is independent of the order
    the process pool completes units in (A005)."""
    certified: tuple[int, ...] = result.certification.certified_distances
    grail: bool = result.is_prize
    jq_min: float = result.grail_quality if grail else 0.0
    jq_avg: float = (result.richness + result.inversion_richness) / 2 if grail else 0.0
    return (
        -INTRICACY_LEVELS.index(rung_of(result)),   # the rung leads the whole manifest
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


def _interleave(rows: list[DcpSubjectResult], *, key: Callable[[DcpSubjectResult], Hashable],
                weights: dict[Hashable, float]) -> list[DcpSubjectResult]:
    """*rows* alternated over *key* at *weights*: each next row comes from the group furthest behind its
    quota (share x rows placed so far; ties go to the order of *weights*), in that group's own order.
    While every group still has rows, each group's count in any prefix stays within one row of its quota;
    a group that runs out yields its turns to the rest."""
    queues: dict[Hashable, list[DcpSubjectResult]] = {group: [] for group in weights}
    for row in rows:
        queues[key(row)].append(row)
    placed: dict[Hashable, int] = dict.fromkeys(weights, 0)
    out: list[DcpSubjectResult] = []
    for position in range(1, len(rows) + 1):
        open_groups: list[Hashable] = [g for g in weights if placed[g] < len(queues[g])]
        chosen: Hashable = max(open_groups, key=lambda g: weights[g] * position - placed[g])
        out.append(queues[chosen][placed[chosen]])
        placed[chosen] += 1
    return out


def _note_count(result: DcpSubjectResult) -> int:
    """How many notes the subject states -- the density the listed order must not skew."""
    return len(result.pair.subject_degrees)


def _density_neutral(rows: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """*rows* (one class of one rung, in rank order) alternated over note count at their OWN shares: every
    prefix keeps the note-count mix of the whole group, and within one count the rank order stands."""
    counts: Counter[int] = Counter(_note_count(row) for row in rows)
    return _interleave(rows, key=_note_count, weights={n: counts[n] / len(rows) for n in sorted(counts)})


def _interleave_rung(rows: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """One rung's rows alternated over head class at the corpus class shares (ties go to HEAD_CLASSES
    order), each class's own queue first made density-neutral."""
    by_class: list[DcpSubjectResult] = [
        row for cls in HEAD_CLASSES
        for row in _density_neutral([r for r in rows if head_class_of(r) == cls])]
    return _interleave(by_class, key=head_class_of, weights=corpus_prior())


def _sweep_order(result: DcpSubjectResult) -> tuple:
    """A LINE frame's order: seed, then mode, then opening degree, then the unit's own collection order -- a
    uniform sample across the sweep with both modes and both openings interleaved, never an order of merit."""
    mode, opening_degree, seed = result.unit
    return (seed, mode, opening_degree, result.ordinal)


def _rank_for_line(results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """A LINE frame's ranking (sg_engaging_subjects_solution.md 4.6): no rung and no capability order. Each
    subject keeps its first-drawn countersubject -- a line frame's countersubject is chosen by the composer that
    constructs it, never by the rank -- and the subjects keep sweep order inside the head-class and note-count
    alternation, like one rung."""
    kept: dict[tuple, DcpSubjectResult] = {}
    for result in sorted(results, key=_sweep_order):
        kept.setdefault(_dedup_key(result), result)
    return _interleave_rung(list(kept.values()))


def rank_countersubjects(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """The capability order over survivors that all share ONE subject -- the `.mid` import path
    (subject_dcp_import), where the sweep's own dedup is wrong. rank_results dedupes by the SUBJECT,
    which is right for a sweep (many countersubjects of many subjects; the catalogue wants one entry
    per subject) and collapses an import to a single row, since every row IS the one imported
    subject and what differs is its countersubject. So this keeps every distinct COUNTERSUBJECT, in
    the same _rank_key order, and the operator picks among them by ear."""
    ordered: list[DcpSubjectResult] = sorted(results, key=_rank_key)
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
    """Rank rung-first, dedupe by subject keeping the BEST-ranked pair per subject, then alternate each
    rung's rows over head class, and each class's rows over note count. Sort FIRST, then keep the first row
    per _dedup_key: the solver yields many CS per subject and the catalogue wants the best of them, so a
    dedup-before-sort (which kept whichever pair was collected first) is a defect. A LINE frame's survivors
    (every brief `invertible: false`) rank by _rank_for_line instead; one call ranks one frame."""
    kinds: set[bool] = {result.brief.invertible for result in results}
    assert len(kinds) <= 1, (
        f"{len(results)} survivors mix an invertible and a line frame; rank each frame's survivors apart")
    if kinds == {False}:
        return _rank_for_line(results)
    ordered: list[DcpSubjectResult] = sorted(results, key=_rank_key)
    seen: set[tuple] = set()
    unique: list[DcpSubjectResult] = []
    for r in ordered:
        key: tuple = _dedup_key(r)
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    ranked: list[DcpSubjectResult] = []
    for _rung, rung_rows in groupby(unique, key=rung_of):   # contiguous: the sort leads with the rung
        ranked.extend(_interleave_rung(list(rung_rows)))
    return ranked
