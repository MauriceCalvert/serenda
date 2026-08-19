"""Exhaustive sweep for subjects that work in invertible double counterpoint
at the octave, tenth and twelfth, ideally with viable stretto.

Per sweep seed the kopfmotiv enumeration is exhaustive and the FULL ranked
head pool is carried (keep_all_kopfmotivs -- no top-K trim), every
continuation stratum is walked and EVERY pair clearing the production
cascade is collected (no first-passer stop). Each collected pair then
passes the same D013/R015 statement walk and line-span ceiling the
production gate applies (generate._attempt_pair); its invertibility profile is
MEASURED once at pair export (counterpoint.certify, at 7/9/11 on the realised
derivative combinations) and READ here via DcpCertification.from_pair, and each is
scored for stretto: viable_stretto_offsets already restricts delays to the
first half of the subject, so every reported offset overlaps >= 50%.

Generation runs at the pipeline's tuned octave discipline (the brief's
inversion_distances stay [7]); pushing [7,9,11] into the brief would demand
strong-beat subject degrees inversion-safe against the TONIC ({1,3}), which
is empty on every dominant slot -- the space collapses -- and invertibility
is a property of the PAIR interval anyway, so it is certified post-hoc.
"""
import dataclasses
import logging
from dataclasses import dataclass

from common.domain import GeneratedSubjectPair, ResolvedBrief
from counterpoint.select import kopfmotiv_interest
from subject_generator.subject_dcp_rhythm_life import (
    DOVETAIL_WEIGHT,
    RHYTHM_VARIETY_WEIGHT,
    count_rhythm_changes,
    dovetail_score,
)
from subject_generator.subject_dcp_statement_gate import (
    MAX_LINE_SPAN_DIATONIC,
    statement_pair_faults,
)
from subject_generator.subject_dcp_stretto_rank import subject_stretto_richness
from subject_generator.subject_dcp_fixedvoice import FixedVoice
from subject_generator.subject_dcp_bridge import collect_pairs_via_solver
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_stretto import OffsetResult
from subject_generator.subject_dcp_stretto_offsets import viable_stretto_offsets
from theory.metre import build_onset_list

_logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DcpSubjectResult:
    """One certified survivor: the pair, its certification, its stretto, and the
    rhythmic life the countersubject achieved against the subject (cs_dovetail +
    cs_rhythm_changes -- reported and ranked on so the liveliest-CS survivors
    surface). The CS metrics default to 0 so test fixtures need not set them."""
    pair: GeneratedSubjectPair
    brief: ResolvedBrief
    seed: int
    certification: DcpCertification
    stretto_offsets: tuple[OffsetResult, ...]
    richness: float
    cs_dovetail: int = 0
    cs_rhythm_changes: int = 0
    subject_interest: float = 0.0   # selection-layer memorability (counterpoint.select)
    # The harmonic skeleton the unit actually solved over (Roman numerals). Recorded on
    # the result so the catalogue writes the REAL skeleton, never the per-bar heuristic
    # annotation that used to stand in for it. Empty only in test fixtures.
    skeleton: tuple[str, ...] = ()

    @property
    def cs_rhythm_life(self) -> int:
        """The composite CS rhythmic-life value ranked on: dovetailing plus
        rhythm variety, weighted exactly as the CS selection score weights them
        (countersubject_rhythm_life), so the tool ranks CS by the same measure
        the generator selected it under."""
        return (
            self.cs_dovetail * DOVETAIL_WEIGHT
            + self.cs_rhythm_changes * RHYTHM_VARIETY_WEIGHT
        )

    @property
    def is_prize(self) -> bool:
        """THE PRIZE: invertible at the TENTH AND TWELFTH (the valuable, voice-
        generating invertibilities) AND carrying a viable stretto -- the rarest,
        most valuable find (settled 2026-08-19). The OCTAVE is dropped from the
        requirement: ANDing it in clamps the two-voice span to an octave and bans
        the strong-beat perfect 5th, impoverishing the counterpoint for nothing a
        fugal composer uses -- a pair that ALSO happens to be octave-invertible is
        not disqualified, it simply is not required to be. Surfaced in its own
        manifest span and always rendered as a demo regardless of rank, so it can
        never be buried below the top-N."""
        certified: tuple[int, ...] = self.certification.certified_distances
        return 9 in certified and 11 in certified and bool(self.stretto_offsets)


