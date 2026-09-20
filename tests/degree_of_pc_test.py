"""One pc-to-degree definition (#0480): a natural pitch class reads as its own degree before any raised
reading, every pc of a major or minor key maps, and the companion helper and the register seat agree."""
from fractions import Fraction

import pytest

from common.domain import HarmonicSlot
from realizer.realize_degree import degree_in_key
from register.skeleton import _root_degree_in_frame
from theory.grid_harmony import degree_of_pc

_KEYS: tuple[str, ...] = ("C", "G", "D#", "A#", "F#", "Am", "Cm", "D#m", "G#m")


def check_a_natural_reads_as_its_own_degree_before_a_raised_lower_one() -> None:
    assert degree_of_pc(pc=5, key="C") == 4, "F in C is degree 4, not a raised E (E#)"
    assert degree_of_pc(pc=0, key="C") == 1, "C in C is degree 1, not a raised B (B#)"
    assert degree_of_pc(pc=8, key="D#") == 4, "G# in D# is degree 4, not a raised F## (the #0480 refusal)"
    assert degree_of_pc(pc=3, key="Cm") == 3, "Eb (D#) in C minor is degree 3, not a raised D"


def check_a_non_natural_maps_to_the_degree_below() -> None:
    assert degree_of_pc(pc=6, key="C") == 4, "F# in C is a raised F"
    assert degree_of_pc(pc=11, key="Cm") == 7, "B natural in C minor is a raised Bb"
    assert degree_of_pc(pc=1, key="C") == 1, "C# in C is a raised C"


def check_every_pitch_class_of_every_key_maps_and_naturals_are_exact() -> None:
    from theory.grid_harmony import natural_scale_pcs
    for key in _KEYS:
        assert sorted({degree_of_pc(pc=pc, key=key) for pc in range(12)}) == list(range(1, 8)), key
        assert [degree_of_pc(pc=pc, key=key) for pc in natural_scale_pcs(key=key)] == list(range(1, 8)), key


def check_a_pitch_class_outside_the_octave_is_refused() -> None:
    with pytest.raises(AssertionError, match="outside"):
        degree_of_pc(pc=12, key="C")


def check_the_companion_helper_and_the_register_seat_share_the_definition() -> None:
    for key in _KEYS:
        for pc in range(12):
            slot = HarmonicSlot(start=Fraction(0), end=Fraction(1), local_key=key, function="T",
                                numeral="I", root_pc=pc, chord_pcs=frozenset({pc}),
                                raised_natural_pcs=frozenset(), is_dominant_prep=False)
            assert degree_in_key(pitch=60 + pc, local_key=key) == _root_degree_in_frame(slot, key)
