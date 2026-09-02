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
    mode: str = "major",
    unit: tuple[str, int, int] = ("", 0, 0), ordinal: int = 0,
) -> DcpSubjectResult:
    return DcpSubjectResult(
        pair=_pair(degrees=degrees), brief=a_brief(seed=seed, mode=mode), seed=seed,
        certification=_cert(*certified), stretto_offsets=offsets,
        richness=richness, inversion_stretto_offsets=inversion_offsets,
        inversion_richness=inversion_richness, cs_dovetail=cs_dovetail,
        cs_rhythm_changes=cs_rhythm_changes, unit=unit, ordinal=ordinal,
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


def check_rank_keeps_the_same_contour_in_both_modes() -> None:
    """MODE is part of a subject's identity: a minor and a major subject with the SAME
    degree-contour are distinct subjects, both kept. The bug this falsifies: dedup keyed
    on (degrees, durations) alone dropped every minor subject against the major one
    collected first, wiping minor from a --mode both sweep once major saturated the space."""
    major: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=0, richness=0.5, mode="major")
    minor: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=0, richness=0.5, mode="minor")
    ranked = rank_results(results=[major, minor])
    assert len(ranked) == 2, "a minor and a major subject of the same contour are distinct"
    assert {r.brief.mode for r in ranked} == {"major", "minor"}, ranked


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


def _seed2_pair() -> GeneratedSubjectPair:
    """A real certified prize (sweep seed 2, C major): invertible at 8/10/12 with a
    viable direct stretto at 1/4. Used to exercise evaluate_pair end to end."""
    e, s, x = Fraction(1, 8), Fraction(1, 16), Fraction(1, 4)
    return GeneratedSubjectPair(
        subject_degrees=[1, 4, 7, 6, 5, 6, 7, 1, 2],
        subject_durations=[x, e, e, e, e, s, s, s, s],
        answer_degrees=[5, 1, 4, 3, 2, 3, 4, 5, 6],
        answer_durations=[x, e, e, e, e, s, s, s, s], answer_type="real",
        cs1_degrees=[3, 2, 1, 7, 1, 2, 3, 2, 1],
        cs1_durations=[x, s, s, e, e, s, e, e, s],
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, -4, -1, -2, -3, -2, -1, 0, 1],
        cs1_pitch_levels=[0, -1, -2, -3, -2, -1, 0, -1, -2], cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=3, fortspinnung_end=9, kadenz_end=9,
                           codetta_end=None),
        home_key="C", metre=(4, 4), cs1_transform="counterpoint_solver",
        invertible_at=(8, 10, 12), inversion_shifts=((8, 14), (10, 16), (12, 11)))


