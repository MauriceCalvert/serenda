# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Completeness: no clean pair is excluded (design S6).

The canonical fixture is the all-semiquaver subject countered note-against-note by an
all-semiquaver CS -- impossible under the old solver's CS_MIN_NOTE_DURATION floor, and
the whole point of the redesign. Rhythm is free either way: a running subject may have a
held CS and vice versa. A hand-built known-clean diatonic pair (parallel thirds) must be
admitted verbatim.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import Note
from counterpoint.frame import MODE_PLAIN
from tests.counterpoint.support import (
    build, cells_from_notes, detector_hard_faults, feasible, make_frame, pin_attacks,
    pin_realised, tonic_slot,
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


# W4's must-pass side (law_beat_octaves): an octave on a beat is legal unless the NEXT beat is also an
# octave with a voice changed in pitch. The set-equality windows hold no octave-class vertical, so these
# pinned fixtures are what keep the beat law from over-rejecting. Each is (metre, rhythm shared by both
# voices, subject midis, cs midis, per-voice sustain ceiling in cells or None for the window's).
_BEAT_OCTAVE_EXEMPT = {
    # octave, sixth, octave on beats 1-2-3: no two CONSECUTIVE beats are both octaves
    "octave_sixth_octave": ((3, 4), [Fraction(1, 4)] * 3, [72, 76, 79], [60, 67, 55], None),
    # the same octave re-struck on beat 2 after a neighbour figure in both voices: T3's `held`, not motion
    # (the adjacent-cell `moved` flags would call it motion; the beat law compares the beats' own pitches)
    "neighbour_restrike": ((2, 4), [Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)],
                           [72, 71, 72], [60, 62, 60], None),
    # one octave held across both beats of 2/4 (a half note each, so the ceiling is lifted to 8 cells)
    "held_octave": ((2, 4), [Fraction(1, 2)], [72], [60], 8),
}


def check_beat_octave_exemptions_are_admitted() -> None:
    for name, (metre, durs, subj, cs, ceiling) in _BEAT_OCTAVE_EXEMPT.items():
        frame = make_frame(metre=metre, n_bars=1, ranges={0: (55, 84), 1: (55, 84)})
        if ceiling is not None:
            frame = replace(frame, voice_max_cells={0: ceiling, 1: ceiling})
        onsets = [sum(durs[:i], Fraction(0)) for i in range(len(durs))]
        notes = [Note(pitch=m, onset=o, duration=d, voice=v, degree=1)
                 for v, midis in ((0, subj), (1, cs)) for o, d, m in zip(onsets, durs, midis)]
        assert detector_hard_faults(notes, frame) == [], f"{name} is not a clean fixture"
        gm = build(frame)
        pin_realised(gm, 0, cells_from_notes(durs, subj, gm.geom.unit, gm.n_cells))
        pin_realised(gm, 1, cells_from_notes(durs, cs, gm.geom.unit, gm.n_cells))
        assert feasible(gm), f"the clean {name} pair was excluded from the legal set"
