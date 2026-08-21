"""Tests for the DCP sweep's ranking/dedup and the prize predicate.

Under the OR criterion (operator ruling 2026-07-20) rank_results must order
by DCP CAPABILITY first -- twelfth-capable, then tenth-capable, then breadth --
then CS rhythmic life, then stretto and richness, and dedupe identical pair
content across seeds. is_prize marks THE GRAIL -- {tenth & twelfth} AND self-stretto
AND mirror (inversion) stretto (the octave dropped from the requirement, settled
2026-08-19; the mirror stretto added to the gate 2026-08-21) -- and grail subjects
lead the ranking by joint stretto quality. (The manifest writer is tested in
subject_dcp_report_test.)
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_result_rank import rank_results
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stretto import OffsetResult


def _cert(*certified: int) -> DcpCertification:
    """A certification clean at exactly the given distances (fault count 1 at
    the others)."""
    return DcpCertification(
        faults_by_distance=tuple(
            (d, 0 if d in certified else 1) for d in (7, 9, 11)
        ),
        shift_by_distance=tuple((d, d + 7) for d in (7, 9, 11)),
    )


def _pair(*, degrees: list[int]) -> GeneratedSubjectPair:
    n: int = len(degrees)
    quarters: list[Fraction] = [Fraction(1, 4)] * n
    return GeneratedSubjectPair(
        subject_degrees=degrees, subject_durations=quarters,
        answer_degrees=degrees, answer_durations=quarters,
        answer_type="tonal", cs1_degrees=[1] * n, cs1_durations=quarters,
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[d - degrees[0] for d in degrees],
        cs1_pitch_levels=[0] * n, cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=n, fortspinnung_end=n, kadenz_end=n, codetta_end=None,
        ),
        home_key="C", metre=(4, 4),
    )


def _offset(*, offset: Fraction, quality: Fraction) -> OffsetResult:
    return OffsetResult(
        offset=offset, viable=True, consonant_count=3, total_count=4,
        dissonance_cost=0, quality=quality,
    )


def _result(
    *, degrees: list[int], seed: int, richness: float,
    offsets: tuple[OffsetResult, ...] = (),
    inversion_offsets: tuple[OffsetResult, ...] = (),
    inversion_richness: float = 0.0,
    certified: tuple[int, ...] = (7, 9, 11),
    cs_dovetail: int = 0, cs_rhythm_changes: int = 0,
) -> DcpSubjectResult:
    return DcpSubjectResult(
        pair=_pair(degrees=degrees), brief=a_brief(seed=seed), seed=seed,
        certification=_cert(*certified), stretto_offsets=offsets,
        richness=richness, inversion_stretto_offsets=inversion_offsets,
        inversion_richness=inversion_richness, cs_dovetail=cs_dovetail,
        cs_rhythm_changes=cs_rhythm_changes,
    )


def check_rank_prefers_livelier_cs_within_a_tier() -> None:
    """Within one capability tier, the liveliest-CS subject ranks first (the
    reason CS rhythm-life is ranked on)."""
    dull: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.0, certified=(7, 9),
        cs_dovetail=2, cs_rhythm_changes=1,
    )
    lively: DcpSubjectResult = _result(
        degrees=[3, 2, 1], seed=1, richness=0.0, certified=(7, 9),
        cs_dovetail=8, cs_rhythm_changes=5,
    )
    ranked = rank_results(results=[dull, lively])
    assert [r.seed for r in ranked] == [1, 0], [r.seed for r in ranked]


def check_capability_still_outranks_cs_life() -> None:
    """CS rhythm-life is a within-tier tiebreak only -- a twelfth-capable dull-CS
    subject still outranks a tenth-only lively-CS one."""
    twelfth_dull: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.0, certified=(7, 11),
        cs_dovetail=0, cs_rhythm_changes=0,
    )
    tenth_lively: DcpSubjectResult = _result(
        degrees=[3, 2, 1], seed=1, richness=0.0, certified=(7, 9),
        cs_dovetail=9, cs_rhythm_changes=6,
    )
    ranked = rank_results(results=[tenth_lively, twelfth_dull])
    assert [r.seed for r in ranked] == [0, 1], [r.seed for r in ranked]


def check_rank_prefers_stretto_then_richness_then_seed() -> None:
    """Equal capability (all three) -> the secondary keys decide: stretto,
    then richness, then seed."""
    strettoless_rich: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.9,
    )
    stretto_poor: DcpSubjectResult = _result(
        degrees=[1, 3, 2], seed=5, richness=0.2,
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(3, 4)),),
    )
    stretto_rich: DcpSubjectResult = _result(
        degrees=[3, 2, 1], seed=7, richness=0.6,
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1)),),
    )
    ranked = rank_results(
        results=[strettoless_rich, stretto_poor, stretto_rich],
    )
    assert [r.seed for r in ranked] == [7, 5, 0], [r.seed for r in ranked]


def check_capability_outranks_stretto() -> None:
    """A twelfth-capable subject with NO stretto outranks an octave-only one
    that strettos richly -- capability is the primary key (OR criterion)."""
    twelfth_no_stretto: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.0, certified=(7, 11),
    )
    octave_rich_stretto: DcpSubjectResult = _result(
        degrees=[3, 2, 1], seed=1, richness=0.9, certified=(7,),
        offsets=(_offset(offset=Fraction(1, 4), quality=Fraction(1)),),
    )
    ranked = rank_results(results=[octave_rich_stretto, twelfth_no_stretto])
    assert [r.seed for r in ranked] == [0, 1], [r.seed for r in ranked]


def check_tenth_outranks_octave_only_and_all_survive() -> None:
    """Ordering twelfth > tenth > octave-only; every one is kept (OR)."""
    octave: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.5, certified=(7,),
    )
    tenth: DcpSubjectResult = _result(
        degrees=[1, 3, 2], seed=1, richness=0.5, certified=(7, 9),
    )
    twelfth: DcpSubjectResult = _result(
        degrees=[3, 1, 2], seed=2, richness=0.5, certified=(7, 11),
    )
    ranked = rank_results(results=[octave, tenth, twelfth])
    assert [r.seed for r in ranked] == [2, 1, 0], [r.seed for r in ranked]
    assert len(ranked) == 3, "OR keeps every invertible survivor"


def check_rank_dedupes_identical_pair_content_across_seeds() -> None:
    first: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=1, richness=0.5)
    duplicate: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=9, richness=0.5)
    other: DcpSubjectResult = _result(degrees=[1, 3, 5], seed=2, richness=0.5)
    ranked = rank_results(results=[first, duplicate, other])
    assert len(ranked) == 2, ranked
    assert {r.seed for r in ranked} == {1, 2}, ranked


def check_is_prize_requires_tenth_twelfth_and_both_strettos() -> None:
    """THE GRAIL: {tenth & twelfth} AND self-stretto AND mirror (inversion) stretto;
    the OCTAVE is not required (settled 2026-08-19). Missing ANY of the four is not a
    grail -- in particular the mirror stretto is now a hard requirement, the property
    the grail gate added (2026-08-21)."""
    off = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    inv = (_offset(offset=Fraction(1, 4), quality=Fraction(4, 5)),)
    # 10th & 12th + BOTH strettos (no octave) -> a grail.
    assert _result(degrees=[1, 2, 3], seed=0, richness=0.5, certified=(9, 11),
                   offsets=off, inversion_offsets=inv).is_prize
    # all-three still qualifies (the octave is not disqualifying).
    assert _result(degrees=[1, 2, 3], seed=0, richness=0.5, certified=(7, 9, 11),
                   offsets=off, inversion_offsets=inv).is_prize
    # self-stretto but NO mirror stretto -> NOT a grail (the new falsifier).
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.5,
                       certified=(9, 11), offsets=off).is_prize
    # mirror stretto but NO self-stretto -> not a grail.
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.5,
                       certified=(9, 11), inversion_offsets=inv).is_prize
    # missing the twelfth is not a grail even with both strettos.
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.5, certified=(7, 9),
                       offsets=off, inversion_offsets=inv).is_prize
    # octave-only with both strettos is NOT a grail.
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.5, certified=(7,),
                       offsets=off, inversion_offsets=inv).is_prize


def check_grail_leads_and_is_ranked_by_joint_quality() -> None:
    """Grail subjects lead the manifest, ordered by JOINT quality = the weaker of the
    two stretto richnesses. A grail whose weaker mirror is stronger outranks one whose
    self-stretto is huge but whose mirror is weak; both outrank a non-grail that is
    twelfth-capable."""
    off = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    inv = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    # grail A: balanced, weaker link 0.7.
    grail_balanced = _result(degrees=[1, 2, 3], seed=0, richness=0.8,
                             inversion_richness=0.7, certified=(9, 11),
                             offsets=off, inversion_offsets=inv)
    # grail B: lopsided, huge self but weak mirror -> joint (min) 0.3 < 0.7.
    grail_lopsided = _result(degrees=[3, 2, 1], seed=1, richness=0.99,
                             inversion_richness=0.3, certified=(9, 11),
                             offsets=off, inversion_offsets=inv)
    # non-grail: twelfth-capable, self-stretto only -> never leads a grail.
    non_grail = _result(degrees=[1, 3, 5], seed=2, richness=0.99,
                        certified=(7, 9, 11), offsets=off)
    ranked = rank_results(results=[non_grail, grail_lopsided, grail_balanced])
    assert [r.seed for r in ranked] == [0, 1, 2], [r.seed for r in ranked]
