"""Spelling REJECT fixtures -- the #1 tell (notation_output.md S11.3, rung 0)."""

from fractions import Fraction

import pytest

from common.testing.dto_builders import a_grid, a_slot
from output.spelling import spell_voice
from theory.grid_harmony import spell_line

_W = Fraction(1)


def _one_slot_grid(**kwargs):
    return a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(16), **kwargs),))


def _spell(midis, degrees, grid, onsets=None):
    if onsets is None:
        onsets = [Fraction(i, 4) for i in range(len(midis))]
    # These fixtures use a single-slot grid; a note's spelling frame is that slot's local
    # key, now carried ON the note (finding 0179) rather than re-read from the grid by the
    # speller. The renderers stamp it; the fixtures supply it the same way.
    keys = [grid.slots[0].local_key] * len(midis)
    return spell_voice(midis=midis, degrees=degrees, local_keys=keys, onsets=onsets, voice=0)


class CheckLetterArithmetic:
    def check_degree3_in_am_is_c(self) -> None:
        grid = _one_slot_grid(local_key="Am")
        [(letter, alter, octave)] = _spell([60], [3], grid)
        assert (letter, alter, octave) == ("C", 0, 4)

    def check_raised_leading_tone_in_am_is_g_sharp_not_a_flat(self) -> None:
        grid = _one_slot_grid(local_key="Am", function="D")
        [(letter, alter, octave)] = _spell([68], [7], grid)
        assert (letter, alter) == ("G", 1), f"G# spelled {letter}{alter:+d} (Ab is the MIDI-import tell)"
        assert octave == 4

    def check_applied_dominant_leading_tone_sharp_side(self) -> None:
        # V/ii in C: the tonicised leading tone C#, never Db (S4.1 rule 2).
        grid = _one_slot_grid(
            local_key="C", function="D", numeral="V/ii",
            chord_pcs=frozenset({9, 1, 4}), raised_natural_pcs=frozenset({0}),
        )
        [(letter, alter, _)] = _spell([61], [1], grid)
        assert (letter, alter) == ("C", 1)

    def check_double_sharp_where_function_demands(self) -> None:
        # Leading tone of G# minor is F double-sharp, never G natural.
        grid = _one_slot_grid(local_key="G#m", function="D")
        [(letter, alter, octave)] = _spell([67], [7], grid)
        assert (letter, alter, octave) == ("F", 2, 4)

    def check_inconsistent_degree_key_pitch_asserts(self) -> None:
        # A note whose OWN (degree, local_key) predict a letter the sounding pitch is >2
        # semitones from is an emitter bug -- _fold, now a note-internal-consistency
        # validator, still rejects it loudly (0179). G# on letter F (degree 4 in C).
        with pytest.raises(AssertionError, match="inconsistent tonal identity"):
            _spell([68], [4], _one_slot_grid(local_key="C"))

    def check_tonicised_note_spells_in_its_own_key(self) -> None:
        # The 0179 case: a note minted in a Dm subdominant tonicisation (degree 4 = G)
        # spells G-natural from its OWN local_key, no grid consulted -- what used to crash
        # when the speller re-derived the letter from a stale grid frame (Am -> letter D).
        [(letter, alter, octave)] = spell_voice(
            midis=[67], degrees=[4], local_keys=["Dm"], onsets=[Fraction(0)], voice=0,
        )
        assert (letter, alter, octave) == ("G", 0, 4)

    def check_missing_local_key_asserts(self) -> None:
        # The speller reads the key off the note; it never guesses. A note reaching it
        # without a local_key is a loud emitter bug, not a silent grid fallback (0179).
        with pytest.raises(AssertionError, match="without a local_key"):
            spell_voice(
                midis=[60], degrees=[1], local_keys=[None], onsets=[Fraction(0)], voice=0,
            )


