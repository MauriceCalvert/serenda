"""A minor D slot's leading tone (``weave.weave_leading_tone``; his R23, plan_fidelity_spec.md S23): which slots are
minor D slots, when one drops its leading tone, and the weave's window gate refusing a window that drops it.

Hand-laid in MIDI (E008). Must-rejects: a minor V attacking only its natural 7th is dropped; a major-key V/V, a minor
i and a major V are never minor D slots, whatever they sound.
"""
from fractions import Fraction

from common.domain import HarmonicSlot, Note
from common.testing.dto_builders import a_grid, a_slot
from weave.weave_complex import example_a
from weave.weave_leading_tone import DROPPED_KIND, dropped, dropped_slots, minor_dominant_natural
from weave.weave_note import Placed
from weave.weave_window_faults import window_faults as _window_faults

Q: Fraction = Fraction(1, 4)
_AM_V: HarmonicSlot = a_slot(local_key="Am", function="D", numeral="V", root_pc=4, chord_pcs=frozenset({4, 8, 11}),
                             raised_natural_pcs=frozenset({7}))
_G_V_OF_VI: HarmonicSlot = a_slot(local_key="G", function="D", numeral="V/vi", root_pc=11,
                                  chord_pcs=frozenset({11, 3, 6}), raised_natural_pcs=frozenset({2}))
_C_V_OF_V: HarmonicSlot = a_slot(local_key="C", function="D", numeral="V/V", root_pc=2, chord_pcs=frozenset({2, 6, 9}),
                                 raised_natural_pcs=frozenset({5}))
_C_V: HarmonicSlot = a_slot(local_key="C", function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
                            raised_natural_pcs=frozenset())
_AM_I: HarmonicSlot = a_slot(local_key="Am", numeral="i", root_pc=9, chord_pcs=frozenset({9, 0, 4}),
                             raised_natural_pcs=frozenset({7}))


def _notes(*pitches: int) -> list[Note]:
    return [Note(pitch=p, onset=Q * i, duration=Q, voice=0, degree=1, local_key="Am") for i, p in enumerate(pitches)]


def check_the_minor_dominants_are_named() -> None:
    assert minor_dominant_natural(_AM_V) == 7, "Am V: G natural, raised to the leading tone G#"
    assert minor_dominant_natural(_G_V_OF_VI) == 2, "G V/vi: D natural, raised to D#, the leading tone of E minor"


def check_no_other_slot_is_a_minor_dominant() -> None:
    assert minor_dominant_natural(_C_V_OF_V) is None, "V/V in a major key tonicises a MAJOR degree"
    assert minor_dominant_natural(_C_V) is None, "a major key's V raises nothing"
    assert minor_dominant_natural(_AM_I) is None, "a minor triad has no leading tone"


def check_a_minor_v_attacking_only_its_natural_seventh_drops_it() -> None:
    assert dropped(_AM_V, _notes(64, 67, 69)), "E G A over Am V: no G#"
    assert not dropped(_AM_V, _notes(64, 68, 69)), "E G# A: the leading tone sounds"
    assert not dropped(_AM_V, _notes(69, 68, 67, 65)), "a natural beside a sounding raise passes"
    assert not dropped(_AM_V, _notes(64, 71, 64)), "a slot sounding neither form is not R23's case"
    assert not dropped(_C_V_OF_V, _notes(62, 65, 69)), "V/V in C dropping its F# is not a minor dominant"


def check_the_window_gate_refuses_a_dropped_leading_tone() -> None:
    cx = example_a()
    grid = a_grid(slots=(_AM_V,))

    def window(*pitches: int) -> list[Placed]:
        return [Placed(pitch=p, onset=Q * i, duration=Q, voice=0, degree=1, role="x", prov="x")
                for i, p in enumerate(pitches)]

    assert (DROPPED_KIND, Fraction(0)) in _window_faults(cx, window(64, 67, 69), (), grid)
    assert (DROPPED_KIND, Fraction(0)) not in _window_faults(cx, window(64, 68, 69), (), grid)
    assert (DROPPED_KIND, Fraction(0)) not in _window_faults(cx, window(64, 67, 69), (), None), "no grid, no slot"
    assert dropped_slots(notes=_notes(64, 67, 69), grid=grid) == frozenset({(DROPPED_KIND, Fraction(0))})
