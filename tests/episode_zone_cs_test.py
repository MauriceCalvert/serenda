"""A zone skeleton's countersubject keeps the countersubject's OWN contour (O4).

`episode_planner_zone._extract_zone_cs` used to rebuild the zone CS's pitch levels from its degrees
with `compute_pitch_levels`, the SHORTEST diatonic path -- so a CS leap of a fifth or wider inside a
zone came out turned round (a rising sixth as a falling third), while the subject line beside it
kept its own levels. Every episode spins one of these skeletons, so the episode's CS was not the
certified countersubject and the vertical against the subject changed. Measured over the census
subjects (2026-09-24): 7 of 240 zone skeletons, over the 79 pairs the 64 census pieces draw.

The fixture is one 4/4 bar of eighths in three zones -- kopfmotiv [0, 3/8), fortspinnung
[3/8, 3/4), kadenz [3/4, 1) -- against a CS whose crotchet (note 2) straddles the kopfmotiv /
fortspinnung boundary, so the kopfmotiv's LAST CS note and the fortspinnung's FIRST are clipped:

    CS degrees      1   6   5 (crotchet)   1   2   7   1
    CS levels       0  +5  +4             0  +1  -1   0
                        ^ a rising sixth      ^ a falling fifth
"""
from fractions import Fraction

import pytest

from common.domain import GeneratedSubjectPair
from common.testing.dto_builders import a_pair, a_zones
from episode.episode_planner_skeleton import extract_paired_skeleton
from episode.episode_planner_zone import _extract_zone_cs, _zone_viable
from theory.harmony import compute_pitch_levels

_E: Fraction = Fraction(1, 8)
_SUBJECT_DEGREES: list[int] = [3, 4, 5, 4, 3, 2, 2, 1]
_SUBJECT_LEVELS: list[int] = [0, 1, 2, 1, 0, -1, -1, -2]


def _pair(*, cs_degrees: list[int], cs_durations: list[Fraction],
          cs_levels: list[int]) -> GeneratedSubjectPair:
    return a_pair(
        subject_degrees=_SUBJECT_DEGREES, subject_durations=[_E] * 8,
        subject_pitch_levels=_SUBJECT_LEVELS,
        cs1_degrees=cs_degrees, cs1_durations=cs_durations, cs1_pitch_levels=cs_levels,
        zones=a_zones(kopfmotiv_end=3, fortspinnung_end=6, kadenz_end=8),
    )


def _leaping_pair() -> GeneratedSubjectPair:
    return _pair(cs_degrees=[1, 6, 5, 1, 2, 7, 1],
                 cs_durations=[_E, _E, 2 * _E, _E, _E, _E, _E],
                 cs_levels=[0, 5, 4, 0, 1, -1, 0])


def check_a_rising_sixth_in_the_zone_KEEPS_its_direction() -> None:
    """The kopfmotiv's CS rises a sixth (1 -> 6, +5). The shortest path reads the same two degrees
    as a falling third (-2) -- the contour the old extraction produced, and must now be refused."""
    shortest: tuple[int, ...] = tuple(compute_pitch_levels(degrees=[1, 6, 5]))
    assert shortest == (0, -2, -3), "the fixture must discriminate: its sixth has to flip"
    lower: tuple[int, ...] = extract_paired_skeleton(
        pair=_leaping_pair(), source="kopfmotiv").lower_pitch_levels
    assert lower != shortest, "the zone CS was rebuilt by the shortest path: the sixth fell"
    assert lower == (0, 5, 4)


def check_an_inverted_zone_NEGATES_the_pairs_own_levels() -> None:
    """The inverted kopfmotiv mirrors the CS's OWN contour: the sixth now FALLS a sixth, not rises
    the third the shortest path would have negated into."""
    skeleton = extract_paired_skeleton(pair=_leaping_pair(), source="inverted_kopfmotiv")
    assert skeleton.lower_pitch_levels == (0, -5, -4)
    assert skeleton.lower_pitch_levels != (0, 2, 3), "negated the shortest-path contour"
    assert skeleton.lower_degrees == (1, 6, 5), "the degrees are not the inversion's business"
    assert skeleton.upper_pitch_levels == (0, -1, -2)


def check_a_clipped_first_and_last_note_rebase_on_the_zone() -> None:
    """The crotchet is the kopfmotiv's LAST CS note (clipped to its first eighth) and the
    fortspinnung's FIRST (clipped to its second). The fortspinnung's levels are rebased on that
    clipped note -- whose own level in the line is +4 -- and keep the falling fifth (5 -> 1) that the
    shortest path would have turned into a rising fourth."""
    pair: GeneratedSubjectPair = _leaping_pair()
    head = extract_paired_skeleton(pair=pair, source="kopfmotiv")
    assert head.lower_durations == (_E, _E, _E)
    spin = extract_paired_skeleton(pair=pair, source="fortspinnung")
    assert spin.lower_degrees == (5, 1, 2)
    assert spin.lower_durations == (_E, _E, _E)
    assert spin.lower_pitch_levels == (0, -4, -3)
    assert spin.lower_pitch_levels != tuple(compute_pitch_levels(degrees=[5, 1, 2]))
    close = extract_paired_skeleton(pair=pair, source="kadenz")
    assert close.lower_pitch_levels == (0, 1)


def check_viability_counts_the_notes_the_extraction_returns() -> None:
    """A minim CS head spans the whole kopfmotiv: ONE CS note, so the zone is unviable -- and the
    extraction returns exactly that one note, clipped. The fortspinnung opens on the same minim's
    clipped tail and is viable with three notes, rebased on it (own level 0) and keeping the sixth.
    Viability and extraction read one clipping rule, so they cannot disagree on a zone."""
    pair: GeneratedSubjectPair = _pair(cs_degrees=[1, 6, 5, 4, 3],
                                       cs_durations=[4 * _E, _E, _E, _E, _E],
                                       cs_levels=[0, 5, 4, 3, 2])
    assert not _zone_viable(pair=pair, source="kopfmotiv")
    degrees, durations, levels = _extract_zone_cs(
        pair=pair, zone_start=Fraction(0), zone_duration=3 * _E)
    assert (degrees, durations, levels) == ((1,), (3 * _E,), (0,))
    assert _zone_viable(pair=pair, source="fortspinnung")
    spin = extract_paired_skeleton(pair=pair, source="fortspinnung")
    assert spin.lower_durations == (_E, _E, _E)
    assert spin.lower_pitch_levels == (0, 5, 4)


def check_a_ragged_cs_line_is_REFUSED() -> None:
    """The levels are now READ, one per note: a CS line carrying fewer levels than degrees is a
    broken pair source, refused rather than silently indexed past or truncated."""
    pair: GeneratedSubjectPair = _pair(cs_degrees=[1, 6, 5, 1, 2, 7, 1],
                                       cs_durations=[_E, _E, 2 * _E, _E, _E, _E, _E],
                                       cs_levels=[0, 5, 4, 0, 1, -1])
    with pytest.raises(AssertionError, match="ragged"):
        _extract_zone_cs(pair=pair, zone_start=Fraction(0), zone_duration=3 * _E)