class CheckDirectionRules:
    def check_rising_chromatic_passing_tone_is_sharp(self) -> None:
        # C -> C# -> D, the C# carried as raised degree 1.
        grid = _one_slot_grid(local_key="C")
        out = _spell([60, 61, 62], [1, 1, 2], grid)
        assert out[1][:2] == ("C", 1)

    def check_falling_chromatic_passing_tone_is_flat(self) -> None:
        # D -> Db -> C, the Db carried as lowered degree 2: stays flat-side.
        grid = _one_slot_grid(local_key="C")
        out = _spell([62, 61, 60], [2, 2, 1], grid)
        assert out[1][:2] == ("D", -1)

    def check_chromatic_lower_neighbour_respells_sharp_side(self) -> None:
        # The figuration construction: target's degree, target pitch minus one,
        # resolving up -- F# before G, never Gb before G.
        grid = _one_slot_grid(local_key="C")
        out = _spell([66, 67], [5, 5], grid)
        assert out[0][:2] == ("F", 1)

    def check_semitone_below_octave_is_b_natural_not_c_flat(self) -> None:
        grid = _one_slot_grid(local_key="C")
        out = _spell([71, 72], [1, 1], grid)
        assert out[0] == ("B", 0, 4)

    def check_leapt_from_lowered_degree_keeps_function_reading(self) -> None:
        # Function outranks direction on leaps (S4.1a): no upward-semitone
        # resolution, so the lowered-degree flat side stands.
        grid = _one_slot_grid(local_key="C")
        out = _spell([61, 57], [2, 6], grid)
        assert out[0][:2] == ("D", -1)

    def check_repeated_altered_pitch_holds_first_spelling(self) -> None:
        grid = _one_slot_grid(local_key="C")
        out = _spell([61, 61, 61], [1, 1, 1], grid)
        assert [s[:2] for s in out] == [("C", 1)] * 3


class CheckSpellLineReuseProof:
    """The raise engine is REUSED upstream, not forked here: feeding
    spell_line's own output through the letter layer yields the melodic-minor
    convention without this layer re-deciding any raise (S11.3)."""

    def _am_dominant_grid(self):
        return _one_slot_grid(
            local_key="Am", function="D", numeral="V",
            chord_pcs=frozenset({4, 8, 11}),
            raised_natural_pcs=frozenset({5, 7}),  # F and G sound raised
        )

    def check_ascending_melodic_minor_spells_f_sharp_g_sharp(self) -> None:
        grid = self._am_dominant_grid()
        onsets = [Fraction(i, 4) for i in range(3)]
        raised = spell_line(midis=[65, 67, 69], onsets=onsets, grid=grid)
        assert raised == [66, 68, 69], "spell_line contract moved -- re-audit"
        keys = [grid.slots[0].local_key] * 3
        out = spell_voice(midis=raised, degrees=[6, 7, 1], local_keys=keys, onsets=onsets, voice=0)
        assert [s[:2] for s in out] == [("F", 1), ("G", 1), ("A", 0)]

    def check_descending_keeps_the_natural_only_where_the_harmony_allows(self) -> None:
        """The stepwise-descent exception -- "a falling leading tone is no leading tone" --
        YIELDS to the harmony (#0360 part 3, operator ruling 2026-09-14): it survives only
        where the RAISED form is not a chord tone of the slot. Over this V (E / G# / B) the
        descending A-G-F-E therefore splits: the G is raised, a natural G there being no
        melodic inflection but a non-chord tone against the chord's own G# underneath (the
        fault that killed the old rule -- the chord's root deleted, chord_not_stated); the
        F keeps its natural form, F# being no chord tone of this slot.

        Both readings then pass through the letter layer UNCHANGED -- it spells what
        spell_line decided and re-decides no raise of its own (S11.3)."""
        grid = self._am_dominant_grid()
        onsets = [Fraction(i, 4) for i in range(4)]
        raised = spell_line(midis=[69, 67, 65, 64], onsets=onsets, grid=grid)
        assert raised == [69, 68, 65, 64], (
            "the descent must raise where the chord holds the raised form and keep the "
            "natural where it does not"
        )
        keys = [grid.slots[0].local_key] * 4
        out = spell_voice(
            midis=raised, degrees=[1, 7, 6, 5], local_keys=keys, onsets=onsets, voice=0,
        )
        assert [s[:2] for s in out] == [("A", 0), ("G", 1), ("F", 0), ("E", 0)], (
            "an F# here is the forked-raise REJECT fixture: the letter layer re-raising "
            "what spell_line deliberately left natural"
        )


