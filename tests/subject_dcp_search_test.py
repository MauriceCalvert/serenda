"""Tests for the DCP sweep's ranking/dedup and the prize predicate.

rank_results groups survivors by intricacy RUNG (grail > tour_de_force > rich >
ordinary), inside a rung alternates HEAD CLASSES at the Bach class shares, and inside a
class alternates NOTE COUNTS at the class's own survivor shares (operator rulings
2026-09-15); within one note count of one class it orders by joint stretto quality,
then DCP CAPABILITY (twelfth, tenth, breadth), then CS rhythmic life, then stretto and
richness -- head memorability no longer ranks -- and dedupes identical subject content
across seeds. Fixtures that test the within-class order keep every subject in ONE head
class and ONE note count. is_prize marks THE GRAIL -- {tenth & twelfth} AND self-stretto AND mirror
(inversion) stretto (the octave dropped from the requirement, settled 2026-08-19; the
mirror stretto added to the gate 2026-08-21). (The manifest writer is tested in
subject_dcp_report_test.)
"""
import dataclasses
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
    """Equal capability (all three), one head class: a stretto lifts a subject to the
    tour_de_force rung above the strettoless one, and richness orders the strettable two."""
    strettoless_rich: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.9,
    )
    stretto_poor: DcpSubjectResult = _result(
        degrees=[2, 3, 4], seed=5, richness=0.2,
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
    """Within one rung and one head class: twelfth > tenth > octave-only; every one is
    kept (OR)."""
    octave: DcpSubjectResult = _result(
        degrees=[1, 2, 3], seed=0, richness=0.5, certified=(7,),
    )
    tenth: DcpSubjectResult = _result(
        degrees=[2, 3, 4], seed=1, richness=0.5, certified=(7, 9),
    )
    twelfth: DcpSubjectResult = _result(
        degrees=[3, 4, 5], seed=2, richness=0.5, certified=(7, 11),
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
    """A real certified prize (sweep seed 2, C major): invertible at 8/10/12. Its direct
    stretto at 1/4 died when the certifier began judging the leader's companion tail over the
    follower's overhang (2026-09-22) -- the stamping test below uses `_prize_c_24_02`."""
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


def _prize_c_24_02() -> GeneratedSubjectPair:
    """A committed prize (4-4_1bar_bar_2v `prize_C_24_02`, C major) whose direct stretto at
    1/2 survives the rendered-window certifier -- the leader's cs1 tail over the overhang
    included (2026-09-22). Written out so a re-sweep cannot move it."""
    q, s, h = Fraction(1, 4), Fraction(1, 16), Fraction(1, 2)
    e = Fraction(1, 8)
    return GeneratedSubjectPair(
        subject_degrees=[1, 2, 3, 1, 5, 5, 5],
        subject_durations=[q, q, s, s, s, s, q],
        answer_degrees=[5, 6, 7, 5, 1, 2, 2],
        answer_durations=[q, q, s, s, s, s, q], answer_type="tonal",
        cs1_degrees=[6, 5, 4, 3, 4, 6, 1],
        cs1_durations=[s, s, s, e, s, e, h],
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=[0, 1, 2, 0, 4, 4, 4],
        cs1_pitch_levels=[0, -1, -2, -3, -2, 0, 2], cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=5, fortspinnung_end=6, kadenz_end=7,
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
    pair: GeneratedSubjectPair = _prize_c_24_02()
    assert pair.stretto_offsets == (), "the raw solver pair carries no stretto yet"
    brief = build_search_brief(mode="major", seed=24, length_bars=1,
                               metre=(4, 4), harmonic_rhythm="bar")
    result = evaluate_pair(pair=pair, brief=brief, seed=24)
    assert result is not None and result.stretto_offsets, "prize_C_24_02 has a viable stretto"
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
    # a TWO-bar subject (eight crotchets): its last note, the close, starts at beat 4 of bar 2, so both bars are
    # judged (a bar starting at or after the subject's last onset is the close and is not -- countersubject_close.md)
    quarter = Fraction(1, 4)
    subject_2 = dict(subject_degrees=[1, 2, 3, 1, 2, 3, 4, 5], subject_durations=[quarter] * 8,
                     subject_pitch_levels=[0, 1, 2, 0, 1, 2, 3, 4])
    three = a_pair(cs1_degrees=[6, 5, 4], cs1_durations=[half, half, whole],
                   cs1_pitch_levels=[0, -1, -2], **subject_2)
    assert not _cs_has_rhythmic_motion(pair=three, brief=two_bar)
    four = a_pair(cs1_degrees=[6, 5, 4, 3], cs1_durations=[half, half, half, half],
                  cs1_pitch_levels=[0, -1, -2, -3], **subject_2)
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


# ---- the listed span: rung, then head class (operator ruling 2026-09-15) -----------------------

def check_rung_of_agrees_with_the_committed_row_query() -> None:
    """The survivor-side rung rank_results stratifies by is the row-side `_meets_intricacy` query's
    twin: over every capability combination it is the highest rung the committed row meets."""
    from itertools import product
    from common.constants import INTRICACY_LEVELS, INTRICACY_SOLO
    from subject_generator.subject_dcp_result_rank import rung_of
    from subject_source_dcp_select import _meets_intricacy
    off = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    interval_name = {7: 8, 9: 10, 11: 12}
    for tenth, twelfth, stretto, mirror in product((False, True), repeat=4):
        certified = (7,) + ((9,) if tenth else ()) + ((11,) if twelfth else ())
        result = _result(degrees=[1, 2, 3], seed=0, richness=0.5, certified=certified,
                         offsets=off if stretto else (), inversion_offsets=off if mirror else ())
        row = {"invertible_at": [interval_name[d] for d in certified],
               "stretto_offsets": list(off) if stretto else [],
               "inversion_stretto_offsets": list(off) if mirror else []}
        met = [lvl for lvl in INTRICACY_LEVELS
               if lvl != INTRICACY_SOLO and _meets_intricacy(row=row, level=lvl)]
        assert rung_of(result) == met[-1], (tenth, twelfth, stretto, mirror, met)


# A 3-note head shape per corpus head class (counterpoint.gesture_source.classify).
_CLASS_HEADS: dict[str, list[int]] = {
    "scale": [0, 1, 2], "neighbour": [0, 1, 0], "hammer": [0, 0, 0],
    "arpeggio": [0, 2, 4], "resolved_leap": [0, 3, 2], "octave_frame": [0, 7, 8],
}


def _class_row(cls: str, i: int) -> DcpSubjectResult:
    """An ordinary-rung survivor with a 3-note head of class *cls*; *i* is its fourth note, so every
    row is a distinct subject, and its unit, so the old score order would interleave rows by *i*."""
    levels: list[int] = _CLASS_HEADS[cls] + [10 + i]
    base: DcpSubjectResult = _result(degrees=[1, 2, 3, 4], seed=i, richness=0.0, certified=(7,),
                                     unit=("major", 1, i))
    pair = dataclasses.replace(
        base.pair, subject_pitch_levels=levels, subject_degrees=[(pl % 7) + 1 for pl in levels],
        zones=SubjectZones(kopfmotiv_end=3, fortspinnung_end=4, kadenz_end=4, codetta_end=None))
    return dataclasses.replace(base, pair=pair)


def check_the_listed_span_keeps_the_corpus_class_shares() -> None:
    """THE listed-span falsifier: inside a rung the ranked order alternates head classes at the Bach
    class shares, so a class over-represented among the survivors (scale, 10x the others) cannot crowd
    the listed top. In every prefix while each class still has rows, each class's count is within one
    row of its quota. The old score order listed these equal-scored rows one per class by unit --
    equal shares, whatever the corpus says -- and then scale alone."""
    from counterpoint.gesture_class import corpus_prior
    from subject_generator.subject_dcp_result_rank import head_class_of
    weights: dict[str, float] = corpus_prior()
    available: dict[str, int] = {cls: (200 if cls == "scale" else 20) for cls in _CLASS_HEADS}
    rows = [_class_row(cls, i) for cls, n in available.items() for i in range(n)]
    assert {head_class_of(r) for r in rows} == set(_CLASS_HEADS), "a fixture head misclassified"
    ranked = rank_results(results=rows)
    assert len(ranked) == len(rows)
    counts: dict[str, int] = dict.fromkeys(_CLASS_HEADS, 0)
    checked: int = 0
    for k, row in enumerate(ranked, start=1):
        counts[head_class_of(row)] += 1
        for cls, count in counts.items():
            assert abs(count - weights[cls] * k) < 1, (k, cls, count, round(weights[cls] * k, 2))
        checked = k
        if any(counts[c] == available[c] for c in counts):   # a class ran out: quotas stop binding
            break
    assert checked >= 50, f"only {checked} rows were checked before a class ran out"


def _count_row(n: int, i: int, *, dovetail: int) -> DcpSubjectResult:
    """A rich-rung survivor with a scale head and *n* notes; *i* makes it a distinct subject."""
    levels: list[int] = [0, 1, 2] + [10 + i + j for j in range(n - 3)]
    base: DcpSubjectResult = _result(degrees=[1] * n, seed=i, richness=0.0, certified=(7, 9, 11),
                                     cs_dovetail=dovetail, unit=("major", 1, i))
    pair = dataclasses.replace(
        base.pair, subject_pitch_levels=levels, subject_degrees=[(pl % 7) + 1 for pl in levels],
        zones=SubjectZones(kopfmotiv_end=3, fortspinnung_end=n, kadenz_end=n, codetta_end=None))
    return dataclasses.replace(base, pair=pair)


def check_the_listed_span_keeps_the_note_count_mix() -> None:
    """THE density falsifier: inside one class of one rung the ranked order alternates note counts at the
    survivors' own shares, so thin subjects the capability keys prefer (their countersubjects dovetail
    more) cannot crowd the listed top. Every prefix holds the five-note rows within one row of their 30%
    share. The capability order listed all 30 five-note rows before any of the 70 eight-note ones."""
    rows = ([_count_row(5, i, dovetail=9) for i in range(30)]
            + [_count_row(8, i, dovetail=1) for i in range(70)])
    ranked = rank_results(results=rows)
    assert len(ranked) == len(rows)
    thin: int = 0
    for k, row in enumerate(ranked, start=1):
        thin += len(row.pair.subject_degrees) == 5
        assert abs(thin - 0.3 * k) < 1, (k, thin)


# ---- the LINE frame (`invertible: false`, sg_engaging_subjects_solution.md 4.6) ------------------------

def _line_row(*, subject: int, cs_notes: int, ordinal: int, seed: int | None = None,
              mode: str = "major", certified: tuple[int, ...] = (7,)) -> DcpSubjectResult:
    """A LINE-frame survivor: subject *subject* (a scale head, so every fixture shares one head class and
    note count), a countersubject of *cs_notes* notes, at *ordinal* in its unit."""
    base: DcpSubjectResult = _class_row("scale", subject)
    line_seed: int = subject if seed is None else seed
    pair = dataclasses.replace(
        base.pair, cs1_degrees=[1] * cs_notes, cs1_durations=[Fraction(1, cs_notes)] * cs_notes,
        cs1_pitch_levels=[0] * cs_notes)
    return dataclasses.replace(
        base, pair=pair, brief=a_brief(seed=line_seed, mode=mode, invertible=False), seed=line_seed,
        certification=_cert(*certified), unit=(mode, 1, line_seed), ordinal=ordinal)


def check_line_frame_keeps_the_first_drawn_countersubject() -> None:
    """One subject, three candidates: the first drawn, a later one with a livelier rhythm, and a dense one
    certifying at the tenth and twelfth. A line frame keeps the FIRST drawn -- its countersubject is chosen by
    the composer that constructs it, never by the rank -- where the invertible rank keeps the capable one."""
    first = _line_row(subject=0, cs_notes=4, ordinal=0)
    lively = dataclasses.replace(_line_row(subject=0, cs_notes=6, ordinal=1), cs_dovetail=9, cs_rhythm_changes=5)
    capable = _line_row(subject=0, cs_notes=8, ordinal=2, certified=(7, 9, 11))
    assert [r.ordinal for r in rank_results(results=[capable, lively, first])] == [0]
    invertible = [dataclasses.replace(r, brief=a_brief(seed=0)) for r in (capable, lively, first)]
    assert [r.ordinal for r in rank_results(results=invertible)] == [2]


def check_line_frame_lists_in_sweep_order_not_capability() -> None:
    """Two subjects of one head class and note count: the later seed is a grail, the earlier certifies at the
    octave only. An invertible frame lists the grail first; a line frame keeps sweep order."""
    off = (_offset(offset=Fraction(1, 4), quality=Fraction(1)),)
    grail = dataclasses.replace(
        _line_row(subject=1, cs_notes=4, ordinal=0, seed=5, certified=(7, 9, 11)),
        stretto_offsets=off, inversion_stretto_offsets=off, richness=1.0, inversion_richness=1.0)
    octave_only = _line_row(subject=2, cs_notes=4, ordinal=0, seed=1)
    assert [r.seed for r in rank_results(results=[grail, octave_only])] == [1, 5]
    invertible = [dataclasses.replace(r, brief=a_brief(seed=r.seed)) for r in (grail, octave_only)]
    assert [r.seed for r in rank_results(results=invertible)] == [5, 1]


def check_line_frame_interleaves_modes_across_seeds() -> None:
    """Sweep order is seed first, so the listed top alternates major and minor subjects; a unit-first order
    would list every major subject before the first minor one."""
    rows = [_line_row(subject=i, cs_notes=4, ordinal=0, mode=mode)
            for mode in ("major", "minor") for i in range(4)]
    assert [r.brief.mode for r in rank_results(results=rows)] == ["major", "minor"] * 4


def check_rank_refuses_to_mix_an_invertible_and_a_line_frame() -> None:
    """REJECT: one ranking is one frame; survivors of both kinds together are refused."""
    import pytest
    line = _line_row(subject=0, cs_notes=4, ordinal=0)
    with pytest.raises(AssertionError, match="line frame"):
        rank_results(results=[line, dataclasses.replace(line, brief=a_brief(seed=0))])


def check_line_frame_requires_the_octave() -> None:
    """THE gate falsifier: the certified seed-2 pair re-stamped at the tenth and twelfth but NOT the octave
    survives on an invertible frame (at least one distance) and is refused on a line frame, whose exposition
    sounds the countersubject above the answer. Re-stamped at the octave alone it survives on both."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_search import evaluate_pair
    no_octave = dataclasses.replace(
        _seed2_pair(), invertible_at=(10, 12), inversion_shifts=((10, 16), (12, 11)))
    octave_only = dataclasses.replace(_seed2_pair(), invertible_at=(8,), inversion_shifts=((8, 14),))
    for invertible in (True, False):
        brief = build_search_brief(mode="major", seed=2, length_bars=1, metre=(4, 4),
                                   harmonic_rhythm="bar", invertible=invertible)
        assert (evaluate_pair(pair=no_octave, brief=brief, seed=2) is not None) is invertible
        assert evaluate_pair(pair=octave_only, brief=brief, seed=2) is not None


def _beat_octave_pair() -> GeneratedSubjectPair:
    """An authored pair whose canonical statement sounds C5/C4 then E5/E3: an octave class on two
    consecutive beats while both voices move (contrary) -- W4's `beat_octaves`, and nothing else."""
    q = Fraction(1, 4)
    return dataclasses.replace(
        _seed2_pair(),
        subject_degrees=[1, 3, 5, 3], subject_durations=[q, q, q, q], subject_pitch_levels=[0, 2, 4, 2],
        cs1_degrees=[1, 3, 3, 5], cs1_durations=[q, q, q, q], cs1_pitch_levels=[0, -5, -5, -3],
    )


def check_the_statement_counts_a_beat_octave() -> None:
    """The helper reads the canonical home-key statement through check_piece's own kind."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_statement_gate import statement_beat_octaves
    brief = build_search_brief(mode="major", seed=2, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    assert statement_beat_octaves(pair=_beat_octave_pair(), brief=brief) >= 1


def check_a_line_frame_refuses_a_beat_octave_the_solver_never_saw() -> None:
    """MUST REJECT: a LINE frame's countersubject is constructed, so W4's CP-SAT law never reaches
    it; the gate refuses the pair instead. An invertible frame is not refused here -- its solve
    already excludes the class (counterpoint.law_beat_octaves)."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_search import _statement_clean
    brief = build_search_brief(mode="major", seed=2, length_bars=1, metre=(4, 4), harmonic_rhythm="bar")
    pair = _beat_octave_pair()
    line_brief = dataclasses.replace(brief, invertible=False)
    invertible_brief = dataclasses.replace(brief, invertible=True)
    assert not _statement_clean(pair=pair, brief=line_brief)
    assert _statement_clean(pair=pair, brief=invertible_brief) is True
