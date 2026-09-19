# Degree convention: 1-based (tonic=1, leading tone=7)

"""Which notes of an imported subject a skeleton cannot SPELL.

The solver binds every attacked note to its slot's warrant-aware spelling table
(`counterpoint.counterpoint_spelling.cell_pos_midi_table`, bound by `model_grid._bind_spelling`).
A library row's alterations are warranted by construction -- the line was realised through that
same table -- but an IMPORTED subject's are not: it carries whatever the operator wrote. A note the
table cannot offer makes `law_freeze.add_frozen_voice` pin an impossible value, and then EVERY
solve over that skeleton is infeasible.

Before this check the import discovered that the slow way: it ran all of them, found nothing, and
reported "the subject admits no clean countersubject" -- which is false, and sent the reader looking
at counterpoint when the fault was one accidental. (A real case: a subject whose only chromatic note
was a raised TONIC in a major key. No diatonic slot warrants that, so 360 solves were infeasible
for one note out of twelve.)

The question is asked of the TABLE, never re-derived, so this cannot drift from what the grid binds.
It is octave-invariant: the table offers a position's spelling in every octave, so a note is
spellable iff SOME position of its degree carries its alteration. In a MINOR key degrees 6 and 7
offer both the natural and the raised form (`law_leading_tone` decides between them); everywhere
else the slot's own warrant decides, and there is no lowering branch at all (#0360, sharp-only
internal), so a FLATTENED note is unspellable in any key.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicSlot, Subject
from counterpoint.counterpoint_spelling import (
    MIDI_HI, MIDI_LO, cell_pos_midi_table, natural_midi, tonic_and_mode)

_DIATONIC: int = 7


@dataclass(frozen=True)
class SpellingFault:
    """One note the skeleton cannot spell: its 1-based index in the subject, its degree, the
    alteration it carries in semitones, and the numeral of the slot it attacks in."""
    note:       int
    degree:     int
    alteration: int
    numeral:    str


def _slot_at(slots: tuple[HarmonicSlot, ...], onset: Fraction) -> HarmonicSlot:
    """The slot sounding at *onset*; the last slot carries anything at or past its start."""
    for slot in slots:
        if slot.start <= onset < slot.end:
            return slot
    return slots[-1]


def spelling_faults(
    *, subject: Subject, slots: tuple[HarmonicSlot, ...], key: str,
) -> tuple[SpellingFault, ...]:
    """The notes of *subject* whose alteration no slot of this skeleton warrants. Empty means every
    note is bindable and the skeleton is worth solving."""
    if subject.alteration is None:
        return ()
    tonic_pc, mode = tonic_and_mode(key)
    onset: Fraction = Fraction(0)
    faults: list[SpellingFault] = []
    for index, (degree, alteration, duration) in enumerate(
            zip(subject.degrees, subject.alteration, subject.durations)):
        slot: HarmonicSlot = _slot_at(slots, onset)
        onset += duration
        if alteration == 0:
            continue
        offered: set[int] = {
            midi - natural_midi(pos=pos, tonic_pc=tonic_pc, mode=mode)
            for pos, midi in cell_pos_midi_table(slot=slot, key=key, lo=MIDI_LO, hi=MIDI_HI)
            if pos % _DIATONIC == degree - 1}  # lawcheck: L028 diatonic position mod 7 -> degree (an identity, same unit)
        if alteration not in offered:
            faults.append(SpellingFault(note=index + 1, degree=degree, alteration=alteration,
                                        numeral=slot.numeral))
    return tuple(faults)
