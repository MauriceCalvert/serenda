"""#0056: the strong-beat consonance predicate with the R014 relaxation,
and the double-counterpoint dud screen built on it.

Falsifiable fixtures: the relaxation MUST rescue a degree the tonic seed
falsely rejected (degree 4 vs answer-degree 2 -- a 3rd inverting to a 6th),
MUST leave the seed in force where it is feasible, and MUST NOT fabricate
feasibility where none exists (degrees a 2nd apart admit no consonant CS).
"""

from fractions import Fraction

from subject_generator.harmony import consonant_cs_degrees
from subject_generator.countersubject import double_counterpoint_dud_beats
from subject_generator.solver import FixedVoice

_OCTAVE: list[int] = [7]


def check_r014_relaxation_rescues_false_dud() -> None:
    """subj=6, ans=2 at the octave: the tonic seed is {1,3,6}, which has no
    degree consonant with answer-degree 2, so the seeded gate returns empty
    (the #0056 false clang). Degree 4 is a 3rd from both (inverting to a
    6th) -- genuinely consonant and invertible -- so the R014 relaxation
    must surface it."""
    allowed = consonant_cs_degrees(
        fixed=[(6, 7, False), (2, 7, False)],
        inversion_distances=_OCTAVE,
        mode="major",
    )
    assert allowed == frozenset({4}), allowed


def check_seed_honored_when_feasible() -> None:
    """When the tonic seed and per-voice consonance agree (a single voice on
    the tonic), the result is the seeded set {1,3,6} -- the relaxation does
    NOT fire and never admits a non-seed degree like 4."""
    allowed = consonant_cs_degrees(
        fixed=[(1, 7, False)],
        inversion_distances=_OCTAVE,
        mode="major",
    )
    assert allowed == frozenset({1, 3, 6}), allowed
    assert 4 not in allowed


def check_genuine_dud_survives_relaxation() -> None:
    """Degrees a 2nd apart (subj=1, ans=2) admit NO degree consonant with
    both, even with the seed dropped -- the relaxation must not fabricate
    feasibility."""
    allowed = consonant_cs_degrees(
        fixed=[(1, 7, False), (2, 7, False)],
        inversion_distances=_OCTAVE,
        mode="major",
    )
    assert allowed == frozenset(), allowed


def _voice(degrees: list[int]) -> FixedVoice:
    durations = [Fraction(1, 4)] * len(degrees)
    onsets = [Fraction(i, 4) for i in range(len(degrees))]
    return FixedVoice(
        degrees=degrees, durations=durations, onsets=onsets, distance=7,
    )


def check_dud_beats_flag_forced_clang() -> None:
    """A subject pinned on 1 against an answer pinned on 2 clangs at every
    strong beat; both metric strong beats in the bar (0 and 1/2) are duds."""
    duds = double_counterpoint_dud_beats(
        fixed_voices=[_voice([1, 1, 1, 1]), _voice([2, 2, 2, 2])],
        inversion_distances=_OCTAVE,
        mode="major",
        metre=(4, 4),
        span=Fraction(1),
    )
    assert [t for t, _ in duds] == [Fraction(0), Fraction(1, 2)], duds


def check_consonant_pair_has_no_duds() -> None:
    """subj=1 against ans=3 (a 3rd) admits a consonant CS at every beat -- no
    duds, so the pair is double-counterpoint feasible."""
    duds = double_counterpoint_dud_beats(
        fixed_voices=[_voice([1, 1, 1, 1]), _voice([3, 3, 3, 3])],
        inversion_distances=_OCTAVE,
        mode="major",
        metre=(4, 4),
        span=Fraction(1),
    )
    assert duds == [], duds
