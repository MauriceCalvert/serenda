"""planner.phrase_breath_approach: the breath's approach as the runner walks it (the BR design's S4.2), on the
hand-built two-bar span of tests/breath_runner_fixture.py (C major, 4/4, the felt beat a crotchet).

- the approach rhythm is the span's cell augmented while every note stays UNDER a felt beat, else the cell's own --
  must reject an approach note of a felt beat (the crotchet cell augmented to minims keeps its crotchets);
- the opening is the window's own rule (`entry_opening`): an upper figure's third, the foundation's root, a voice-led
  entry's member; outside a comma the walk opens on it -- must reject an opening off the rule (the parallel family's
  root opening kept, never moved to the third) -- and at a comma an upper runner never opens on the held dominant
  root (the parallel family's root opening moved to the third);
- the walk tiles the approach rhythm from P, each statement on the next rotation anchor at the planned seat;
- over a held root no note but the clausula sounds the root -- must reject a comma approach note on the held root.
E008: every expectation is a rule stated here, never a past output.
"""
from fractions import Fraction

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD
from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_PARALLEL, FIGURE_RELIEF_AUGMENT
from common.domain import GestureCell
from common.domain_figure_entry import FigureEntry
from planner.phrase_breath_approach import ApproachFrame, approach_rhythm, approach_walk, avoid_root, window_opening
from planner.phrase_breath_runner import approach_frame
from planner.spun_runner_geometry import rotation, seat
from tests import breath_runner_fixture as fx


def _frame(*, kind: str, lead: int, family: str | None = None) -> ApproachFrame:
    parts = fx.windows(kind=kind, lead=lead, family=family)
    return approach_frame(breath=fx.breath(kind=kind), parts=parts, entries={})


def check_the_approach_rhythm_is_the_cell_slowed_under_a_felt_beat() -> None:
    slow = approach_rhythm(cell=fx.SEMIQUAVERS, felt=fx.FELT)
    assert slow == tuple(d * FIGURE_RELIEF_AUGMENT for d in fx.SEMIQUAVERS.durations) and max(slow) < fx.FELT


def check_an_augmented_note_of_a_felt_beat_keeps_the_cells_own_rhythm() -> None:
    """Must-reject: the crotchet cell augmented would sound minims, notes of two felt beats -- held notes, not motion
    slowing; at the equality (a quaver cell augmented to exactly a felt beat) the cell's own rhythm stands too."""
    assert approach_rhythm(cell=fx.CROTCHETS, felt=fx.FELT) == fx.CROTCHETS.durations
    quavers = GestureCell(intervals=(1, 1), durations=(Fraction(1, 8),) * 3)
    assert approach_rhythm(cell=quavers, felt=fx.FELT) == quavers.durations


def check_the_opening_is_the_windows_own_rule() -> None:
    upper = fx.windows(kind=fx.PLAIN, lead=fx.SOPRANO)[fx.SOPRANO][1]
    lower = fx.windows(kind=fx.PLAIN, lead=fx.BASS)[fx.BASS][1]
    assert window_opening(upper, None) == BREATH_MEMBER_THIRD
    assert window_opening(lower, None) == BREATH_MEMBER_ROOT
    assert window_opening(upper, FigureEntry(member=4, shift=0)) == 4


def check_the_walk_tiles_the_approach_rhythm_from_p_on_the_rotation() -> None:
    """The plain upper approach over [1, 3/2): quavers from P, the statement opening on the rotation's third anchor
    at the planned seat and walking the cell's intervals literally."""
    frame = _frame(kind=fx.PLAIN, lead=fx.SOPRANO)
    walk = approach_walk(frame=frame, end=frame.breath.landing, comma=False)
    assert [o for o, _d, _p in walk] == [Fraction(1) + i * Fraction(1, 8) for i in range(4)]
    first = rotation(frame.approach, 0, BREATH_MEMBER_THIRD)[0]
    assert [p for _o, _d, p in walk] == [first, first + 1, first + 2, first + 1]


def check_outside_a_comma_the_walk_opens_on_the_rule_even_the_root() -> None:
    """Must-reject an opening off the rule outside a comma: the parallel family's upper figure opens on the root."""
    frame = _frame(kind=fx.PLAIN, lead=fx.SOPRANO, family=FIGURE_FAMILY_PARALLEL)
    walk = approach_walk(frame=frame, end=frame.breath.landing, comma=False)
    assert frame.opening == BREATH_MEMBER_ROOT
    assert (walk[0][2] - seat(frame.approach, 0)) % DIATONIC_DEGREE_COUNT == BREATH_MEMBER_ROOT


def check_at_a_comma_an_upper_runner_never_opens_on_the_held_root() -> None:
    """The parallel family's rule opens on the root; over the held dominant root the comma opens on its third."""
    frame = _frame(kind=fx.COMMA, lead=fx.SOPRANO, family=FIGURE_FAMILY_PARALLEL)
    walk = approach_walk(frame=frame, end=frame.breath.landing, comma=True)
    assert frame.opening == BREATH_MEMBER_ROOT
    assert walk[0][2] == rotation(frame.approach, 0, BREATH_MEMBER_THIRD)[0]


def check_over_a_held_root_no_note_but_the_clausula_sounds_it() -> None:
    """Must-reject a note on the held root: each moves to the chord's third or fifth; the clausula (the last, kept
    where it is fixed after) stays."""
    frame = _frame(kind=fx.COMMA, lead=fx.SOPRANO)
    base = seat(frame.approach, 0)
    walk = [(Fraction(1), Fraction(1, 8), base), (Fraction(9, 8), Fraction(1, 8), base + 1),
            (Fraction(5, 4), Fraction(1, 8), base + 7), (Fraction(11, 8), Fraction(1, 8), base)]
    kept = avoid_root(walk, rw=frame.approach, shift=0, keep_last=True)
    assert [(p - base) % DIATONIC_DEGREE_COUNT for _o, _d, p in kept[:-1]] == [2, 1, 2] and kept[-1] == walk[-1]
    every = avoid_root(walk, rw=frame.approach, shift=0, keep_last=False)
    assert all((p - base) % DIATONIC_DEGREE_COUNT != BREATH_MEMBER_ROOT for _o, _d, p in every)
