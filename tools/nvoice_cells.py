"""nvoice_cells -- the NOTE-CELL arithmetic the nvoice render reporters share, stated once (A007): S1.1a's render
layer (`nvoice_s1_1a_render`) and the S1 delta classifier (`nvoice_note_delta`). S1.5a's dark reporter read it too
until figure memory's M1.2 deleted that reporter (figure_memory.md S6, C9).

A CELL is one (bar, voice) of one piece: a multiset of (onset, pitch, duration). `cells` files every note in its cell
-- a note's bar is its onset over the bar length, 1-based, the `.note` writer's own bar -- and refuses a note before
bar 1 (a spun-path Form has no anacrusis). `changed` counts the notes two cells differ by: the larger of the two
one-sided differences, so a moved note counts once and an added or a dropped one counts too.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Iterable

from common.domain import Note

Cell = Counter   # (onset, pitch, duration) -> occurrences, one (bar, voice) of one piece


def cells(*, notes: Iterable[Note], bar_length: Fraction) -> dict[tuple[int, int], Cell]:
    """Every note in its (bar, voice) cell."""
    out: dict[tuple[int, int], Cell] = {}
    for note in notes:
        assert note.onset >= 0, (
            f"nvoice cells: a note at {note.onset} -- no note before bar 1 (a spun-path Form has no anacrusis)")
        out.setdefault((int(note.onset // bar_length) + 1, note.voice), Counter())[
            (note.onset, note.pitch, note.duration)] += 1
    return out


def changed(*, before: Cell, after: Cell) -> int:
    """The notes that differ between two cells: the larger of the two one-sided differences."""
    return max(sum((before - after).values()), sum((after - before).values()))
