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
