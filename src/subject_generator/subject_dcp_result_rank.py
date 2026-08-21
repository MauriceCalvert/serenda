"""Dedup + ranking of DCP sweep survivors (split from subject_dcp_search under M008).

Grail subjects lead the manifest, ordered by JOINT stretto quality; the rest follow by
DCP capability, subject memorability, countersubject rhythmic life and stretto. Dedup is
by the SUBJECT (the head) alone -- the solver yields many CS for one subject and the
catalogue wants one entry per head.
"""
from common.domain import GeneratedSubjectPair
from subject_generator.subject_dcp_search import DcpSubjectResult


def _dedup_key(pair: GeneratedSubjectPair) -> tuple:
    """Dedup by the SUBJECT (the head) alone -- distinct heads, not distinct pairs."""
    return (tuple(pair.subject_degrees), tuple(pair.subject_durations))


def _rank_key(result: DcpSubjectResult) -> tuple:
    """Rank the GRAIL subjects first, by JOINT stretto quality; then the rest by DCP
    capability, memorability, CS life and stretto exactly as before.

    A grail (10th & 12th invertible AND strettable against self AND inversion) leads the
    manifest, ordered by `grail_quality` (the weaker of the two stretto richnesses -- the
    holy grail is only as good as its weaker mirror), tie-broken by the average of the
    two. Non-grail survivors get grail terms of 0 and so fall through in the ORIGINAL
    order: capability (twelfth rarest, then tenth, then breadth), then subject
    memorability (counterpoint.select surfaces the memorable line over the static ones
    the solver's feasible set is full of), then the liveliest CS, then stretto. The seed
    breaks ties deterministically (A005)."""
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
        result.seed,
    )


def rank_results(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """Dedupe by subject head, then rank grail-first (joint quality) then by capability."""
    seen: set[tuple] = set()
    unique: list[DcpSubjectResult] = []
    for r in results:
        key: tuple = _dedup_key(r.pair)
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return sorted(unique, key=_rank_key)
