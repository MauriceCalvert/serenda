"""Dedup + ranking of DCP sweep survivors (split from subject_dcp_search under M008).

The ranked order IS the library a piece can reach: a compose draws only from the manifest's listed top
span. So the order is stratified, not scored (operator ruling 2026-09-15). Survivors group by intricacy
RUNG -- grail, tour_de_force, rich, ordinary: the rungs `_meets_intricacy` queries on a committed row --
and inside a rung they ALTERNATE over the subject's HEAD CLASS at the Bach class shares
(counterpoint.gesture_class.corpus_prior). The listed top therefore keeps the corpus class mix instead
of the stretto-quality order, which favours run-shaped heads (a scale run is consonant with its own
delayed copy). Within one class the capability keys order the rows: joint stretto quality, the
twelfth, the tenth, breadth, CS rhythmic life, stretto, richness. Head memorability
(`subject_interest`) no longer ranks: product A draws its heads on corpus class shares, so a head
score says nothing there. Dedup is by the SUBJECT -- its MODE and head -- since the solver yields many
CS for one subject and the catalogue wants one entry per subject; mode is part of the identity so a
minor and a major subject of the same degree-contour are kept as the distinct subjects they are.
"""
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
    a composed head classifies as the class it was drawn from, and a joint row's pinned head classifies."""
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
    """The RUNG first, then the within-class order. A grail's joint quality is the weaker of its two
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


def _interleave_classes(rows: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """One rung's rows alternated over head class at the corpus class shares: each next row comes from
    the class furthest behind its quota (share x rows placed so far; ties go to HEAD_CLASSES order), in
    that class's own rank order. While every class still has rows, each class's count in any prefix
    stays within one row of its quota; a class that runs out yields its turns to the rest."""
    weights: dict[str, float] = corpus_prior()
    queues: dict[str, list[DcpSubjectResult]] = {cls: [] for cls in HEAD_CLASSES}
    for row in rows:
        queues[head_class_of(row)].append(row)
    placed: dict[str, int] = {cls: 0 for cls in HEAD_CLASSES}
    out: list[DcpSubjectResult] = []
    for position in range(1, len(rows) + 1):
        open_classes: list[str] = [c for c in HEAD_CLASSES if placed[c] < len(queues[c])]
        chosen: str = max(open_classes, key=lambda c: weights[c] * position - placed[c])
        out.append(queues[chosen][placed[chosen]])
        placed[chosen] += 1
    return out


def rank_results(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """Rank rung-first, dedupe by subject keeping the BEST-ranked pair per subject, then alternate each
    rung's rows over head class. Sort FIRST, then keep the first row per _dedup_key: the solver yields
    many CS per subject and the catalogue wants the best of them, so a dedup-before-sort (which kept
    whichever pair was collected first) is a defect."""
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
        ranked.extend(_interleave_classes(list(rung_rows)))
    return ranked
