# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Completeness: no clean pair is excluded (design S6).

The canonical fixture is the all-semiquaver subject countered note-against-note by an
all-semiquaver CS -- impossible under the old solver's CS_MIN_NOTE_DURATION floor, and
the whole point of the redesign. Rhythm is free either way: a running subject may have a
held CS and vice versa. A hand-built known-clean diatonic pair (parallel thirds) must be
admitted verbatim.
"""

from fractions import Fraction

from counterpoint.frame import MODE_PLAIN
from tests.counterpoint.support import (
    build, cells_from_notes, feasible, make_frame, pin_attacks, pin_realised,
    tonic_slot,
)


def _minor_frame(metre: tuple[int, int]):
    slots = (tonic_slot("Am", 9, Fraction(0), Fraction(metre[0], metre[1])),)
    return make_frame(key="Am", metre=metre, slots=slots, n_bars=1,
                      ranges={0: (55, 84), 1: (48, 79)})


def _all_sixteenths(n_cells: int) -> list[int]:
    return [1] * n_cells


def _quarters(n_cells: int) -> list[int]:
    return [1 if c % 4 == 0 else 0 for c in range(n_cells)]


def check_all_semiquavers_note_against_note_is_feasible() -> None:
    frame = make_frame(n_bars=2)                 # (1/4,1/4) window -> 1/16 grid, 32 cells
    gm = build(frame)
    pin_attacks(gm, 0, _all_sixteenths(gm.n_cells))
    pin_attacks(gm, 1, _all_sixteenths(gm.n_cells))
    assert feasible(gm), (
        "an all-16th subject cannot be countered note-against-note by an all-16th CS -- "
        "the exact fault the redesign exists to kill"
    )


def check_running_subject_held_countersubject_is_feasible() -> None:
    frame = make_frame(n_bars=2)
    gm = build(frame)
    pin_attacks(gm, 0, _all_sixteenths(gm.n_cells))   # running subject
    pin_attacks(gm, 1, _quarters(gm.n_cells))         # crotchet (the window's longest) CS
    assert feasible(gm)


def check_held_subject_running_countersubject_is_feasible() -> None:
    frame = make_frame(n_bars=2)
    gm = build(frame)
    pin_attacks(gm, 0, _quarters(gm.n_cells))         # held subject
    pin_attacks(gm, 1, _all_sixteenths(gm.n_cells))   # running CS
    assert feasible(gm)


def check_minor_raised_leading_tone_rising_is_admitted() -> None:
    """Stage E: a degree 7 rising to the tonic, spelled as the raised leading tone, is admitted
    (the correct minor spelling must be in the legal set). G#4 -> A4 over consonant thirds."""
    gm = build(_minor_frame((2, 4)))
    pin_realised(gm, 0, cells_from_notes([Fraction(1, 4)] * 2, [68, 69], gm.geom.unit, gm.n_cells))
    pin_realised(gm, 1, cells_from_notes([Fraction(1, 4)] * 2, [64, 65], gm.geom.unit, gm.n_cells))
    assert feasible(gm), "the raised leading tone rising to the tonic was excluded"


def check_minor_melodic_ascent_raised_sixth_is_admitted() -> None:
    """Stage E: the melodic-minor ascent F#4 -> G#4 -> A4 (raised 6 into raised 7 into tonic)
    is admitted -- the whole-tone ascent the augmented-second-free rule spells."""
    gm = build(_minor_frame((3, 4)))
    pin_realised(gm, 0, cells_from_notes([Fraction(1, 4)] * 3, [66, 68, 69], gm.geom.unit, gm.n_cells))
    pin_realised(gm, 1, cells_from_notes([Fraction(1, 4)] * 3, [62, 64, 65], gm.geom.unit, gm.n_cells))
    assert feasible(gm), "the melodic-minor raised-sixth ascent was excluded"


def check_known_clean_parallel_thirds_is_admitted() -> None:
    """C-D-E-F over A-B-C-D: consonant thirds throughout, moving in parallel -- clean
    (only parallel PERFECTS are faults), so the solver must admit it verbatim."""
    frame = make_frame(n_bars=1, ranges={0: (60, 84), 1: (55, 79)},
                       invertibility=MODE_PLAIN)
    gm = build(frame)
    quarter = [Fraction(1, 4)] * 4
    subj = cells_from_notes(quarter, [72, 74, 76, 77], gm.geom.unit, gm.n_cells)
    cs = cells_from_notes(quarter, [69, 71, 72, 74], gm.geom.unit, gm.n_cells)
    pin_realised(gm, 0, subj)
    pin_realised(gm, 1, cs)
    assert feasible(gm), "a clean parallel-thirds pair was excluded from the legal set"
