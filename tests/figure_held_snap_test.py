"""The figure's HELD clause (register.chord_snap.figure_note_position, consonant_snap_offsets) and the weave's
short_only (realizer.spun_weave), the cure for the sectional rhythm's held clashes.

praeludium C/4099 (operator 2026-11-25, "horrible cacophony"): the rhythm treatments held the cell's leap note as an
eighth over the bass on every beat (held clashes 2.5% -> 9.9% of two-part time), and a snap to the full four-note
chord still left the held seventh. These check that a held note lands on a CONSONANT member, never the seventh,
that the fast notes keep their literal positions, that no held clause runs without its offsets, and that the weave
then puts an owed seventh only on a short note.
"""
from fractions import Fraction as F

from common.domain import HarmonicSlot
from realizer.spun_weave import weave_quality_tones
from register.chord_snap import chord_snap_offsets, consonant_snap_offsets, figure_note_position
from register.skeleton import key_pos_midi

_PM = key_pos_midi("C")
_METRE: tuple[int, int] = (9, 8)
_G = 32                                        # G4 in the C-major position space (C4 = 28)
# G7 in C: G B D F, the F its seventh.
_G7 = HarmonicSlot(start=F(0), end=F(9, 8), local_key="C", function="D", numeral="V7", root_pc=7,
                   chord_pcs=frozenset({7, 11, 2, 5}), raised_natural_pcs=frozenset(), is_dominant_prep=False)


def check_consonant_offsets_drop_the_seventh():
    full = chord_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM)
    assert full == frozenset({0, 2, 4, 6})
    assert consonant_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM) == frozenset({0, 2, 4})


def check_a_held_seventh_moves_to_a_consonant_member():
    held = consonant_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM)
    full = chord_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM)
    f5 = _G + 6                                          # F5 over G: the seventh
    moved = figure_note_position(pos=f5, onset=F(1, 16), duration=F(1, 8), metre=_METRE, base_pos=_G,
                                 offsets=full, held_offsets=held)
    assert (moved - _G) % 7 in {0, 2, 4} and moved != f5


def check_a_sixteenth_keeps_its_literal_position():
    held = consonant_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM)
    a4 = _G + 1                                          # a passing A on a weak sixteenth
    assert figure_note_position(pos=a4, onset=F(1, 16), duration=F(1, 16), metre=_METRE, base_pos=_G,
                                offsets=chord_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM),
                                held_offsets=held) == a4


def check_no_held_clause_without_its_offsets():
    a4 = _G + 1
    assert figure_note_position(pos=a4, onset=F(1, 16), duration=F(1, 8), metre=_METRE, base_pos=_G,
                                offsets=chord_snap_offsets(slot=_G7, base_pos=_G, pos_midi=_PM)) == a4


def check_the_weave_gives_the_seventh_only_to_a_short_note():
    # G B D, all held eighths but one sixteenth: the owed F must land on the sixteenth or nowhere.
    notes = [(F(0), F(1, 8), 67, 5), (F(1, 8), F(1, 8), 71, 7), (F(1, 4), F(1, 16), 74, 2), (F(5, 16), F(1, 16), 71, 7)]
    out = weave_quality_tones(notes=list(notes), slot=_G7, base_pos=_G, metre=_METRE, pos_midi=_PM,
                              figure_below=False, inst_low=48, inst_high=96, short_only=True)
    changed = [i for i, (a, b) in enumerate(zip(notes, out)) if a != b]
    assert all(notes[i][1] <= F(1, 16) for i in changed)
    held_only = [(F(0), F(1, 8), 67, 5), (F(1, 8), F(1, 8), 71, 7), (F(1, 4), F(1, 8), 74, 2)]
    assert weave_quality_tones(notes=list(held_only), slot=_G7, base_pos=_G, metre=_METRE, pos_midi=_PM,
                               figure_below=False, inst_low=48, inst_high=96, short_only=True) == held_only