def cs_rhythm_life_metrics(pair: GeneratedSubjectPair) -> tuple[int, int]:
    """(dovetail, rhythm_changes) of the pair's CS against its subject. Pure and
    read-only (countersubject_rhythm_life) -- no generator change; the tool
    computes it to report and rank CS quality."""
    subject: FixedVoice = FixedVoice(
        degrees=list(pair.subject_degrees),
        durations=list(pair.subject_durations),
        onsets=build_onset_list(durations=list(pair.subject_durations)),
        distance=7,
        pitch_levels=list(pair.subject_pitch_levels),
    )
    cs_onsets: list = build_onset_list(durations=list(pair.cs1_durations))
    dovetail: int = dovetail_score(
        cs_onsets=cs_onsets, cs_durations=list(pair.cs1_durations),
        fixed_voices=[subject],
    )
    changes: int = count_rhythm_changes(cs_durations=list(pair.cs1_durations))
    return dovetail, changes


def _dedup_key(pair: GeneratedSubjectPair) -> tuple:
    """Dedup by the SUBJECT (the head) alone -- distinct heads, not distinct pairs: the
    solver yields many CS for one subject, and the catalogue wants one entry per head."""
    return (tuple(pair.subject_degrees), tuple(pair.subject_durations))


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
) -> tuple[list[GeneratedSubjectPair], list[str]]:
    """Every clean pair the COUNTERPOINT SOLVER yields for this unit's frame,
    invertibility-stratified (design S8: the solver replaces the kopfmotiv/continuation
    cascade). *harmonic_slots* pins the skeleton (the exhaustive skeleton sweep); None
    draws it from the seed exactly as the old cascade did. The pairs flow unchanged into
    evaluate_pair, which certifies + strettos each. Returns (pairs, the skeleton the
    unit solved over) so the catalogue can record the real harmony."""
    collected, skeleton = collect_pairs_via_solver(
        brief=brief, seed=seed, harmonic_slots=harmonic_slots,
    )
    _logger.info("seed %d: solver yielded %d legal pairs", seed, len(collected))
    return collected, skeleton


