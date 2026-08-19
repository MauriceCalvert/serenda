"""Tests for the DCP sweep's ranking/dedup and the prize predicate.

Under the OR criterion (operator ruling 2026-07-20) rank_results must order
by DCP CAPABILITY first -- twelfth-capable, then tenth-capable, then breadth --
then CS rhythmic life, then stretto and richness, and dedupe identical pair
content across seeds. is_prize marks the {tenth & twelfth} AND stretto find --
the octave dropped from the requirement (settled 2026-08-19). (The manifest
writer is tested in subject_dcp_report_test.)
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from common.testing.dto_builders import a_brief
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_search import DcpSubjectResult, rank_results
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
    certified: tuple[int, ...] = (7, 9, 11),
    cs_dovetail: int = 0, cs_rhythm_changes: int = 0,
) -> DcpSubjectResult:
    return DcpSubjectResult(
        pair=_pair(degrees=degrees), brief=a_brief(seed=seed), seed=seed,
        certification=_cert(*certified), stretto_offsets=offsets,
        richness=richness, cs_dovetail=cs_dovetail,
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


def check_is_prize_requires_tenth_twelfth_and_stretto() -> None:
    """The prize is {tenth & twelfth} AND stretto; the OCTAVE is not required
    (settled 2026-08-19). Missing the tenth, the twelfth, or the stretto is not a
    prize; a {10,12}-without-octave pair with a stretto IS one."""
    off = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    # tenth & twelfth WITHOUT the octave, plus a stretto -> a prize (the re-frame).
    assert _result(degrees=[1, 2, 3], seed=0, richness=0.0,
                   certified=(9, 11), offsets=off).is_prize
    # all-three still qualifies (the octave is not disqualifying).
    assert _result(degrees=[1, 2, 3], seed=0, richness=0.0,
                   certified=(7, 9, 11), offsets=off).is_prize
    # missing the stretto is not a prize.
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.0,
                       certified=(9, 11)).is_prize
    # missing the twelfth is not a prize.
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.0,
                       certified=(7, 9), offsets=off).is_prize
    # octave-only WITH a stretto is NOT a prize -- the octave-invertible-but-not-
    # 10th/12th falsifier the re-frame names.
    assert not _result(degrees=[1, 2, 3], seed=0, richness=0.0,
                       certified=(7,), offsets=off).is_prize
