"""L010's melodic-minor amendment (operator ruling 2026-09-22, #0411): the raised 6th of a
minor key area is licit where it STEPS BY A WHOLE TONE into a raised 7th that is itself licit.

It widens ONE existing clause rather than adding one beside it. `licit_raise_of` already
licensed the melodic 6th where the 6th's OWN slot raises the 7th; the ascent that crosses a
slot boundary -- the 6th under the pre-dominant, the leading tone in the dominant it steps
into -- had no licence at all. That is `duetto G/1007` bar 32: an F# in the `iv (PD)` slot of
A minor, stepping to the G# of the `V` beside it, reported `unwarranted_chromatic`.

The FIGURAL clause can never cover this case, by construction: a figural chromatic must step
by a SEMITONE to a licit tone, and raising the 6th exists precisely to make that step a WHOLE
TONE. The interval the raise is for is the one that disqualifies it from the other licence.

Corpus, over 11,794 minor key areas: of 10,763 melodic steps approaching the raised 7th from
the 6th degree, Bach raises the 6th in 90.2%.

This file is written around the REJECTIONS. The licence must be narrow in every direction it
could leak: one degree, one interval, one direction, minor only, and the destination has to be
licit where it actually sounds.
"""
from fractions import Fraction

from checker.piece_checker_chromatic import _ascent_slot, _check_chromatic_warrant
from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony_warrant import licit_raise_of, pitch_is_licit

_BL = Fraction(1)
# _check_chromatic_warrant needs no metre -- the fault it raises carries an onset, not a bar

# A minor: natural scale A B C D E F G. The 6th is F (pc 5), raised F# (6);
# the 7th is G (pc 7), raised G# (8).
_F_SHARP: int = 54
_G_SHARP: int = 56
_F_NATURAL: int = 53


def _slot(*, start: Fraction, end: Fraction, key: str, numeral: str, function: str,
          chord: frozenset[int], raised: frozenset[int]) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key=key, function=function, numeral=numeral,
        root_pc=0, chord_pcs=chord, raised_natural_pcs=raised, is_dominant_prep=False,
    )


def _iv() -> HarmonicSlot:
    """A minor's iv: D-F-A. Warrants NOTHING -- this is the slot the 6th sits in."""
    return _slot(start=Fraction(0), end=_BL, key="Am", numeral="iv", function="PD",
                 chord=frozenset({2, 5, 9}), raised=frozenset())


def _V() -> HarmonicSlot:
    """A minor's V: E-G#-B. Warrants the raised 7th (natural pc 7) and nothing else."""
    return _slot(start=_BL, end=_BL * 2, key="Am", numeral="V", function="D",
                 chord=frozenset({4, 8, 11}), raised=frozenset({7}))


def _note(*, pitch: int, onset: Fraction) -> Note:
    return Note(pitch=pitch, onset=onset, duration=Fraction(1, 8), voice=0, degree=1,
                local_key="Am")


def _faults(pitches: list[tuple[int, Fraction]], slots: tuple[HarmonicSlot, ...]) -> list:
    grid: HarmonicGrid = HarmonicGrid(slots=slots)
    notes: list[Note] = [_note(pitch=p, onset=o) for p, o in pitches]
    return _check_chromatic_warrant({0: notes}, grid)


# ---------------------------------------------------------------------------
# The amendment
# ---------------------------------------------------------------------------


def check_the_sixth_is_licensed_by_the_slot_it_steps_into() -> None:
    """duetto G/1007 bar 32, reduced: F# under `iv`, stepping a whole tone to the G# of the
    `V` beside it. Before the amendment this was `unwarranted_chromatic`."""
    assert not _faults(
        [(_F_SHARP, Fraction(3, 4)), (_G_SHARP, _BL)], (_iv(), _V()),
    ), "the melodic 6th stepping into the next slot's leading tone must be licit"


def check_the_warrant_states_which_natural_the_sixth_raises() -> None:
    """The false-relation test reads `licit_raise_of`, not the chromatic test, so the widened
    clause has to answer there too -- otherwise the note is licit to one check and INVISIBLE
    to the other, which is the bug that function's own docstring records."""
    assert licit_raise_of(pc=_F_SHARP % 12, slot=_iv(), into_slot=_V()) == 5, (
        "the raised 6th must report F as the natural it raises, for the false-relation test"
    )
    assert pitch_is_licit(pitch=_F_SHARP, slot=_iv(), into_slot=_V())


