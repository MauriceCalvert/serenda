"""A grip tone's degree is its CHORD LETTER (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S3.3,
`theory.chord_letters`).

The chord is stacked in thirds over its root with each member within one accidental of its letter; among valid root
letters the fewest altered members, then the sharp side. So bII spells flat (D-flat in C, never C-sharp), and the
letter's degree in the minting key is what `output.spelling.spell_voice` reads back to that letter.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from output.spelling import spell_voice
from theory.chord_letters import letter_degree, member_letters

_C, _D, _E, _F, _G, _A, _B = range(7)


def _slot(*, key: str, numeral: str, root_pc: int, chord: set[int]) -> HarmonicSlot:
    return HarmonicSlot(start=Fraction(0), end=Fraction(3, 8), local_key=key, function="PD", numeral=numeral,
                        root_pc=root_pc, chord_pcs=frozenset(chord), raised_natural_pcs=frozenset(),
                        is_dominant_prep=False)


def check_the_neapolitan_in_c_spells_d_flat() -> None:
    letters: dict[int, int] = member_letters(slot=_slot(key="C", numeral="bII", root_pc=1, chord={1, 5, 8}))
    assert letters == {1: _D, 5: _F, 8: _A}, "Db F Ab: two alterations, where C# E# G# would take three"
    degree: int = letter_degree(letter=letters[1], local_key="C")
    assert degree == 2
    letter, alter, octave = spell_voice(midis=[61], degrees=[degree], local_keys=["C"], onsets=[Fraction(0)],
                                        voice=0)[0]
    assert (letter, alter, octave) == ("D", -1, 4), "spell_voice reads degree 2 in C back to D-flat"
    assert (letter, alter) != ("C", 1), "never C-sharp"


def check_the_neapolitan_in_a_minor_spells_b_flat() -> None:
    letters: dict[int, int] = member_letters(slot=_slot(key="Am", numeral="bII", root_pc=10, chord={10, 2, 5}))
    assert letters == {10: _B, 2: _D, 5: _F}
    assert letter_degree(letter=_B, local_key="Am") == 2


def check_applied_and_dominant_chords_spell_sharp() -> None:
    assert member_letters(slot=_slot(key="C", numeral="V/V", root_pc=2, chord={2, 6, 9}))[6] == _F, "V/V in C: F#"
    assert member_letters(slot=_slot(key="Am", numeral="V", root_pc=4, chord={4, 8, 11}))[8] == _G, "V of Am: G#"
    vii7: dict[int, int] = member_letters(slot=_slot(key="Am", numeral="viio7", root_pc=8, chord={8, 11, 2, 5}))
    assert vii7 == {8: _G, 11: _B, 2: _D, 5: _F}, "vii-dim7 of A minor: G# B D F (the 7th is a 7th, not a 6th)"
    assert letter_degree(letter=_G, local_key="Am") == 7


def check_a_tie_goes_to_the_sharp_side() -> None:
    letters: dict[int, int] = member_letters(slot=_slot(key="B", numeral="V", root_pc=6, chord={6, 10, 1}))
    assert letters == {6: _F, 10: _A, 1: _C}, "F# A# C# and Gb Bb Db alter three each: the sharp side"


def check_a_diatonic_triad_spells_its_naturals() -> None:
    assert member_letters(slot=_slot(key="C", numeral="ii", root_pc=2, chord={2, 5, 9})) == {2: _D, 5: _F, 9: _A}
    assert [letter_degree(letter=x, local_key="G") for x in (_G, _A, _B, _C, _D, _E, _F)] == [1, 2, 3, 4, 5, 6, 7]


def check_must_reject_a_chord_no_letter_stacks() -> None:
    """B, F and G over the root B: on B the G is an F double-sharp, on C-flat the F is a G double-flat."""
    with pytest.raises(AssertionError, match="no root letter stacks"):
        member_letters(slot=_slot(key="C", numeral="?", root_pc=11, chord={11, 5, 7}))


def check_must_reject_a_root_outside_its_chord_and_a_bad_letter() -> None:
    with pytest.raises(AssertionError, match="not in its chord"):
        member_letters(slot=_slot(key="C", numeral="I", root_pc=1, chord={0, 4, 7}))
    with pytest.raises(AssertionError, match="outside"):
        letter_degree(letter=7, local_key="C")
