# Degree convention: 1-based (tonic=1, leading tone=7)

"""The single invertibility MEASUREMENT (counterpoint.certify.invertibility_profile).

The measurement realises each derivative combination (CS shifted up by the inversion
distance plus whole octaves until the voices exchange) and judges it with the pair gate's
own authorities, per interval independently -- the profile a pair carries downstream.
Fixtures are hand-realisable and both directions are pinned:

- a third-over-pedal pair is invertible at 8, 10 and 12 (thirds/octaves only, oblique
  motion) -- the whole profile;
- a bare strong-beat FIFTH inverts to a fourth at the octave (fault) yet to a sixth at the
  tenth and an octave at the twelfth (clean) -- the distance-SELECTIVE falsifier: the
  profile is per-interval, not a single verdict;
- PARALLEL THIRDS in similar motion invert to parallel OCTAVES at the tenth -- the
  derived-parallel falsifier the mod-7 proxy cannot see, so the tenth must be ABSENT.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from counterpoint.certify import (
    DCP_DISTANCES, INTERVAL_NUMBER, exchange_shift, invertibility_profile,
)

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"


def _pair(
    *, subject_degrees: list[int], subject_pitch_levels: list[int],
    cs_degrees: list[int], cs_pitch_levels: list[int], durations: list[Fraction],
) -> GeneratedSubjectPair:
    """A minimal 2-voice pair carrying what the measurement reads."""
    n: int = len(subject_degrees)
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees, subject_durations=list(durations),
        answer_degrees=list(subject_degrees), answer_durations=list(durations),
        answer_type="tonal", cs1_degrees=cs_degrees, cs1_durations=list(durations),
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=subject_pitch_levels, cs1_pitch_levels=cs_pitch_levels,
        cs2_pitch_levels=None,
        zones=SubjectZones(kopfmotiv_end=n, fortspinnung_end=n, kadenz_end=n, codetta_end=None),
        home_key=_KEY, metre=_METRE,
    )


def _third_over_pedal() -> GeneratedSubjectPair:
    """Subject 3-2-3 over a held tonic: thirds (one weak passing second), oblique
    motion -- invertible at 8, 10 and 12."""
    return _pair(
        subject_degrees=[3, 2, 3], subject_pitch_levels=[0, -1, 0],
        cs_degrees=[1, 1, 1], cs_pitch_levels=[0, 0, 0],
        durations=[Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)],
    )


def check_profile_certifies_all_three() -> None:
    profile = invertibility_profile(_third_over_pedal())
    assert profile.distances == (8, 10, 12), profile
    assert set(profile.shift_by_distance) == {8, 10, 12}, profile


def check_strong_fifth_drops_octave_keeps_tenth_and_twelfth() -> None:
    """A struck fifth derives a FOURTH at the octave (unprepared strong-beat
    dissonance) but a SIXTH at the tenth and an OCTAVE at the twelfth -- the profile
    is per-interval, so the octave is ABSENT and the tenth/twelfth PRESENT."""
    profile = invertibility_profile(_pair(
        subject_degrees=[5], subject_pitch_levels=[0],
        cs_degrees=[1], cs_pitch_levels=[0], durations=[Fraction(1, 2)],
    ))
    assert profile.distances == (10, 12), profile


def check_parallel_thirds_drop_the_tenth() -> None:
    """Similar-motion thirds derive parallel OCTAVES at the tenth -- the derived
    parallel the safe-interval proxy cannot detect, so the tenth is ABSENT."""
    profile = invertibility_profile(_pair(
        subject_degrees=[3, 4], subject_pitch_levels=[0, 1],
        cs_degrees=[1, 2], cs_pitch_levels=[0, 1],
        durations=[Fraction(1, 4), Fraction(1, 4)],
    ))
    assert 10 not in profile.distances, profile


def check_exchange_shift_exchanges_and_preserves_class() -> None:
    """The shift is the distance mod 7 (Taneyev class arithmetic intact) and large
    enough that the shifted CS opens ABOVE the whole subject."""
    for distance in DCP_DISTANCES:
        shift: int = exchange_shift(
            subject_degrees=[3, 2, 3], subject_pitch_levels=[0, -1, 0],
            cs_degrees=[1, 1, 1], cs_pitch_levels=[0, 0, 0], distance=distance,
        )
        assert shift % 7 == distance % 7, (distance, shift)
        # Subject tops out at position 3*7+2 = 23; CS floor is 2*7+0 = 14 (certify anchors).
        assert 14 + shift > 23, (distance, shift)


def check_profile_shift_matches_exchange_shift() -> None:
    """The shift the profile records for each certified interval equals the standalone
    exchange_shift -- the value the catalogue export reads back."""
    pair = _third_over_pedal()
    profile = invertibility_profile(pair)
    for interval, shift in profile.shift_by_distance.items():
        step: int = next(d for d, n in INTERVAL_NUMBER.items() if n == interval)
        assert shift == exchange_shift(
            subject_degrees=list(pair.subject_degrees),
            subject_pitch_levels=list(pair.subject_pitch_levels),
            cs_degrees=list(pair.cs1_degrees),
            cs_pitch_levels=list(pair.cs1_pitch_levels), distance=step,
        ), interval


def check_profile_is_deterministic() -> None:
    runs = [invertibility_profile(_third_over_pedal()) for _ in range(3)]
    assert runs[0] == runs[1] == runs[2], runs
