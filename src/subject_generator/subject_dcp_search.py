"""Exhaustive sweep for subjects that work in invertible double counterpoint
at the octave, tenth and twelfth, ideally with viable stretto.

Per sweep seed the kopfmotiv enumeration is exhaustive and the FULL ranked
head pool is carried (keep_all_kopfmotivs -- no top-K trim), every
continuation stratum is walked and EVERY pair clearing the production
cascade is collected (no first-passer stop). Each collected pair then
passes the same D013/R015 statement walk and line-span ceiling the
production gate applies (generate._attempt_pair), is certified for DCP at
7/9/11 on the realised derivative combinations (subject_dcp_certify), and
scored for stretto: viable_stretto_offsets already restricts delays to the
first half of the subject, so every reported offset overlaps >= 50%.

Generation runs at the pipeline's tuned octave discipline (the brief's
inversion_distances stay [7]); pushing [7,9,11] into the brief would demand
strong-beat subject degrees inversion-safe against the TONIC ({1,3}), which
is empty on every dominant slot -- the space collapses -- and invertibility
is a property of the PAIR interval anyway, so it is certified post-hoc.
"""
import logging
from dataclasses import dataclass

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.continuation import search_continuations
from subject_generator.generate import (
    MAX_LINE_SPAN_DIATONIC,
    statement_pair_faults,
)
from subject_generator.generate_candidate_assembly import _try_candidate
from subject_generator.generate_seed_setup import _prepare_seed
from subject_generator.generate_stretto_rank import subject_stretto_richness
from subject_generator.subject_dcp_certify import (
    DcpCertification,
    certify_pair_dcp,
)
from subject_generator.subject_stretto import OffsetResult, viable_stretto_offsets
from theory.sg_constants import SUBJECT_MAX_SPAN_DIATONIC

_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DcpSubjectResult:
    """One certified survivor: the pair, its certification and its stretto."""
    pair: GeneratedSubjectPair
    brief: ResolvedBrief
    seed: int
    certification: DcpCertification
    stretto_offsets: tuple[OffsetResult, ...]
    richness: float


def _dedup_key(pair: GeneratedSubjectPair) -> tuple:
    return (
        tuple(pair.subject_degrees), tuple(pair.subject_durations),
        tuple(pair.cs1_degrees), tuple(pair.cs1_durations),
    )


def _statement_clean(*, pair: GeneratedSubjectPair, brief: ResolvedBrief) -> bool:
    """The production pair gate (generate._attempt_pair): line-span safety
    ceiling plus the D013/R015 statement walk in every journey mode."""
    subject_span: int = max(pair.subject_pitch_levels) - min(pair.subject_pitch_levels)
    cs_span: int = max(pair.cs1_pitch_levels) - min(pair.cs1_pitch_levels)
    if max(subject_span, cs_span) > MAX_LINE_SPAN_DIATONIC:
        return False
    faults: list = statement_pair_faults(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
        brief=brief,
        metre=pair.metre,
    )
    return not faults


def collect_pairs(
    *, brief: ResolvedBrief, seed: int,
    harmonic_slots: list[str] | None = None,
) -> list[GeneratedSubjectPair]:
    """Every pair the cascade accepts for this seed's skeleton -- the whole
    yield, not the first passer. *harmonic_slots* pins the Phase-0 skeleton
    (the exhaustive skeleton-enumeration sweep); None draws it from the seed."""
    ctx = _prepare_seed(
        brief=brief, seed=seed, clamp_span=False, keep_all_kopfmotivs=True,
        harmonic_slots_override=harmonic_slots,
    )
    if ctx is None:
        return []
    _logger.info(
        "seed %d: exhaustive walk over %d kopfmotiv heads",
        seed, len(ctx.kopfmotiv_candidates),
    )
    collected: list[GeneratedSubjectPair] = []
    for cand in search_continuations(
        kopfmotiv_candidates=ctx.kopfmotiv_candidates,
        brief=brief,
        harmonic_slots=ctx.harmonic_slots,
        rng=ctx.rng,
        objective_weights=ctx.objective_weights,
        closing_degrees=ctx.closing_degrees,
        max_leap_diatonic=ctx.max_leap_diatonic,
        max_span_diatonic=SUBJECT_MAX_SPAN_DIATONIC,
        total_dur=ctx.total_dur,
    ):
        pair: GeneratedSubjectPair | None = _try_candidate(
            cand=cand, ctx=ctx, brief=brief, seed=seed,
        )
        if pair is not None:
            collected.append(pair)
    return collected


def evaluate_pair(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, seed: int,
) -> DcpSubjectResult | None:
    """Gate one collected pair: statement walk, then the triple-DCP
    certification; survivors carry their stretto offsets and richness."""
    if not _statement_clean(pair=pair, brief=brief):
        return None
    certification: DcpCertification = certify_pair_dcp(pair=pair, brief=brief)
    if not certification.clean:
        _logger.debug(
            "seed %d subject %s: DCP faults %s", seed, pair.subject_degrees,
            certification.faults_by_distance,
        )
        return None
    offsets: list[OffsetResult] = viable_stretto_offsets(
        subject_degrees=pair.subject_degrees,
        subject_durations=list(pair.subject_durations),
        answer_degrees=pair.answer_degrees,
        answer_durations=list(pair.answer_durations),
        metre=pair.metre,
        key=pair.home_key,
    )
    _logger.info(
        "seed %d: DCP SURVIVOR %s (%d viable stretto offset(s))",
        seed, pair.subject_degrees, len(offsets),
    )
    return DcpSubjectResult(
        pair=pair, brief=brief, seed=seed, certification=certification,
        stretto_offsets=tuple(sorted(offsets, key=lambda r: r.offset)),
        richness=subject_stretto_richness(pair=pair),
    )


def search_seed(
    *, brief: ResolvedBrief, seed: int,
    harmonic_slots: list[str] | None = None,
) -> tuple[int, list[DcpSubjectResult]]:
    """One sweep unit (a seed, or a pinned skeleton with a deterministic
    seed): collect everything, gate everything. Returns the collected-pair
    count (for the manifest tally) and the survivors."""
    collected: list[GeneratedSubjectPair] = collect_pairs(
        brief=brief, seed=seed, harmonic_slots=harmonic_slots,
    )
    survivors: list[DcpSubjectResult] = []
    for pair in collected:
        result: DcpSubjectResult | None = evaluate_pair(
            pair=pair, brief=brief, seed=seed,
        )
        if result is not None:
            survivors.append(result)
    _logger.info(
        "seed %d: %d pairs collected, %d DCP-certified",
        seed, len(collected), len(survivors),
    )
    return len(collected), survivors


def rank_results(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """Dedupe by pair content, then rank: stretto-bearing subjects first,
    richer stretto first, earlier seed breaks ties (deterministic)."""
    seen: set[tuple] = set()
    unique: list[DcpSubjectResult] = []
    for r in results:
        key: tuple = _dedup_key(r.pair)
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return sorted(
        unique,
        key=lambda r: (-int(bool(r.stretto_offsets)), -r.richness, r.seed),
    )
