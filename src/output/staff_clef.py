"""A solo part's ONE clef: chosen from its register, marked on its first note, read by the writers.

`single_staff` puts a whole solo part on one staff with no clef change (S3.2). Which clef that is
was hard-coded treble until 2026-09-18, which reads a cello line (C2-G4, median around F3) on
permanent ledger lines. It is now the part's own register that decides, by the same median rule
`_one_per_voice` uses, and the decision lives here so the layout and both writers share one answer
(A007) rather than each holding its own.
"""
from __future__ import annotations

from common.constants import NOTATION_STAFF_UPPER
from output.layout_types import StaffAssignment
from output.score_types import NotatedNote
from output.staff_excursion import home_staff



def solo_assignment(notes: tuple[NotatedNote, ...], split: int) -> "StaffAssignment":
    """The single_staff layout (S3.2): every voice on ONE staff, no clef change within the part.

    Two voices SHARE staff 1 with the S3.3 voice numbers (voice v -> number v+1), so a run over a
    sustained tone opposes stems where they overlap (engrave_solo, operator 2026-08-20).

    The staff's one clef is the part's own register read by the median rule -- treble above the
    split, bass below it -- marked on the first sounding note and nowhere else. The writers read
    the mark there: it becomes the STAFF's clef, and is suppressed inline so a score never prints
    two clefs at the start. It was hard-coded treble until 2026-09-18, which reads a cello line
    (C2-G4, median around F3) on permanent ledger lines."""
    midis: list[int] = [n.midi for n in notes if not n.is_rest]
    clef: str = (
        "treble" if not midis or home_staff(midis, split, NOTATION_STAFF_UPPER) == NOTATION_STAFF_UPPER else "bass")
    marks: list[str | None] = [None] * len(notes)
    first: int | None = next((i for i, n in enumerate(notes) if not n.is_rest), None)
    if first is not None:
        marks[first] = clef
    return StaffAssignment(
        staff_index=[1] * len(notes),
        clef=[clef] * len(notes),
        clef_here=marks,
        voice_number=[n.voice + 1 for n in notes],
        homes={v: 1 for v in {n.voice for n in notes}},
    )


def marked_clef(clefs_here: tuple[str | None, ...]) -> str:
    """The clef a solo part was marked with, for a writer building its staff."""
    marked: list[str] = [c for c in clefs_here if c is not None]
    assert marked, "a single_staff layout marks its opening clef on the part's first sounding note"
    return marked[0]
