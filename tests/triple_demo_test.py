"""Falsifiers for the triple invertible-counterpoint certifier (midi.triple_demo).

The certifier measures each pair's invertibility profile and the clean vertical
orderings. Two directions: the (0,1) pair profile MUST equal the 2-voice certifier's
(one source), and a triple whose third line duplicates the subject (parallel octaves
S-vs-CS2 everywhere) MUST certify NO clean ordering -- a rejection the certifier cannot
be allowed to miss.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair
from common.domain_subject import SubjectZones
from counterpoint.certify import invertibility_profile
from midi.triple_demo import triple_capabilities

_Q = [Fraction(1, 8)] * 6


def _triple(*, cs2_degrees, cs2_pitch_levels) -> GeneratedSubjectPair:
    """A minimal 3-voice pair. The subject/CS1 are a plain third-apart pair; the caller
    supplies CS2 so a test can make it clean-ish or a deliberate parallel of the subject."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 2, 3, 4, 3, 2], subject_durations=list(_Q),
        answer_degrees=[5, 6, 7, 1, 7, 6], answer_durations=list(_Q), answer_type="real",
        cs1_degrees=[3, 4, 5, 6, 5, 4], cs1_durations=list(_Q),
        cs2_degrees=cs2_degrees, cs2_durations=list(_Q),
        subject_pitch_levels=[0, 1, 2, 3, 2, 1], cs1_pitch_levels=[0, 1, 2, 3, 2, 1],
        cs2_pitch_levels=cs2_pitch_levels,
        zones=SubjectZones(kopfmotiv_end=2, fortspinnung_end=6, kadenz_end=6, codetta_end=None),
        home_key="C", metre=(4, 4),
    )


def check_home_pair_profile_matches_two_voice_certifier() -> None:
    """The (0,1) pair's profile in the triple IS the 2-voice certifier's verdict on the
    same S+CS1 -- the triple certifier must not invent a different answer for that pair."""
    pair = _triple(cs2_degrees=[5, 6, 7, 1, 7, 6], cs2_pitch_levels=[0, 1, 2, 3, 2, 1])
    caps = triple_capabilities(pair=pair, key="C", metre=(4, 4))
    assert set(caps.profiles) == {(0, 1), (0, 2), (1, 2)}
    assert caps.profiles[(0, 1)].distances == invertibility_profile(pair).distances


def check_subject_duplicated_as_cs2_certifies_no_clean_order() -> None:
    """CS2 == the subject: the two lines run in parallel octaves in every arrangement, a
    hard parallel_perfect, so NO vertical ordering can certify clean. A certifier that
    reported any clean ordering here would be admitting parallel octaves."""
    pair = _triple(cs2_degrees=[1, 2, 3, 4, 3, 2], cs2_pitch_levels=[0, 1, 2, 3, 2, 1])
    caps = triple_capabilities(pair=pair, key="C", metre=(4, 4))
    assert caps.clean_orders == (), (
        f"CS2 duplicates the subject (parallel octaves), yet the certifier reported "
        f"clean orderings {caps.clean_orders}"
    )