def check_the_slot_scoped_clause_is_unchanged() -> None:
    """The regression guard: where the 6th's OWN slot raises the 7th it was already licit,
    and must still be, with no `into_slot` at all."""
    assert licit_raise_of(pc=_F_SHARP % 12, slot=_V()) == 5
    assert pitch_is_licit(pitch=_F_SHARP, slot=_V())


# ---------------------------------------------------------------------------
# Fixtures the licence MUST REJECT
# ---------------------------------------------------------------------------


def check_a_sixth_that_goes_nowhere_is_still_unwarranted() -> None:
    """No next note at all. The licence is about an ASCENT, so a raised 6th ending a line
    has nothing to be licensed by."""
    assert _faults([(_F_SHARP, Fraction(3, 4))], (_iv(), _V())), (
        "a raised 6th with no successor must still fault"
    )


def check_a_sixth_that_descends_is_still_unwarranted() -> None:
    """G# down to F#. The melodic minor raises the 6th ASCENDING; the descending form is the
    natural minor and needs no raise."""
    assert _faults(
        [(_G_SHARP, Fraction(1, 2)), (_F_SHARP, Fraction(3, 4))], (_iv(), _V()),
    ), "a descending raised 6th must still fault"


def check_a_leap_is_not_a_step() -> None:
    """F# to the G# an octave up. The ruling says STEPPING by a whole tone; a leap to the
    same pitch class is a different gesture and the ear hears it as one."""
    assert _faults(
        [(_F_SHARP, Fraction(3, 4)), (_G_SHARP + 12, _BL)], (_iv(), _V()),
    ), "a leap to the leading tone must not license the 6th"


def check_only_a_whole_tone_opens_the_licence() -> None:
    """The discriminator itself, because it cannot be isolated at the checker level: a
    semitone above the raised 6th is G natural, which is DIATONIC in A minor, so the FIGURAL
    clause licenses that note on its own and a checker-level fixture would pass for the wrong
    reason. `_ascent_slot` is what decides whether the melodic clause is offered at all, so it
    is tested directly -- None for a semitone, None for a leap, the next slot for a whole tone."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_iv(), _V()))
    def step(to: int) -> object:
        return _ascent_slot(
            [_note(pitch=_F_SHARP, onset=Fraction(3, 4)), _note(pitch=to, onset=_BL)],
            0, grid,
        )
    assert step(_G_SHARP) is not None, "a whole tone must open the licence"
    assert step(_G_SHARP - 1) is None, "a semitone is the figural clause's shape, not this one"
    assert step(_G_SHARP + 12) is None, "a leap is not a step"
    assert step(_F_SHARP - 2) is None, "a descent is not an ascent"


def check_the_destination_must_itself_be_licit() -> None:
    """The same ascent into a slot that warrants NOTHING. If the leading tone is unwarranted
    where it sounds, it cannot license the note below it -- otherwise two unwarranted notes
    would license each other."""
    second_iv: HarmonicSlot = _slot(
        start=_BL, end=_BL * 2, key="Am", numeral="iv", function="PD",
        chord=frozenset({2, 5, 9}), raised=frozenset(),
    )
    assert _faults(
        [(_F_SHARP, Fraction(3, 4)), (_G_SHARP, _BL)], (_iv(), second_iv),
    ), "an ascent into an unwarranted leading tone must not be licensed"


def check_the_natural_sixth_needs_no_licence_and_never_faulted() -> None:
    """The control. An unraised 6th is diatonic, so the 9.8% of Bach's approaches that keep
    the augmented second are legal without any of this."""
    assert not _faults(
        [(_F_NATURAL, Fraction(3, 4)), (_G_SHARP, _BL)], (_iv(), _V()),
    ), "the natural 6th is diatonic and must never have needed a warrant"


def check_a_major_key_gets_no_melodic_minor_licence() -> None:
    """C major's degree-6 is A and its degree-7 is B, already the leading tone, so no slot
    ever declares the 7th raised and the clause cannot fire. A raised 6th (A#) stepping a
    whole tone to C is an ordinary unwarranted chromatic."""
    major_iv: HarmonicSlot = _slot(
        start=Fraction(0), end=_BL, key="C", numeral="IV", function="PD",
        chord=frozenset({5, 9, 0}), raised=frozenset(),
    )
    major_v: HarmonicSlot = _slot(
        start=_BL, end=_BL * 2, key="C", numeral="V", function="D",
        chord=frozenset({7, 11, 2}), raised=frozenset(),
    )
    notes = [_note(pitch=70, onset=Fraction(3, 4)), _note(pitch=72, onset=_BL)]
    grid = HarmonicGrid(slots=(major_iv, major_v))
    assert _check_chromatic_warrant({0: notes}, grid), (
        "a major key has no melodic-minor 6th to license"
    )
