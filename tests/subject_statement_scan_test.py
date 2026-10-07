"""E0 and the shared matcher (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S5): identity from PITCH. Each must-reject is
one mutation of a hand-laid admit (pitches from the fixture's own map, never the engine)."""
from fractions import Fraction

from checker.subject_statement_scan import Reading, diatonic_position, natural_pc, pitch_matches_label, statement_at
from common.domain import Note
from common.testing.dto_builders import a_grid, a_slot
from tests.woven_surface_fixture import lay, moved, pitch_of

_Q: Fraction = Fraction(1, 4)
_C_GRID = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(4), local_key="C"),))
_AM_V = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(4), local_key="Am", function="D", numeral="V", root_pc=4,
                             chord_pcs=frozenset({4, 8, 11}), raised_natural_pcs=frozenset({7})),))
_G_GRID = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(4), local_key="G", root_pc=7,
                               chord_pcs=frozenset({7, 11, 2})),))
_NONE: Reading = Reading(grid=_C_GRID, ficta={}, lifts=frozenset(), edited={})


def _note(pitch: int, degree: int, key: str, onset: Fraction = Fraction(0), voice: int = 0) -> Note:
    return Note(pitch=pitch, onset=onset, duration=_Q, voice=voice, degree=degree, local_key=key)


def _line(degrees, levels, key="C", octave=5, **kw) -> list[Note]:
    return lay(degrees=degrees, levels=levels, durations=[_Q] * len(levels), voice=0, onset=Fraction(0), key=key,
               octave=octave, **kw)


def _read(notes, levels, reading=_NONE, inverted=False):
    return statement_at(voice_notes=notes, onset=Fraction(0), durations=[_Q] * len(levels), levels=levels,
                        inverted=inverted, reading=reading)


def check_natural_pc_reads_the_natural_scale() -> None:
    assert natural_pc(7, "Am") == 7   # G natural: the weave mints through natural minor
    assert natural_pc(7, "G") == 6


# --- E0 -----------------------------------------------------------------------------------------------------------

def check_e0_admits_a_label_sounding_its_natural_pitch() -> None:
    assert pitch_matches_label(_note(pitch_of(5 * 7 + 6, "G"), 7, "G"), _G_GRID, 0)   # F#5 labelled G degree 7


def check_e0_rejects_a_g_block_sounding_f_natural() -> None:
    """#0411's class: a note labelled degree 7 of G sounds C major's F natural under a G slot with no lowering."""
    assert not pitch_matches_label(_note(pitch_of(5 * 7 + 6, "G") - 1, 7, "G"), _G_GRID, 0)


def check_e0_admits_the_slot_raise() -> None:
    assert pitch_matches_label(_note(68, 7, "Am"), _AM_V, 0)   # G#4 under an Am V slot raising G


def check_e0_rejects_a_raise_no_slot_and_no_ficta_names() -> None:
    assert not pitch_matches_label(_note(61, 1, "C"), _C_GRID, 0)   # C#4 labelled C, nothing raises it


def check_e0_admits_a_recorded_ficta() -> None:
    assert pitch_matches_label(_note(61, 1, "C"), _C_GRID, 1)   # the tonal answer's recorded +1


# --- positions and statements ------------------------------------------------------------------------------------

def check_a_whole_line_reads_whole() -> None:
    assert _read(_line([1, 2, 3, 1], [0, 1, 2, 0]), [0, 1, 2, 0]).whole


def check_the_descent_rule_stays_a_repeat() -> None:
    """G G F in A minor realised G# G F under a raising V: the raised G is the same position as the natural G."""
    notes = _line([7, 7, 6], [0, 0, -1], key="Am", octave=4)
    raised = moved(notes, 0, Fraction(0), pitch=notes[0].pitch + 1)
    reading = Reading(grid=_AM_V, ficta={}, lifts=frozenset(), edited={})
    assert _read(raised, [0, 0, -1], reading).whole


def check_c_d_g_never_matches_c_e_g() -> None:
    notes = _line([1, 2, 5], [0, 1, 4])
    assert not _read(notes, [0, 2, 4]).whole


def check_an_unrecorded_octave_drop_fails() -> None:
    notes = _line([1, 2, 3, 1], [0, 1, 2, 0])
    dropped = moved(notes, 0, Fraction(1, 2), pitch=notes[2].pitch - 12)
    assert not _read(dropped, [0, 1, 2, 0]).whole


def check_a_recorded_lift_is_undone() -> None:
    notes = _line([1, 2, 3, 1], [0, 1, 2, 0])
    lifted = moved(notes, 0, Fraction(1, 2), pitch=notes[2].pitch + 12)
    reading = Reading(grid=_C_GRID, ficta={}, lifts=frozenset({(0, Fraction(1, 2))}), edited={})
    assert _read(lifted, [0, 1, 2, 0], reading).whole


def check_a_missing_note_is_missing() -> None:
    notes = _line([1, 2, 3, 1], [0, 1, 2, 0])
    got = _read([n for n in notes if n.onset != Fraction(1, 4)], [0, 1, 2, 0])
    assert got.missing == (1,) and not got.whole


def check_a_late_line_is_late() -> None:
    notes = [n.__class__(**{**n.__dict__, "onset": n.onset + Fraction(1, 16)}) for n in _line([1, 2], [0, 1])]
    got = _read(notes, [0, 1])
    assert got.late and not got.kept


def check_a_shortening_no_edit_names_is_short() -> None:
    notes = _line([1, 2, 3, 1], [0, 1, 2, 0])
    got = _read(moved(notes, 0, Fraction(3, 4), duration=Fraction(1, 64)), [0, 1, 2, 0])
    assert got.short == (3,)


def check_a_recorded_clip_is_admitted() -> None:
    notes = moved(_line([1, 2, 3, 1], [0, 1, 2, 0]), 0, Fraction(3, 4), duration=Fraction(1, 8))
    reading = Reading(grid=_C_GRID, ficta={}, lifts=frozenset(), edited={(0, Fraction(3, 4)): Fraction(1, 8)})
    assert _read(notes, [0, 1, 2, 0], reading).whole


def check_an_inversion_reads_inverted_and_not_prime() -> None:
    notes = _line([1, 2, 3, 1], [0, 1, 2, 0], inverted=True)
    assert _read(notes, [0, 1, 2, 0], inverted=True).whole
    assert not _read(notes, [0, 1, 2, 0]).whole


def check_a_position_fails_where_the_label_fails() -> None:
    assert diatonic_position(_note(61, 1, "C"), _NONE) is None
