"""The class of a move from one chord ROOT to the next -- the root-motion vocabulary of the hand grids.

`docs/Tier3_Design/cello_prelude.md` S2.2 and S8.11. ONE definition, read by the cello-prelude mines
(`tools/mine_cello_prelude_chains.py` publishes the hand chains, the period-2 runs and the link shares
on it; the census's downbeat links reuse it) and by the solo line's walk, which holds those same classes
at the model's bars. A walk that classed its moves any other way could not be judged against the mines.

A move is classed by the semitones UP from one root to the next: 1-2 a rising step, 3-4 a rising third,
5 a falling fifth, 7 a rising fifth, 8-9 a falling third, 10-11 a falling step. A tritone is a FIFTH when
it is the key's own diminished fifth -- IV to VII (falling) and VII to IV (rising) in major, VI to II and
II to VI in minor, read in the arriving key first, then the leaving one -- which is what lets a
falling-fifth chain pass through its diatonic tritone (BWV 1009 bar 50-51, F to B). Any other tritone
is a class of its own. A root that does not move is no move at all: a hold is not a link.
"""
from __future__ import annotations

FALLING_FIFTH: str = "falling_fifth"
RISING_FIFTH: str = "rising_fifth"
RISING_STEP: str = "rising_step"
FALLING_STEP: str = "falling_step"
FALLING_THIRD: str = "falling_third"
RISING_THIRD: str = "rising_third"
TRITONE: str = "tritone"
# The six classes a chain or a period-2 run is made of, in the mines' published order.
LINK_CLASSES: tuple[str, ...] = (FALLING_FIFTH, RISING_FIFTH, RISING_STEP, FALLING_STEP, FALLING_THIRD,
                                 RISING_THIRD)

_PITCH_CLASSES = 12
_TRITONE_SEMITONES = 6
_BY_SEMITONES: dict[int, str] = {1: RISING_STEP, 2: RISING_STEP, 3: RISING_THIRD, 4: RISING_THIRD,
                                 5: FALLING_FIFTH, 6: TRITONE, 7: RISING_FIFTH, 8: FALLING_THIRD,
                                 9: FALLING_THIRD, 10: FALLING_STEP, 11: FALLING_STEP}
# (mode, leaving root above the tonic, arriving root above the tonic) -> the fifth the tritone is.
_DIATONIC_TRITONE: dict[tuple[str, int, int], str] = {
    ("major", 5, 11): FALLING_FIFTH, ("major", 11, 5): RISING_FIFTH,
    ("minor", 8, 2): FALLING_FIFTH, ("minor", 2, 8): RISING_FIFTH}


def class_by_semitones(up: int) -> str:
    """The class of a move `up` semitones (mod 12), reading every tritone as a tritone."""
    assert 0 < up < _PITCH_CLASSES, f"a root move is 1-11 semitones up, got {up}; a hold is not a move"
    return _BY_SEMITONES[up]


def link_class(*, root_a: int, key_a: tuple[int, str], root_b: int, key_b: tuple[int, str]) -> str:
    """The class of the move from root `root_a` (in `key_a`) to root `root_b` (in `key_b`). Roots are pitch
    classes; a key is (tonic pitch class, mode). The two roots must differ."""
    up = (root_b - root_a) % _PITCH_CLASSES  # lawcheck: L028 pitch-class interval fold
    found = class_by_semitones(up)
    if found != TRITONE:
        return found
    for tonic, mode in (key_b, key_a):
        here = ((root_a - tonic) % _PITCH_CLASSES, (root_b - tonic) % _PITCH_CLASSES)  # lawcheck: L028 pc fold
        diatonic = _DIATONIC_TRITONE.get((mode, here[0], here[1]))
        if diatonic is not None:
            return diatonic
    return TRITONE
