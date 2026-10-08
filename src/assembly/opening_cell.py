# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The OPENING CELL of a work (docs/Tier3_Design/toccata/toccata_implement.md S4c item 8; toccata.md S6p.1 rule 6 and
S6p.4 item 3: in 7 of Bach's works the opening plants the material the later sections use -- 910's flourish holds
fugue I's head, a lower-neighbour cell runs through 913, 914 and 915).

The cell is the first BEAT of the part that sounds first, its notes read as diatonic positions in the home key's
natural scale and given as their signed intervals (a chromatic note, which has no position, is left out). The suite
hands it to a later movement as ``opening_cell`` (`assembly.suite_composer`), whose subject draw ranks its rows' heads
against it (`subject_head_rank`).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import Note
from theory.grid_harmony import natural_scale_pcs
from theory.harmony_scale import diatonic_pos_of_midi

_PITCH_CLASSES: int = 12


def opening_cell(notes: Sequence[Note], *, home_key: str, beat: Fraction) -> tuple[int, ...]:
    """The signed diatonic intervals of the first beat of the first-sounding part of *notes* (module docstring)."""
    assert notes, "an opening cell is read off a movement that sounds"
    first: Note = min(notes, key=lambda n: (n.onset, -n.pitch))
    cell: list[Note] = sorted((n for n in notes if n.voice == first.voice and n.onset < first.onset + beat),
                              key=lambda n: n.onset)
    pcs: tuple[int, ...] = natural_scale_pcs(home_key)
    scale: tuple[int, ...] = tuple((p - pcs[0]) % _PITCH_CLASSES for p in pcs)
    positions = [diatonic_pos_of_midi(midi=n.pitch, root_pc=pcs[0], scale=scale) for n in cell]
    natural: list[int] = [p for p in positions if p is not None]
    return tuple(b - a for a, b in zip(natural, natural[1:]))