def evaluate_pair(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, seed: int,
) -> DcpSubjectResult | None:
    """Gate one collected pair: statement walk, then DCP certification. A
    survivor is invertible at AT LEAST ONE of the octave/tenth/twelfth (the
    OR criterion, operator ruling 2026-07-20) -- the certified distance set
    is what the output reports, ranked so the tenth/twelfth-capable rise.
    Every statement-clean pair certifies at the octave by construction (the
    statement walk IS the octave-invertibility check), so this keeps the
    clean pairs and LABELS each with its capabilities rather than discarding
    all but the rare all-three subject."""
    if not _statement_clean(pair=pair, brief=brief):
        return None
    certification: DcpCertification = DcpCertification.from_pair(pair)
    if not certification.certified_distances:
        _logger.debug(
            "seed %d subject %s: invertible at NO distance (faults %s)",
            seed, pair.subject_degrees, certification.faults_by_distance,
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
    # Only announce the noteworthy survivors (invertible beyond the octave) at
    # INFO -- octave-only double counterpoint is the baseline and would flood
    # the console; it is still kept and counted, logged at DEBUG.
    beyond_octave: tuple[int, ...] = tuple(
        d for d in certification.certified_distances if d != 7
    )
    level: int = logging.INFO if beyond_octave else logging.DEBUG
    _logger.log(
        level, "seed %d: DCP survivor %s invertible@%s%s",
        seed, pair.subject_degrees, list(certification.certified_distances),
        f" ({len(offsets)} stretto)" if offsets else "",
    )
    dovetail, changes = cs_rhythm_life_metrics(pair=pair)
    return DcpSubjectResult(
        pair=pair, brief=brief, seed=seed, certification=certification,
        stretto_offsets=tuple(sorted(offsets, key=lambda r: r.offset)),
        richness=subject_stretto_richness(pair=pair),
        cs_dovetail=dovetail, cs_rhythm_changes=changes,
        subject_interest=_head_interest(pair=pair, brief=brief),
    )


def _head_interest(*, pair: GeneratedSubjectPair, brief: ResolvedBrief) -> float:
    """Memorability of the subject's HEAD -- the wheat-from-chaff signal, scored on the
    kopfmotiv zone's pitch levels against the affect contour (counterpoint.select). A
    head-pinned pair's zones carry the pinned head's exact note count (pair_export), so
    this scores precisely the head the solver was given; on a short debug frame the
    head may be the whole subject."""
    head_levels: list[int] = list(pair.subject_pitch_levels[:pair.zones.kopfmotiv_end])
    return kopfmotiv_interest(head_levels=head_levels, contour=brief.contour)


def search_seed(
    *, brief: ResolvedBrief, seed: int,
    harmonic_slots: list[str] | None = None,
) -> tuple[int, list[DcpSubjectResult]]:
    """One sweep unit (a seed, or a pinned skeleton with a deterministic
    seed): collect everything, gate everything. Returns the collected-pair
    count (for the manifest tally) and the survivors, each stamped with the
    skeleton the unit solved over."""
    collected, skeleton = collect_pairs(
        brief=brief, seed=seed, harmonic_slots=harmonic_slots,
    )
    survivors: list[DcpSubjectResult] = []
    for pair in collected:
        result: DcpSubjectResult | None = evaluate_pair(
            pair=pair, brief=brief, seed=seed,
        )
        if result is not None:
            survivors.append(dataclasses.replace(result, skeleton=tuple(skeleton)))
    n_tenth: int = sum(1 for s in survivors if 9 in s.certification.certified_distances)
    n_twelfth: int = sum(1 for s in survivors if 11 in s.certification.certified_distances)
    n_stretto: int = sum(1 for s in survivors if s.stretto_offsets)
    _logger.info(
        "seed %d: %d pairs collected, %d invertible (octave+); of those "
        "%d @tenth, %d @twelfth, %d stretto",
        seed, len(collected), len(survivors), n_tenth, n_twelfth, n_stretto,
    )
    return len(collected), survivors


def _rank_key(result: DcpSubjectResult) -> tuple:
    """Rank by DCP capability first, then SUBJECT MEMORABILITY, then countersubject
    rhythmic life, then stretto: the twelfth is rarest and prized highest, then the
    tenth, then breadth (all three). The solver's feasible=legal set is dominated by
    static subjects (a repeated degree is trivially legal), so within a capability tier
    the melodic-interest score (counterpoint.select) surfaces the memorable subjects
    ahead of the dull ones -- the selection layer the design moved melodic taste into.
    Then the liveliest CS, any viable stretto, stretto richness; the seed breaks ties
    deterministically (A005)."""
    certified: tuple[int, ...] = result.certification.certified_distances
    return (
        -int(11 in certified),          # twelfth-capable first (rarest)
        -int(9 in certified),           # then tenth-capable
        -len(certified),                # then breadth (all three > two > one)
        -round(result.subject_interest, 4),  # then the most memorable subject line
        -result.cs_rhythm_life,         # then the liveliest countersubject
        -int(bool(result.stretto_offsets)),
        -result.richness,
        result.seed,
    )


def rank_results(*, results: list[DcpSubjectResult]) -> list[DcpSubjectResult]:
    """Dedupe by pair content, then rank by DCP capability (twelfth, then tenth,
    then breadth), then CS rhythmic life, then stretto -- so the noteworthy,
    liveliest-CS subjects lead."""
    seen: set[tuple] = set()
    unique: list[DcpSubjectResult] = []
    for r in results:
        key: tuple = _dedup_key(r.pair)
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    return sorted(unique, key=_rank_key)
