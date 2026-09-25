"""Pitch-invariant + key-signature notation helpers (split from notation_spelling_test
for M008 size). These exercise output.pitch_letters and output.key_notation directly --
the octave/staff invariants and the key-signature arithmetic -- separate from the
enharmonic letter speller itself."""

import pytest

from output.key_notation import cancelled_letters, key_signature_alters, key_to_fifths
from output.pitch_letters import midi_of, octave_for, staff_step


class CheckPitchInvariantHelpers:
    def check_octave_wrap_b_sharp_and_c_flat(self) -> None:
        assert octave_for(60, "B", 1) == 3   # B#3 sounds middle C
        assert octave_for(59, "C", -1) == 4  # Cb4 sounds B3
        assert midi_of("B", 1, 3) == 60
        assert midi_of("C", -1, 4) == 59

    def check_staff_step_orders_by_spelling_not_pitch(self) -> None:
        # F##4 sounds G4 yet sits on the F line -- the respelling moves the
        # staff position while the pitch stands (S4.2).
        assert staff_step("F", 4) < staff_step("G", 4)


class CheckKeyNotation:
    def check_fifths_table(self) -> None:
        assert key_to_fifths("C") == 0
        assert key_to_fifths("G") == 1
        assert key_to_fifths("Am") == 0
        assert key_to_fifths("Fm") == -4
        assert key_to_fifths("C#m") == 4

    def check_signature_alters(self) -> None:
        assert key_signature_alters("D") == {"F": 1, "C": 1}
        assert key_signature_alters("Cm") == {"B": -1, "E": -1, "A": -1}
        assert key_signature_alters("C") == {}

    def check_cancelled_letters_on_key_change(self) -> None:
        assert cancelled_letters("D", "C") == ("C", "F")
        assert cancelled_letters("C", "G") == ()

    def check_theoretical_key_asserts(self) -> None:
        with pytest.raises(AssertionError, match="no key signature"):
            key_to_fifths("A#")

    def check_the_sharp_minors_are_engravable(self) -> None:
        # G#m, D#m and A#m take their relative majors' signatures (B, F#, C#), though their same-root majors are
        # theoretical keys; G#m refused here once, and the G-sharp minor cello prelude could not engrave.
        assert [key_to_fifths(k) for k in ("G#m", "D#m", "A#m")] == [5, 6, 7]
        assert key_signature_alters("G#m") == {"F": 1, "C": 1, "G": 1, "D": 1, "A": 1}
        assert [key_to_fifths(k) for k in ("Abm", "Ebm", "Bbm")] == [-7, -6, -5]

    def check_a_minor_sits_three_fifths_flatward_of_its_same_root_major(self) -> None:
        for root in ("Ab", "Eb", "Bb", "F", "C", "G", "D", "A", "E", "B", "F#", "C#"):
            assert key_to_fifths(f"{root}m") == key_to_fifths(root) - 3, root

    @pytest.mark.parametrize("key, mode", [("Dbm", "minor"), ("Gbm", "minor"), ("Cbm", "minor"), ("E#m", "minor"),
                                           ("B#m", "minor"), ("G#", "major"), ("D#", "major"), ("Fb", "major")])
    def check_a_key_past_seven_accidentals_refuses(self, key: str, mode: str) -> None:
        with pytest.raises(AssertionError, match=f"no key signature in {mode}"):
            key_to_fifths(key)
