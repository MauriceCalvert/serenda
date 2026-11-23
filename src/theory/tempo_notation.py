"""Metronome beat-unit arithmetic (notation_output.md S10.4, fixing #0065).

The beat unit a metronome mark shows DEPENDS ON THE METRE: quarters in
simple time, DOTTED quarters in compound /8, halves alla breve -- and the
printed number is the rate of THAT unit, not the raw quarter bpm (a 6/8
piece at quarter=132 beats dotted-quarter=88). One authority for both the
planner's engraved marking and the notation writers (A007); it lives in
theory because the planner and the output edge may both only import DOWN.

`felt_beat_length` reads the same unit as a LENGTH: the felt beat the phrase
breath is sized in (stage BR: a dotted crotchet in a compound /8 metre, 3/8
included; a minim alla breve; else a crotchet).
"""
from fractions import Fraction

# The beat units `metronome_unit` names, as lengths in whole notes, and the dot's factor.
_UNIT_LENGTHS: dict[str, Fraction] = {"eighth": Fraction(1, 8), "quarter": Fraction(1, 4), "half": Fraction(1, 2)}
_DOTTED: Fraction = Fraction(3, 2)


def metronome_unit(metre: tuple[int, int]) -> tuple[str, int]:
    """(beat-unit name, dots) for *metre*.

    THIS IS NOT `theory.metre.is_compound_metre` AND MUST NOT BE MADE INTO IT.
    The test below groups 3/8 with the compound metres on purpose: it answers
    the FELT beat -- what a conductor beats and what the mark prints -- and 3/8
    is felt one-in-a-bar (the BWV 935/938 "little prelude" manner). That
    reading is the operator's EAR, twice: Andante dotted-quarter 56 "brisk"
    (2026-08-25) and the 6/8 / 9/8 "half speed" refusal that re-anchored every
    compound metre on 3/8's pace (2026-09-17). `planner.tempo` dispatches its
    density span on this, and `tests/tempo_term_test.py` and
    `tests/metre_seed_test.py` both pin 3/8 as that anchor.

    `is_compound_metre` answers a different question -- how the NOTATED bar
    groups -- and reads 3/8 as simple triple, three eighth beats. Finding #0476
    (operator ruling 2026-09-21) settled that grouping question for the value
    split and the leaping bass, and deliberately did not reach this one: the
    two layers disagree about 3/8 because they are not asking the same thing.
    """
    assert isinstance(metre, tuple) and len(metre) == 2, (
        f"metre must be a (numerator, denominator) tuple, got {metre!r}"
    )
    if metre[1] == 8 and metre[0] % 3 == 0:  # lawcheck: L028 a numerator is a COUNT of denominator units -- its divisibility by three, one unit, no clock
        return "quarter", 1
    if metre == (12, 16):
        return "eighth", 1
    if metre[1] == 2:
        return "half", 0
    return "quarter", 0


def felt_beat_length(metre: tuple[int, int]) -> Fraction:
    """The FELT beat of *metre* in whole notes: `metronome_unit` read as a length -- the beat the conductor beats and
    the mark prints, the unit the phrase breath is sized in (his exemplar's half bar is two of them). Not
    `theory.metre.beat_length`, which answers the notated beat (three quavers in 3/8)."""
    unit, dots = metronome_unit(metre)
    return _UNIT_LENGTHS[unit] * (_DOTTED if dots else 1)


def metronome_per_minute(metre: tuple[int, int], quarter_bpm: int) -> int:
    """The displayed rate of the metre's beat unit at *quarter_bpm*."""
    assert quarter_bpm > 0, f"quarter_bpm {quarter_bpm} must be positive"
    quarters = felt_beat_length(metre) / _UNIT_LENGTHS["quarter"]
    scaled = quarter_bpm / quarters
    return round(scaled)
