"""Dedup + ranking of DCP sweep survivors (split from subject_dcp_search under M008).

Grail subjects lead the manifest, ordered by JOINT stretto quality; the rest follow by
DCP capability, subject memorability, countersubject rhythmic life and stretto. Dedup is
by the SUBJECT -- its MODE and head -- since the solver yields many CS for one subject and
the catalogue wants one entry per subject; mode is part of the identity so a minor and a
major subject of the same degree-contour are kept as the distinct subjects they are.
"""
from subject_generator.subject_dcp_search import DcpSubjectResult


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
    """Rank the GRAIL subjects first, by JOINT stretto quality; then the rest by DCP
    capability, memorability, CS life and stretto exactly as before.

    A grail (10th & 12th invertible AND strettable against self AND inversion) leads the
    manifest, ordered by `grail_quality` (the weaker of the two stretto richnesses -- the
    holy grail is only as good as its weaker mirror), tie-broken by the average of the
    two. Non-grail survivors get grail terms of 0 and so fall through in the ORIGINAL
    order: capability (twelfth rarest, then tenth, then breadth), then subject
    memorability (counterpoint.select surfaces the memorable line over the static ones
    the solver's feasible set is full of), then the liveliest CS, then stretto. The UNIT
    (mode, opening degree, seed) and the ORDINAL (position in that unit's collection order)
    break ties deterministically, so the ranking is independent of the order the process
    pool happens to complete units in (A005) -- the plain `result.seed` tiebreak left the
    order dependent on which of two same-seed units finished first under --workers > 1."""
    certified: tuple[int, ...] = result.certification.certified_distances
    grail: bool = result.is_prize
    jq_min: float = result.grail_quality if grail else 0.0
    jq_avg: float = (result.richness + result.inversion_richness) / 2 if grail else 0.0
    return (
        -int(grail),                    # grail subjects lead the whole manifest
        -round(jq_min, 4),              # then by JOINT quality (the weaker mirror)
        -round(jq_avg, 4),              # tie-broken by the average of the two strettos
        -int(11 in certified),          # then (non-grail body) twelfth-capable first
        -int(9 in certified),           # then tenth-capable
        -len(certified),                # then breadth (all three > two > one)
        -round(result.subject_interest, 4),  # then the most memorable subject line
        -result.cs_rhythm_life,         # then the liveliest countersubject
        -int(bool(result.stretto_offsets)),
        -result.richness,
        result.unit,                    # (mode, opening_degree, seed): order-independent
        result.ordinal,                 # position in the unit's own collection order
    )


def rank_results(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """Rank grail-first (joint quality) then by capability, and dedupe by subject keeping the
    BEST-ranked pair per subject. Sort FIRST, then keep the first row per _dedup_key: the
    solver yields many CS per subject and the catalogue wants the best of them, so a
    dedup-before-sort (which kept whichever pair was collected first) is a defect."""
    ordered: list[DcpSubjectResult] = sorted(results, key=_rank_key)
    seen: set[tuple] = set()
    unique: list[DcpSubjectResult] = []
    for r in ordered:
        key: tuple = _dedup_key(r)
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return unique