def check_evaluate_pair_stamps_stretto_offsets_onto_the_pair() -> None:
    """evaluate_pair carries the viable direct-stretto delays onto the PAIR itself (as
    (offset, overlap, quality) triples), not only onto the result -- so a LIVE sweep
    pair renders its Direct-stretto demo section, matching a render-from-manifest pair.
    The bug this falsifies: the live pair's stretto_offsets stayed empty, so build_demo
    silently dropped the section."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_search import evaluate_pair
    pair: GeneratedSubjectPair = _seed2_pair()
    assert pair.stretto_offsets == (), "the raw solver pair carries no stretto yet"
    brief = build_search_brief(mode="major", seed=2, length_bars=1,
                               metre=(4, 4), harmonic_rhythm="bar")
    result = evaluate_pair(pair=pair, brief=brief, seed=2)
    assert result is not None and result.stretto_offsets, "seed 2 has a viable stretto"
    assert result.pair.stretto_offsets, "the LIVE pair must now carry the stretto"
    assert [t[0] for t in result.pair.stretto_offsets] == [
        o.offset for o in result.stretto_offsets], "same offsets, stamped as triples"
    assert all(len(t) == 3 for t in result.pair.stretto_offsets), "(offset, overlap, quality)"


def check_cs_motion_floor_rejects_drone_admits_movement() -> None:
    """The hard rhythmic-motion floor (_cs_has_rhythmic_motion): a countersubject
    must attack at least MIN_CS_ONSETS_PER_BAR times per bar. A single note held
    across the bar (the drone that aborted the invention compose -- one CS note
    overlaps every subject zone once, so no skeleton is voiceable) is refused; a
    CS at the floor is admitted; and the floor scales with the subject's bar
    length."""
    from common.testing.dto_builders import a_pair
    from subject_generator.subject_dcp_search import _cs_has_rhythmic_motion
    whole, half = Fraction(1), Fraction(1, 2)
    one_bar = a_brief(subject_length_bars=1)
    # 1 attack / bar -> a drone -> refused.
    drone = a_pair(cs1_degrees=[6], cs1_durations=[whole], cs1_pitch_levels=[0])
    assert not _cs_has_rhythmic_motion(pair=drone, brief=one_bar)
    # 2 attacks / bar -> exactly the floor -> admitted.
    moving = a_pair(cs1_degrees=[6, 5], cs1_durations=[half, half],
                    cs1_pitch_levels=[0, -1])
    assert _cs_has_rhythmic_motion(pair=moving, brief=one_bar)
    # the floor scales: a 2-bar subject needs >= 4 onsets, so 3 is still a drone.
    two_bar = a_brief(subject_length_bars=2)
    three = a_pair(cs1_degrees=[6, 5, 4], cs1_durations=[half, half, whole],
                   cs1_pitch_levels=[0, -1, -2])
    assert not _cs_has_rhythmic_motion(pair=three, brief=two_bar)
    four = a_pair(cs1_degrees=[6, 5, 4, 3], cs1_durations=[half, half, half, half],
                  cs1_pitch_levels=[0, -1, -2, -3])
    assert _cs_has_rhythmic_motion(pair=four, brief=two_bar)


def check_evaluate_pair_rejects_a_drone_countersubject() -> None:
    """evaluate_pair refuses a drone CS, so it never becomes a survivor and never
    reaches the committed library (the invention-abort fix). The drone below is
    statement-clean and invertible at 8/10/12 -- everything BUT rhythmic motion --
    so the refusal is attributable to the motion gate alone; the SAME subject with
    its real moving CS survives (check_evaluate_pair_stamps_stretto_offsets)."""
    import dataclasses
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_search import _statement_clean, evaluate_pair
    drone: GeneratedSubjectPair = dataclasses.replace(
        _seed2_pair(), cs1_degrees=[6], cs1_durations=[Fraction(1)],
        cs1_pitch_levels=[0],
    )
    brief = build_search_brief(mode="major", seed=2, length_bars=1,
                               metre=(4, 4), harmonic_rhythm="bar")
    assert _statement_clean(pair=drone, brief=brief), (
        "the drone is statement-clean, so only the motion gate can refuse it"
    )
    assert evaluate_pair(pair=drone, brief=brief, seed=2) is None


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


def check_dedup_keeps_the_best_ranked_pair() -> None:
    """Stage B: dedup keeps the BEST-ranked pair per subject, not whichever was collected
    first. A prize and a plain pair of the SAME subject both reach the ranker (many CS per
    subject); the prize survives whichever order they arrive in -- the falsifier for the old
    dedup-before-sort, which kept the first-seen pair."""
    off = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    inv = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    prize: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.8, inversion_richness=0.8,
        certified=(9, 11), offsets=off, inversion_offsets=inv)
    plain: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=0, richness=0.0, certified=(7,))
    for order in ([prize, plain], [plain, prize]):
        ranked = rank_results(results=list(order))
        assert len(ranked) == 1, "the same subject dedups to one row"
        assert ranked[0].is_prize, "dedup keeps the prize, not the plain pair collected first"


def check_dedup_distinguishes_contours_with_equal_degrees() -> None:
    """Stage B: two subjects sharing a mod-7 degree string but a different unwrapped contour
    (pitch levels) are DISTINCT subjects, both kept -- the degrees wrap, the realised contour
    does not, so pitch levels are part of the dedup identity."""
    import dataclasses
    a: DcpSubjectResult = _result(degrees=[1, 2, 1], seed=0, richness=0.5)  # levels [0, 1, 0]
    b_pair = dataclasses.replace(a.pair, subject_pitch_levels=[0, 8, 0])    # the 2 an 8ve up
    b: DcpSubjectResult = dataclasses.replace(a, pair=b_pair, seed=1)
    assert len(rank_results(results=[a, b])) == 2, "equal degrees, distinct contour -> distinct"


def check_rank_tiebreak_is_the_unit_not_the_seed() -> None:
    """Stage B: two survivors from DIFFERENT units but the SAME seed value (a --mode both /
    opening-swept sweep reuses seed integers across units) tie on every rank key but the last.
    The old `result.seed` tiebreak tied them, so their order depended on which unit the pool
    happened to finish first under --workers > 1; the (unit, ordinal) tiebreak orders them
    deterministically, so the ranking is a pure function of the result SET, not its order."""
    a: DcpSubjectResult = _result(degrees=[1, 2, 3], seed=0, richness=0.5, unit=("major", 5, 0))
    b: DcpSubjectResult = _result(degrees=[3, 4, 5], seed=0, richness=0.5, unit=("major", 1, 0))
    forward = [r.unit for r in rank_results(results=[a, b])]
    backward = [r.unit for r in rank_results(results=[b, a])]
    assert forward == backward == [("major", 1, 0), ("major", 5, 0)], (forward, backward)
